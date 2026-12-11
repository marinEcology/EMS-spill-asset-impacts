#!/bin/bash
#SBATCH -J ext_rcmp
#SBATCH -p hive1d
#SBATCH -c 1
#SBATCH --mem=8G
#SBATCH -t 00:30:00
#SBATCH -o /lustre1/home/berenshtein/iberenshtein/oilspill_cmems_ext_2026-11/logs/repro_cmp.out
cd ~/oilspill_cmems_ext_2026-11; unset PYTHONPATH
PY=../oilspill_nested_2026-11/env/bin/python
sed "s#files = sorted(glob.glob(f'{B}/drift_nc/\*_drift.nc'))#files = sorted(glob.glob(f'{B}/repro/*_drift.nc'))#; s#out = f'{B}/runs/'#out = f'{B}/repro/'#" scripts/post_ext.py > repro/post_repro.py
grep -n "repro" repro/post_repro.py | head -3
$PY repro/post_repro.py 0
$PY - <<'E'
import numpy as np, pickle
A = pickle.load(open('/lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11/compare/assets/assets.pkl', 'rb'))
THR = {'MPAs': 66, 'Desalination Plants': 500, 'Ports': 1000, 'Power Plants': 1000}
a = np.load('/lustre1/home/berenshtein/iberenshtein/oilspill_cmems_ext_2026-11/repro/E65_crude_20180615_r100_lowres.npz')
b = np.load('/lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11/compare/runs/E65_crude_20180615_r100_lowres.npz')
tot = {}
for k, s in enumerate(A):
    da = (a['hourmax'][k] > THR[s['type']]).sum() / 24; db = (b['hourmax'][k] > THR[s['type']]).sum() / 24
    t = tot.setdefault(s['type'], [0, 0]); t[0] += da; t[1] += db
for t, (x, y) in tot.items(): print(f'{t:20s} days new-forcing rerun {x:7.2f}  earlier run {y:7.2f}  ratio {x / y if y else float("nan"):.2f}')
ca, cb = a['cmax'], b['cmax']
for thr in (66, 500):
    A1, B1 = ca > thr, cb > thr
    print(thr, 'ppb footprint cells', A1.sum(), B1.sum(), 'Jaccard %.2f' % ((A1 & B1).sum() / (A1 | B1).sum()))
print('peak', ca.max(), cb.max())
E
