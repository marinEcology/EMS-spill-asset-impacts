#!/bin/bash
#SBATCH -J cmp_post
#SBATCH -p hive1d
#SBATCH -c 1
#SBATCH --mem=6G
#SBATCH -t 01:00:00
#SBATCH -a 0-287%60
#SBATCH -o /lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11/logs/post_%a.out
cd /lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11/compare
../env/bin/python post.py $SLURM_ARRAY_TASK_ID
