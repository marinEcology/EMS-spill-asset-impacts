#!/bin/bash
#SBATCH -J od_ext
#SBATCH -p hive1d
#SBATCH -c 1
#SBATCH --mem=16G
#SBATCH -t 04:00:00
#SBATCH -o /lustre1/home/berenshtein/iberenshtein/oilspill_cmems_ext_2026-11/logs/%x_%A_%a.out
# one task = site x oil x date; dates from dates_run.txt (first column); submit with --array=0-$((12*N-1))%48
cd ~/oilspill_cmems_ext_2026-11
mapfile -t DATES < <(awk 'NF && $1 !~ /^#/ {print $1}' dates_run.txt)
SITES=(E54 E65 H I G Tamar); OILS=(crude condensate)
i=$SLURM_ARRAY_TASK_ID
d=${DATES[$((i/12))]}; r=$((i%12)); s=${SITES[$((r/2))]}; o=${OILS[$((r%2))]}
out=drift_nc/${s}_${o}_${d}_r100_lowres_drift.nc
if [ -s "$out" ] && grep -q "DONE.*${s}_${o}_${d}_r100" logs/done.txt 2>/dev/null; then echo skip $out; exit 0; fi
unset PYTHONPATH
../oilspill_nested_2026-11/env/bin/python scripts/run_ext.py $s $o $d 100 && echo "DONE $out" >> logs/done.txt
