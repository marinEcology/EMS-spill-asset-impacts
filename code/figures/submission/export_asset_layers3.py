import geopandas as gpd
OUT='/data/iberenshtein/oil_figs/final1212/asset_layers'; G=f'{OUT}/asset_layers.gpkg'
pp=gpd.read_file(G, layer='power_plants')
c=pp.geometry.representative_point(); pp['lat']=c.y; pp=pp.sort_values('lat',ascending=False).reset_index(drop=True)
pp['name']=['Haifa','Hadera (Orot Rabin)','Tel Aviv (Reading)','Ashdod (Eshkol)','Ashdod (Eshkol)','Ashkelon (Rutenberg and Dorad)']
pp['note']=['','','','polygon 1 of 2','polygon 2 of 2','']
pp=pp.drop(columns=['lat']); pp.to_file(G, layer='power_plants', driver='GPKG'); pp.to_file(f'{OUT}/power_plants.geojson', driver='GeoJSON')
print(pp.drop(columns='geometry').to_string())
