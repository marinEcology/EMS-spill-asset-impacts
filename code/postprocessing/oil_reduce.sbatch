#!/bin/bash
#SBATCH -J oilreduce
#SBATCH -A berenshtein
#SBATCH -p OldBees
#SBATCH -c 12
#SBATCH --mem=100G
#SBATCH -t 02:00:00
#SBATCH -o oilreduce_%j.log
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
source ~/isimip/activate.sh
cd /tmp && python ~/oil_figs/oil_reduce.py
