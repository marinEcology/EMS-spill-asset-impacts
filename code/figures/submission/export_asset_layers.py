import sys, os, json
sys.path.insert(0, '/data/iberenshtein/oil_figs/fig1data'); os.chdir('/data/iberenshtein/oil_figs/fig1data')
import matplotlib; matplotlib.use('Agg')
src = open('fig1_bathy_v2.py', encoding='utf-8').read()
cut = src.index("PORT_N = ")
cut = src.index('\n', cut) + 1
exec(src[:cut])
import numpy as np, geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon, Point
OUT = '/data/iberenshtein/oil_figs/final1212/asset_layers'; os.makedirs(OUT, exist_ok=True)
# inspect power plant + desal records
ps2, pr2 = load_layer('PowerPlants/PowerPlant', utm36)
print('PP fields', [dict(r) if hasattr(r,'keys') else r for r in pr2][:6])
print('desal index', list(desal.index))
print('mpa names N->S', names_ns)
def poly(rings):
    rings=[np.asarray(r) for r in rings]
    return Polygon(rings[0]) if len(rings)==1 else MultiPolygon([Polygon(r) for r in rings])
MPA_ABBR = ['YRHA','IHRN','AKH','YRK','SHQ','YDHB','IHDM','YGD','HNZ','YED','YSH']
rows=[]
for i,n in enumerate(names_ns):
    geoms=[poly(s) if isinstance(s,list) else Polygon(np.asarray(s)) for m,s in mpas if m==n]
    from shapely.ops import unary_union
    rows.append(dict(number=i+1, abbrev=MPA_ABBR[i], name=n, geometry=unary_union(geoms)))
gpd.GeoDataFrame(rows, crs='EPSG:4326').to_file(f'{OUT}/asset_layers.gpkg', layer='mpas', driver='GPKG')
gpd.GeoDataFrame([dict(name=k, geometry=Point(r.x, r.y)) for k, r in desal.iterrows()], crs='EPSG:4326').to_file(f'{OUT}/asset_layers.gpkg', layer='desalination_plants', driver='GPKG')
gpd.GeoDataFrame([dict(name=n, geometry=Polygon(b)) for n, b in zip(PORT_N, ports_box)], crs='EPSG:4326').to_file(f'{OUT}/asset_layers.gpkg', layer='port_analysis_areas', driver='GPKG')
gpd.GeoDataFrame([dict(id=i+1, geometry=poly(s) if isinstance(s,list) else Polygon(np.asarray(s))) for i,s in enumerate(ps2)], crs='EPSG:4326').to_file(f'{OUT}/asset_layers.gpkg', layer='power_plants', driver='GPKG')
gpd.GeoDataFrame([dict(name='Israel EEZ', geometry=Polygon(eez))], crs='EPSG:4326').to_file(f'{OUT}/asset_layers.gpkg', layer='israel_eez', driver='GPKG')
print('ok')
