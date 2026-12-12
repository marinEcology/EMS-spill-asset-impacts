import geopandas as gpd, os
from shapely.geometry import Point
OUT='/data/iberenshtein/oil_figs/final1212/asset_layers'; G=f'{OUT}/asset_layers.gpkg'
pp=gpd.read_file(G, layer='power_plants')
pp['lat']=pp.geometry.centroid.y; pp['lon']=pp.geometry.centroid.x
print(pp[['id','lon','lat']].round(3).to_string()); print('area km2', (pp.to_crs(32636).area/1e6).round(3).tolist())
pp=pp.sort_values('lat',ascending=False).reset_index(drop=True)
names=['Haifa','Hadera (Orot Rabin)','Tel Aviv (Reading)','Ashdod (Eshkol)','Ashkelon (Rutenberg and Dorad)']
if len(pp)==5: pp['name']=names
pp=pp.drop(columns=['lat','lon','id']); pp.to_file(G, layer='power_plants', driver='GPKG')
sites=[('Tamar',33.000471,34.010577,1350),('G',32.717234,33.346193,1050),('I',33.353644,33.860217,1600),('H',33.066910,33.419625,1300),('E65',31.923470,34.063029,700),('E54',32.2637,33.8529,700)]
gpd.GeoDataFrame([dict(site=s,release_depth_m=d,geometry=Point(lo,la)) for s,la,lo,d in sites],crs='EPSG:4326').to_file(G,layer='release_sites',driver='GPKG')
for lay in ['mpas','desalination_plants','port_analysis_areas','power_plants','israel_eez','release_sites']:
    g=gpd.read_file(G,layer=lay); g.to_file(f'{OUT}/{lay}.geojson',driver='GeoJSON'); print(lay,len(g), list(g.columns))
m=gpd.read_file(G,layer='mpas'); print((m.to_crs(32636).area/1e6).round(2).tolist())
