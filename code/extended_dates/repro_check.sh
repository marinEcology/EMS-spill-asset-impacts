#!/bin/bash
#SBATCH -J ext_repro
#SBATCH -p hive1d
#SBATCH -c 1
#SBATCH --mem=16G
#SBATCH -t 01:00:00
#SBATCH -o /lustre1/home/berenshtein/iberenshtein/oilspill_cmems_ext_2026-11/logs/repro.out
# reproduce an original scenario with the extended forcing files and compare with the earlier CMEMS run
cd ~/oilspill_cmems_ext_2026-11; unset PYTHONPATH
PY=../oilspill_nested_2026-11/env/bin/python
mkdir -p repro
sed "s#{B}/drift_nc/#{B}/repro/#" scripts/run_ext.py > repro/run_repro.py
$PY repro/run_repro.py E65 crude 20180615 100 > /dev/null 2>&1
$PY - <<'E'
import xarray as xr, numpy as np
a = xr.open_dataset('/lustre1/home/berenshtein/iberenshtein/oilspill_cmems_ext_2026-11/repro/E65_crude_20180615_r100_lowres_drift.nc')
b = xr.open_dataset('/lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11/drift_nc/lowres/E65_crude_20180615_r100_lowres_drift.nc')
for v in ('lon', 'lat', 'z', 'mass_oil'):
    x, y = a[v].values, b[v].values
    print(v, x.shape == y.shape, 'max abs diff', float(np.nanmax(np.abs(x - y))), 'nan-pattern equal', bool((np.isnan(x) == np.isnan(y)).all()))
E
