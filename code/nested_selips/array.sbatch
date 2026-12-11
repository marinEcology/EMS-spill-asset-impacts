#!/bin/bash
#SBATCH -J od_nested
#SBATCH -p hive1d
#SBATCH -c 1
#SBATCH --mem=16G
#SBATCH -t 04:00:00
#SBATCH --array=0-287%48
#SBATCH -o /lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11/logs/%x_%A_%a.out
# 288 tasks = 2 modes (nested, lowres) x 6 sites x 12 dates x 2 oils; rate 100 m3/h (30,000 t); 3,000 t and 300 t by mass scaling
cd ~/oilspill_nested_2026-11
SITES=(E54 E65 H I G Tamar); OILS=(crude condensate); MODES=(nested lowres)
DATES=(20170106 20170124 20170701 20171201 20180615 20190106 20190111 20190202 20190701 20200106 20200314 20200625)
i=$SLURM_ARRAY_TASK_ID
m=${MODES[$((i/144))]}; r=$((i%144)); s=${SITES[$((r/24))]}; r=$((r%24)); d=${DATES[$((r/2))]}; o=${OILS[$((r%2))]}
out=drift_nc/$m/${s}_${o}_${d}_r100_${m}_drift.nc
if [ -s "$out" ] && grep -q "DONE.*${s}_${o}_${d}_r100_${m}" logs/done.txt 2>/dev/null; then echo skip $out; exit 0; fi
env/bin/python scripts/run_nested.py $s $o $d $m 100 && echo "DONE $out" >> logs/done.txt
