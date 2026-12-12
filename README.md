# EMS-spill-asset-impacts

Code for **"Quantifying multi-sectoral impacts of potential offshore hydrocarbon spills"**
(Lapidot, Pertzelan, Shabtay, Ramon, Sa'ar Minhar & Berenshtein; submitted to *Nature Sustainability*).

Provided to editors and reviewers as Supplementary Software. It will be made public on GitHub and archived on Zenodo with a DOI upon publication. Hard-coded paths in some scripts (Windows, HPC) point to the original computing environments and need to be adjusted locally.
(Igal Berenshtein, iberensht@univ.haifa.ac.il). The repository will be made public and archived on Zenodo
with a DOI on publication.

## Contents

| Folder | What |
|---|---|
| `code/simulation_original/` | Original OpenDrift/OpenOil scenario scripts (CMEMS and SELIPS-nested runs) used for the main analysis |
| `code/simulation/` | OpenDrift/OpenOil (v1.14.8) spill simulations: 6 release sites x 12 release dates x 3 volumes (300, 3,000, 30,000 t) x 2 oils (Generic Medium Crude, Sable Island Condensate), CMEMS 1/24° currents, ERA5 winds, CMEMS waves; SLURM scripts for the Haifa Hive cluster |
| `code/postprocessing/` | Gridding of particle output to 4D concentrations (0.01° x 14 depth layers), exposure hours above asset thresholds, Python re-implementation and check of the MATLAB post-processing |
| `code/nested_selips/` | Sensitivity analysis with SELIPS (~1 km) nested in CMEMS: forcing build, runs, post-processing, comparison figures (Supplementary Section 5) |
| `code/extended_dates/` | Robustness runs for 45 additional release dates, 2007–2025 (Supplementary Section 2) |
| `code/figures/` | Python (matplotlib) scripts for the main and supplementary figures |
| `matlab/` | MATLAB scripts: gridding of particle output to concentrations (`Oil_Conc_map.m`), exposure days above asset thresholds (`Days_above_threshold_*.m`) and economic losses with the disruption fraction f(C) (`EconomicCost_*.m`) |
| `data_derived/` | Derived tables behind the figures: exposure days and losses per scenario and asset (`Summary300t/3000t/30000t.xlsx`, `SELIPS_Summary30000t.xlsx`) and daily losses per asset (`EconomicKeys.xlsx`) |

## Data

- Ocean currents: CMEMS Mediterranean Sea Physics Reanalysis (MEDSEA_MULTIYEAR_PHY_006_004); waves: CMEMS Global Ocean Waves Reanalysis; winds: ECMWF ERA5.
- SELIPS currents: Israel Oceanographic and Limnological Research (IOLR), available from IOLR on request.
- Asset geometries: Society for the Protection of Nature in Israel.
- Model output (concentration fields, several TB) is not included; summary tables of exposure days and losses are.

## Running

File paths at the top of each script point to the authors' machines (Hive cluster, lab workstation) and must be edited.
Main dependencies: Python 3.11, OpenDrift 1.14.8, adios_db 1.2.7, numpy, xarray, netCDF4, pandas, geopandas, matplotlib, cartopy.

## Asset layers
`data_derived/asset_layers/` holds the MPA, desalination-plant, port-analysis-area, power-plant, EEZ and release-site layers (WGS84; GeoPackage and GeoJSON). See its README.
