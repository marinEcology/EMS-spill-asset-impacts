#!/bin/bash
#SBATCH -J cmp_fig
#SBATCH -p hive1d
#SBATCH -c 2
#SBATCH --mem=24G
#SBATCH -t 02:00:00
#SBATCH -o /lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11/logs/fig.out
cd /lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11/compare
../env/bin/python figures.py
