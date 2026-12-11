#!/bin/bash
#SBATCH -J od_rerun
#SBATCH -A berenshtein
#SBATCH -p hive1d
#SBATCH -c 2
#SBATCH --mem=32G
#SBATCH -t 12:00:00
#SBATCH --array=1-3
#SBATCH -o od_rerun_%A_%a.log
export LD_LIBRARY_PATH=/data/apps/python/3.11.8/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
unset PYTHONPATH
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK OPENBLAS_NUM_THREADS=$SLURM_CPUS_PER_TASK MKL_NUM_THREADS=$SLURM_CPUS_PER_TASK
source ~/oil_figs/odenv/bin/activate
cd /tmp && python ~/oil_figs/od_run.py
