# EMS-spill-asset-impacts

Code for **"Quantifying multi-sectoral impacts of potential offshore hydrocarbon spills"**
(Lapidot, Pertzelan, Shabtay, Ramon, Sa'ar Minhar & Berenshtein; submitted to *Nature Sustainability*).

Provided to editors and reviewers as Supplementary Software. It will be made public on GitHub and archived on Zenodo with a DOI upon publication. Hard-coded paths in some scripts (Windows, HPC) point to the original computing environments and need to be adjusted locally.

Contact: Igal Berenshtein (iberensht@univ.haifa.ac.il).

## Contents

| Folder | What |
|---|---|
| `code/simulation_original/` | OpenDrift/OpenOil (v1.14.8) scenario driver used for the main analysis: 6 release sites x 12 release dates x 3 volumes (300, 3,000, 30,000 t) x 2 oils (Generic Medium Crude, Sable Island Condensate) = 432 runs; CMEMS 1/24° currents, ERA5 winds, CMEMS waves (and SELIPS-nested variant) |
| `code/simulation/` | Single-scenario reproducibility re-run of the worst case (E65, crude, 15 June 2018, 30,000 t) on the Haifa Hive cluster (SLURM) |
| `code/postprocessing/` | Gridding of particle output to 4D concentrations (0.01° x 14 depth layers), exposure hours above asset thresholds, Python re-implementation and check of the MATLAB post-processing |
| `code/nested_selips/` | Sensitivity analysis with SELIPS (~1 km) nested in CMEMS: forcing build, runs, post-processing, comparison figures (Supplementary Section 5) |
| `code/extended_dates/` | Robustness runs for 45 additional release dates, 2007–2025 (Supplementary Section 2) |
| `code/figures/submission/` | **Final scripts for the submitted figures** (see table below); other files in `code/figures/` are earlier versions kept for provenance |
| `code/figures/selips/` | Wrappers producing the SELIPS figures (Supplementary Figs S5-S7) |
| `matlab/` | MATLAB scripts (Omri Lapidot): shipping-route exposure and oil-vessel overlap index (`shipping/`, Supplementary Section 4, Fig. S4); gridding of particle output to concentrations (`Oil_Conc_map.m`), exposure days above asset thresholds (`Days_above_threshold_*.m`) and economic losses with the disruption fraction f(C) (`EconomicCost_*.m`) |
| `data_derived/` | `figure_inputs/`: gridded maximum-concentration fields, mean currents, scenario summary tables and effective-days table read by the figure scripts; `asset_layers/`: asset geometries; plus derived tables: exposure days and losses per scenario and asset (`Summary300t/3000t/30000t.xlsx`, `SELIPS_Summary30000t.xlsx`) and daily losses per asset (`EconomicKeys.xlsx`) |

## Data

- Ocean currents: CMEMS Mediterranean Sea Physics Reanalysis (MEDSEA_MULTIYEAR_PHY_006_004); waves: CMEMS Global Ocean Waves Reanalysis; winds: ECMWF ERA5.
- SELIPS currents: Israel Oceanographic and Limnological Research (IOLR), available from IOLR on request.
- Asset geometries: Society for the Protection of Nature in Israel.
- Raw model output (particle files and hourly 4D concentration fields, several TB) is not included; gridded maximum-concentration fields and all summary tables needed to redraw the figures are (`data_derived/figure_inputs/`).
- Asset geometries are © Society for the Protection of Nature in Israel and are not covered by the MIT licence of the code.

## Running

File paths at the top of each script point to the authors' machines (Hive cluster, lab workstation) and must be edited.
Main dependencies: Python 3.11, OpenDrift 1.14.8, adios_db 1.2.7, numpy, xarray, netCDF4, pandas, geopandas, matplotlib, cartopy.

## Asset layers
`data_derived/asset_layers/` holds the MPA, desalination-plant, port-analysis-area, power-plant, EEZ and release-site layers (WGS84; GeoPackage and GeoJSON). See its README.

## Figures: scripts and inputs

| Figure / table | Script | Inputs (`data_derived/`) |
|---|---|---|
| Fig. 1 | `code/figures/submission/fig1_bathy_v2.py` | `asset_layers/`, ETOPO1 bathymetry, Natural Earth coastlines |
| Fig. 2 | `submission/fig2_CMEMS.py` | `figure_inputs/summary_fig2_1209.pkl` |
| Fig. 3, Supp. Fig. S6 | `submission/fig3_CMEMS.py`, `fig3_SELIPS.py` | `figure_inputs/summary_cmems_1209.pkl`, `summary_selips_1209.pkl` |
| Fig. 4 | `submission/fig4_maps144.py` | `figure_inputs/cmax30000.npz` |
| Fig. 5, Supp. Fig. S7 | `submission/fig5_CMEMS.py`, `fig5_SELIPS.py` | `figure_inputs/summary_cmems_1209.pkl`, `summary_selips_1209.pkl` |
| Fig. 6 | `submission/fig6_CMEMS.py` + `sankey3.py` | `figure_inputs/worst_case_1209.csv`, `cmax30000.npz`, `mean_20180615.npz` |
| Supp. Fig. S1 | plotting script available on request | `Summary30000t.xlsx`, `Summary3000t.xlsx` (exposure hours per asset and scenario) |
| Supp. Fig. S2 (57 release dates) | plotting script available on request; table built by `code/extended_dates/summarize_ext.py` | `figure_inputs/summary_all_ext.pkl` |
| Supp. Fig. S3 | `code/figures/figS_oiltype.py` | `figure_inputs/cmax30000.npz` |
| Supp. Fig. S4 | `matlab/shipping/Risk_analysis.m` | EMODnet vessel density (public), model output |
| Supp. Fig. S5 | `code/figures/selips/run_s4_overlay.py`, `run_selips_figs.py` | `figure_inputs/selips/`, `figure_inputs/maps_30000t.npz` |
| Supp. Fig. S8 | `submission/figS7.py` | `figure_inputs/Sensitivity_loss_functions_CMEMS_vs_SELIPS.csv` |
| Supp. Fig. S9, Table S3 | `code/postprocessing/effdays.py` (computation); plotting script available on request | `figure_inputs/effdays_all.csv` |
| Supp. Tables S2, S4 | — | `EconomicKeys.xlsx`, `Summary30000t.xlsx` |

`submission/figlib.py` sets a minimum font size; run the scripts with `MINFONT=7 FIGSCALE=0.78` (Figs 1, 4) or `MINFONT=7 FIGSCALE=0.9` (Figs 3, 5, 6, S6, S7) to reproduce the submitted layouts (Fig. 2 has its own size settings).
