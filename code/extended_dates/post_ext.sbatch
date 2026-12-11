#!/bin/bash
#SBATCH -J ext_post
#SBATCH -p hive1d
#SBATCH -c 1
#SBATCH --mem=6G
#SBATCH -t 01:00:00
#SBATCH -o /lustre1/home/berenshtein/iberenshtein/oilspill_cmems_ext_2026-11/logs/post_%a.out
# submit with --array=0-$((NFILES-1))%60
cd /lustre1/home/berenshtein/iberenshtein/oilspill_cmems_ext_2026-11
unset PYTHONPATH
../oilspill_nested_2026-11/env/bin/python scripts/post_ext.py $SLURM_ARRAY_TASK_ID
