#!/bin/bash
#SBATCH -J od_env
#SBATCH -A berenshtein
#SBATCH -p OldBees
#SBATCH -c 4
#SBATCH --mem=16G
#SBATCH -t 01:00:00
#SBATCH -o od_env_%j.log
# Build an isolated OpenDrift 1.14.8 environment (version used by Omri), on Python 3.11
source /etc/profile >/dev/null 2>&1; module load python/3.11.8 2>/dev/null; unset PYTHONPATH
PY=$(command -v python3.11 || echo /data/apps/python/3.11.8/bin/python3.11)
echo "using $PY: $($PY --version)"
cd ~/oil_figs && rm -rf odenv && $PY -m venv odenv && source odenv/bin/activate
python --version
pip install -q --upgrade pip wheel
# adios_db is not on PyPI: install NOAA's 1.2.7 release (same as Omri's venv) from GitHub first
pip install -q "git+https://github.com/NOAA-ORR-ERD/adios_oil_database.git@v1.2.7#subdirectory=adios_db"
pip install -q "opendrift==1.14.8" roaring-landmask
pip list 2>/dev/null | grep -i -E "^opendrift|adios|^numpy|^xarray|netcdf4|roaring"
python - <<'EOF'
import opendrift
from opendrift.models.openoil import OpenOil
o = OpenOil(loglevel=50)
print('opendrift', opendrift.__version__, '| crude in DB:', 'GENERIC MEDIUM CRUDE' in o.oiltypes, '| condensate:', 'SABLE ISLAND CONDENSATE' in o.oiltypes)
EOF
