#!/bin/bash
#SBATCH -J od_pilot
#SBATCH -p hive1d
#SBATCH -c 2
#SBATCH --mem=24G
#SBATCH -t 12:00:00
#SBATCH -o /lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11/logs/%x_%j.out
cd ~/oilspill_nested_2026-11
env/bin/python scripts/run_nested.py E65 crude 20180615 lowres 100
env/bin/python scripts/run_nested.py E65 crude 20180615 nested 100
