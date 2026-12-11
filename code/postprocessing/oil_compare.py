"""Independent Python re-implementation of Omri's post-processing (Oil_Conc_map.m + Days_above_threshold_*.m)
applied to his own OpenDrift output for E65 / GENERIC MEDIUM CRUDE / 20180615 / 30,000 t.
Compares (1) the 501x501x985 concentration cube with his .mat, (2) asset exposure hours with Summary30000t."""
import numpy as np, netCDF4, scipy.io as sio, os, sys, math, struct
def _pip(px, py, poly):                                  # ray-casting point-in-polygon, vectorised over points
    x, y = poly[:, 0], poly[:, 1]; inside = np.zeros(np.shape(px), bool); j = len(x) - 1
    for i in range(len(x)):
        cond = ((y[i] > py) != (y[j] > py)) & (px < (x[j]-x[i])*(py-y[i])/(y[j]-y[i]+1e-300) + x[i])
        inside ^= cond; j = i
    return inside
def _seg_x(p1, p2, q1, q2):
    d = lambda a, b, c: (c[0]-a[0])*(b[1]-a[1]) - (c[1]-a[1])*(b[0]-a[0])
    return (d(p1, p2, q1)*d(p1, p2, q2) < 0) and (d(q1, q2, p1)*d(q1, q2, p2) < 0)
def overlaps(poly, x0, y0, x1, y1):
    cx = np.array([x0, x1, x1, x0]); cy = np.array([y0, y0, y1, y1])
    if _pip(cx, cy, poly).any(): return True
    if ((poly[:, 0] > x0) & (poly[:, 0] < x1) & (poly[:, 1] > y0) & (poly[:, 1] < y1)).any(): return True
    sq = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(len(poly) - 1):
        for k in range(4):
            if _seg_x(poly[i], poly[i+1], sq[k], sq[(k+1) % 4]): return True
    return False
D = os.path.expanduser('~/oil_figs/data')
NC = sys.argv[1]
MAT = f'{D}/max30000/Alldepth_conc_Large_spillE65_GENERIC MEDIUM CRUDE_20180615_42_days.mat'

# ---------------- read OpenDrift output (trajectory x time)
ds = netCDF4.Dataset(NC)
print('dims', {k: len(v) for k, v in ds.dimensions.items()}, 'time step (s):', float(np.diff(ds['time'][:2])[0]))
lon = ds['lon'][:].filled(np.nan).T; lat = ds['lat'][:].filled(np.nan).T      # -> (time, particle) as in MATLAB
z = ds['z'][:].filled(np.nan).T; mass = ds['mass_oil'][:].filled(0).T
print('particles', lon.shape[1], 'steps', lon.shape[0], 'seed depth range', np.nanmin(z[0]), np.nanmax(z[0]))
print('mass seeded total (t) at end of release ~', np.nansum(mass[24*14]) / 1000)
nT = lon.shape[0]

# ---------------- grid + WGS84 quadrangle areas (equivalent of MATLAB areaquad on wgs84Ellipsoid)
a, f = 6378137.0, 1/298.257223563; e = math.sqrt(f*(2-f))
def q(phi):
    s = np.sin(phi); return (1-e*e)*(s/(1-e*e*s*s) - np.log((1-e*s)/(1+e*s))/(2*e))
def areaquad(lat1, lon1, lat2, lon2):
    return a*a/2*np.deg2rad(lon2-lon1)*(q(np.deg2rad(lat2)) - q(np.deg2rad(lat1)))
node = 31 + np.arange(501)*0.01
area = areaquad(node, 31, node+0.01, 31.01)            # depends on lat only, (501,)

def matlab_round2(x):                                    # MATLAB round(x,2): half away from zero
    return np.sign(x)*np.floor(np.abs(x)*100 + 0.5)

depth = [0, 1, 5, 30, 50, 100, 300, 500, 700, 1000, 1300, 1600, 2000, 2500, 3000]
cube = np.zeros((nT, 501, 501), np.float32)              # (time, lat, lon) — max over layers
ri = matlab_round2(lat) - 3100; ci = matlab_round2(lon) - 3100
valid = np.isfinite(lat) & (mass != 0) & (ri >= 0) & (ri <= 500) & (ci >= 0) & (ci <= 500)
lost = (np.isfinite(lat) & (mass != 0) & ~valid)
print('element-steps with oil outside the 31-36 grid (silently dropped):', int(lost.sum()),
      f'= {100*lost.sum()/(np.isfinite(lat)&(mass!=0)).sum():.2f}% ; max mass share lost in a step:',
      f'{100*np.nanmax(np.where(lost, mass, 0).sum(1)/np.maximum(mass.sum(1),1e-9)):.1f}%')
