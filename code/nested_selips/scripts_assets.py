"""Build asset grid-cell lists exactly as in Omri's Days_above_threshold_*.m scripts.
Grid: lat/lon = 31:0.01:36 (501); cell (r,c) spans lat[r]..lat[r]+0.01, lon[c]..lon[c]+0.01 (Omri's convention);
concentration grids are indexed [lat_idx, lon_idx] with particles binned by round(lat,2), round(lon,2)."""
import numpy as np, shapefile, pickle, scipy.io as sio
from pyproj import Transformer
from shapely.geometry import Polygon, MultiPolygon, box
B = '/lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11/compare/assets'
g = np.round(np.arange(31.0, 36.0001, 0.01), 2)
def overlap_cells(geom):
    minx, miny, maxx, maxy = geom.bounds  # x=lon, y=lat
    r0, r1 = int(np.floor(miny*100+1e-9))-3100, int(np.ceil(maxy*100-1e-9))-3100
    c0, c1 = int(np.floor(minx*100+1e-9))-3100, int(np.ceil(maxx*100-1e-9))-3100
    out = []
    for r in range(max(r0, 0), min(r1, 500)+1):
        for c in range(max(c0, 0), min(c1, 500)+1):
            cb = box(g[c], g[r], g[c]+0.01, g[r]+0.01)
            if geom.intersects(cb) and geom.intersection(cb).area > 0: out.append((r, c))
    return np.array(out, int).reshape(-1, 2)
def shp_geom(shape, tr):
    parts = list(shape.parts) + [len(shape.points)]
    polys = []
    for a, b in zip(parts[:-1], parts[1:]):
        pts = np.array(shape.points[a:b])
        lon, lat = tr.transform(pts[:, 0], pts[:, 1])
        if len(lon) >= 3: polys.append(Polygon(np.c_[lon, lat]).buffer(0))
    return MultiPolygon([p for p in polys if not p.is_empty]).buffer(0) if len(polys) > 1 else polys[0]
utm = Transformer.from_crs(32636, 4326, always_xy=True)
itm = Transformer.from_crs(2039, 4326, always_xy=True)
assets = []
# MPAs: declared only (STATUS_COD==1)
sf = shapefile.Reader(f'{B}/MPAs/MPAs in teritorrial waters Jan 2024', encoding='utf-8')
flds = [f[0] for f in sf.fields[1:]]
for sr in sf.shapeRecords():
    rec = dict(zip(flds, sr.record))
    if int(rec['STATUS_COD']) != 1: continue
    assets.append(dict(type='MPAs', name=rec['PARK_ENG_N'], cells=overlap_cells(shp_geom(sr.shape, utm))))
# Desalination: point k in [1,2,5,8,12,15,17,20] (1-based), cell containing all vertices (inpolygon incl. boundary)
names = {1: 'Maagan Michael', 2: 'Hadera', 5: 'Sorek1', 8: 'Palmahim', 12: 'Ashdod', 15: 'Ashkelon', 17: 'Sorek2', 20: 'Western Galilee'}
sf = shapefile.Reader(f'{B}/DesalinationPlants/DesalinationPlants')
shapes = sf.shapes()
for k, nm in names.items():
    pts = np.array(shapes[k-1].points); lon, lat = itm.transform(pts[:, 0], pts[:, 1])
    cells = []
    for r in range(501):
        if not (np.all(lat >= g[r]-1e-12) and np.all(lat <= g[r]+0.01+1e-12)): continue
        for c in range(501):
            if np.all(lon >= g[c]-1e-12) and np.all(lon <= g[c]+0.01+1e-12): cells.append((r, c))
    assets.append(dict(type='Desalination Plants', name=nm, cells=np.array(cells, int).reshape(-1, 2), lonlat=(float(lon.mean()), float(lat.mean()))))
# Power plants k in [1,2,3,4,6]
pp = {1: 'Haifa Power plant', 2: 'Hadera Power plant', 3: 'Tel Aviv Power plant', 4: 'Ashdod Power plant', 6: 'Ashkelon Power plant'}
sf = shapefile.Reader(f'{B}/PowerPlants/PowerPlant'); shapes = sf.shapes()
for k, nm in pp.items():
    assets.append(dict(type='Power Plants', name=nm, cells=overlap_cells(shp_geom(shapes[k-1], utm))))
# Ports: sitesAteret(8).pols (lon, lat)
S = sio.loadmat(f'{B}/sitesAteret.mat', squeeze_me=True, struct_as_record=False)['sitesAteret'][7]
pnames = ["Haifa Port","Hadera Port","Gatan Port","Ashdod Port","Ashkelon Port"]  # MATLAB string objects unreadable; order by latitude, matches Omri CSV names
for p, nm in zip(np.atleast_1d(S.pols), pnames):
    p = np.asarray(p, float); geom = Polygon(p[:, :2]).buffer(0)
    assets.append(dict(type='Ports', name=str(nm), cells=overlap_cells(geom)))
pickle.dump(assets, open(f'{B}/assets.pkl', 'wb'))
for a in assets: print(a['type'], '|', a['name'], '| ncells', len(a['cells']))
