#!/bin/bash

W=/data/iberenshtein/oil_figs/figs_ext; P=/data/iberenshtein/micromamba/envs/opendrift/bin/python
mkdir -p $W/data $W/out
rsync -a iberenshtein@hive02.haifa.ac.il:oilspill_cmems_ext_2026-11/out/figdata/ $W/data/
cd $W
$P mean_current.py 20150701 data/mean_current_20150701.npz
python3 -c "import numpy as np; print(list(np.load('/data/iberenshtein/oil_figs/si_season/cur/mean_20180615.npz').keys()))" 2>/dev/null || true
$P mk_figs_ext.py
# figlib OUT -> this folder
export MPLBACKEND=Agg
for s in fig6_worst.py; do
  echo "== $s"; $P -c "import figlib; figlib.OUT='$W/out'" 2>/dev/null
  $P - <<EOF 2>&1 | grep -vE 'Warning|warn' | tail -14
import sys; sys.path.insert(0, '/data/iberenshtein/oil_figs/fig1data'); sys.path.insert(0, '$W')
import figlib; figlib.OUT = '$W/out'
import matplotlib; matplotlib.use('Agg')
_save = figlib.save
def save(fig, name): fig.savefig(f'$W/out/{name}.pdf'); fig.savefig(f'$W/out/{name}.png', dpi=300)
figlib.save = save
src = open('$s').read().replace('from figlib import *', 'from figlib import *\nsave = figlib.save')
exec(compile(src, '$s', 'exec'))
EOF
done
ls -la out
