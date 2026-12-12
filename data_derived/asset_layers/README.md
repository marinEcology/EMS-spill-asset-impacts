# Asset layers (WGS84, EPSG:4326)

Spatial layers used to compute asset exposure (Methods; Fig. 1). One GeoPackage (`asset_layers.gpkg`) with the layers below, plus a GeoJSON copy of each.

| Layer | Features | Content |
|---|---|---|
| `mpas` | 11 | Marine protected areas in Israeli territorial waters (polygons). `number` and `abbrev` match Fig. 1b and Fig. 5 (1-11, north to south). |
| `desalination_plants` | 8 | Desalination plants (points; centroid of the source footprint). Exposure was taken from the 0.01° grid cell containing each point. |
| `port_analysis_areas` | 5 | Port analysis areas (0.083° x 0.083° squares, about 8 x 9 km): Haifa, Hadera, Hadera marine buoy (HMB), Ashdod, Ashkelon. |
| `power_plants` | 6 | Power-plant footprints (polygons); Ashdod (Eshkol) consists of two polygons. |
| `israel_eez` | 1 | Outline of Israel's exclusive economic zone. |
| `release_sites` | 6 | Offshore release locations and release depths (Supplementary Table S1). |

Licence: these geometries are © Society for the Protection of Nature in Israel (SPNI) and are not covered by the MIT licence of the code; please contact SPNI for reuse.

Source: asset layers compiled by the Society for the Protection of Nature in Israel (SPNI) for this study (MPA boundaries as of January 2024); exported to WGS84 with `code/figures/submission/export_asset_layers*.py`.