for j in range(14):
    s, e_ = depth[j], depth[j+1]
    sel = valid & (z <= -s) & (z > -e_)
    t_idx, p_idx = np.nonzero(sel)
    M = np.zeros((nT, 501, 501))
    np.add.at(M, (t_idx, ri[sel].astype(int), ci[sel].astype(int)), mass[sel])
    C = 1e6 * M / (area[None, :, None] * (e_ - s))
    np.maximum(cube, C.astype(np.float32), out=cube)
print('python cube max', cube.max())

# ---------------- compare with Omri's cube
ref = sio.loadmat(MAT, variable_names=['Alldepth_conc_grided'])['Alldepth_conc_grided']   # (lat, lon, time)
ref = np.moveaxis(ref, 2, 0).astype(np.float32)
diff = np.abs(cube - ref); rel = diff / np.maximum(ref, 1e-6)
print('CUBE: max |diff| =', diff.max(), 'ppb ; cells with rel diff > 1e-4:', int((rel > 1e-4).sum()), 'of', int((ref > 0).sum()), 'non-zero')
print('CUBE: max of time-max map, run vs Omri:', cube.max(), ref.max())
A, B = cube.max(0), ref.max(0)
for thr in (66, 500, 1000):
    a, b = A > thr, B > thr
    print(f'FOOTPRINT >{thr} ppb: run {a.sum()} cells, Omri {b.sum()} cells, Jaccard overlap {(a & b).sum()/max((a | b).sum(), 1):.2f}')
m = (A > 0) | (B > 0)
print('log10(C+1) correlation of time-max maps:', np.corrcoef(np.log10(A[m] + 1), np.log10(B[m] + 1))[0, 1].round(3))
np.save(NC.replace('_drift.nc', '_cmax.npy'), A)

# ---------------- exposure hours per asset (replicating the MATLAB mask logic: any overlap with [node, node+0.01] square)
sys.path.insert(0, os.path.expanduser('~/oil_figs'))
from figlib_min import load_layer, utm36, itm
lonn = node; latn = node
def mask_for(poly):
    poly = np.asarray(poly, float); mn = poly.min(0); mx = poly.max(0)
    rs = range(int(np.floor(mn[1]*100+1e-9))-3100, int(np.ceil(mx[1]*100-1e-9))-3100 + 1)
    cs = range(int(np.floor(mn[0]*100+1e-9))-3100, int(np.ceil(mx[0]*100-1e-9))-3100 + 1)
    cells = [(r, c) for r in rs for c in cs
             if overlaps(poly, lonn[c], latn[r], lonn[c]+0.01, latn[r]+0.01)]
    return cells
def hours(cells, thr, cub):
    if not cells: return 0, 0.0
    r, c = zip(*cells); v = cub[:, list(r), list(c)]
    above = v > thr; return int(above.any(1).sum()), float(v[above].max()) if above.any() else 0.0

res = []
ps, _ = load_layer(f'{D}/shapesAteret/PowerPlants/PowerPlant', utm36)
for k, nm in zip([0, 1, 2, 3, 5], ['Haifa Power plant', 'Hadera Power plant', 'Tel Aviv Power plant', 'Ashdod Power plant', 'Ashkelon Power plant']):
    cl = mask_for(ps[k][0]); res.append(('Power Plants', nm, *hours(cl, 1000, cube), *hours(cl, 1000, ref)))
ds_, dr = load_layer(f'{D}/shapesAteret/DesalinationPlants/DesalinationPlants', itm)
for k, nm in zip([0, 1, 4, 7, 11, 14, 16, 19], ['Maagan Michael', 'Hadera', 'Sorek1', 'Palmahim', 'Ashdod', 'Ashkelon', 'Sorek2', 'Western Galilee']):
    cl = mask_for(ds_[k][0]); res.append(('Desalination Plants', nm, *hours(cl, 500, cube), *hours(cl, 500, ref)))
pm = sio.loadmat(f'{D}/shapesAteret/sitesAteret.mat', squeeze_me=True, struct_as_record=False)['sitesAteret'][7].pols
for p, nm in zip(pm, ['Haifa Port', 'Hadera Port', 'HMB', 'Ashdod Port', 'Ashkelon Port']):
    cl = mask_for(np.asarray(p)); res.append(('Ports', nm, *hours(cl, 1000, cube), *hours(cl, 1000, ref)))
ms, mr = load_layer(f'{D}/shapesAteret/MPAs/MPAs in teritorrial waters Jan 2024', utm36)
for s, r in zip(ms, mr):
    if r.get('STATUS_COD', '').strip() in ('1', '1.0', '1.00000000000'):
        cl = sorted(set(c for part in s for c in mask_for(part)))
        res.append(('MPAs', r['PARK_ENG_N'], *hours(cl, 66, cube), *hours(cl, 66, ref)))
np.save(NC.replace('_drift.nc', '_hours.npy'), np.array(res, dtype=object), allow_pickle=True)
for row in res: print('|'.join(map(str, row)))
