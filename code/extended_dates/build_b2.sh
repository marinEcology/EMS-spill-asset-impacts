#!/bin/bash
# build currents for batch 2, sync to Hive, then submit the OpenDrift array there
cd /data/iberenshtein/oil_figs/ext
P=/data/iberenshtein/micromamba/envs/opendrift/bin/python
build() { [ -s currents/currents$1_42_days.nc ] || $P -u build_cmems_currents.py $1 currents > logs/cur_$1.log 2>&1; echo "$1 $(grep -c WROTE logs/cur_$1.log)" >> logs/cur_done_b2.txt; }
export -f build; export P
awk 'NF && $1 !~ /^#/ {print $1}' dates_run2.txt | xargs -P 4 -I{} bash -c 'build {}'
n=$(awk 'NF && $1 !~ /^#/' dates_run2.txt | wc -l)
for d in $(awk 'NF && $1 !~ /^#/ {print $1}' dates_run2.txt); do [ -s currents/currents${d}_42_days.nc ] || echo "MISSING $d"; done
rsync -a currents/ iberenshtein@hive02.haifa.ac.il:oilspill_cmems_ext_2026-11/forcing/currents/ --exclude '*.tmp'
scp -q dates_run2.txt iberenshtein@hive02.haifa.ac.il:oilspill_cmems_ext_2026-11/dates_run.txt
ssh iberenshtein@hive02.haifa.ac.il "cd oilspill_cmems_ext_2026-11 && sbatch --array=0-$((12*n-1))%48 scripts/array_ext.sbatch"
echo B2SUBMITTED
