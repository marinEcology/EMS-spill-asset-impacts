"""Re-run of Omri's scenario E65 / GENERIC MEDIUM CRUDE / 2018-06-15 / 30,000 t with his exact settings
(copied from opendriftInitFunctions_OL.py; only the file paths differ). Replicate id from SLURM array."""
import os, sys, random
from datetime import timedelta
from opendrift.readers import reader_netCDF_CF_generic
from opendrift.models.openoil import OpenOil

rep = int(os.environ.get('SLURM_ARRAY_TASK_ID', '1'))
F = os.path.expanduser('~/oil_figs/data/forcing/')
OUT = os.path.expanduser(f'~/oil_figs/data/rerun/E65_GENERIC MEDIUM CRUDE_20180615_42_days_rep{rep}_drift.nc')
os.makedirs(os.path.dirname(OUT), exist_ok=True)

o = OpenOil(loglevel=20)
reader_wind = reader_netCDF_CF_generic.Reader(F + 'WindData.nc')
reader_wave = reader_netCDF_CF_generic.Reader(F + 'cmems_mod_glo_wav_my_0.2deg_PT3H-i_1772748068516.nc')
reader_currentLowRes = reader_netCDF_CF_generic.Reader(F + 'LowRes/currents20180615_42_days.nc')
o.add_reader(reader_currentLowRes); o.add_reader(reader_wind); o.add_reader(reader_wave)
o.set_config('drift:vertical_mixing', True)
o.set_config('seed:droplet_diameter_min_subsea', 0.000001)
o.set_config('seed:droplet_diameter_max_subsea', 0.0005)
o.set_config('general:seafloor_action', 'deactivate')
o.set_config('general:use_auto_landmask', True)
o.set_config('general:coastline_action', 'stranding')
o.set_config('processes:biodegradation', True)
o.set_config('biodegradation:method', 'Adcroft')
o.set_config('drift:horizontal_diffusivity', 1)
t0 = reader_currentLowRes.start_time
o.seed_elements(lon=34.063029, lat=31.923470, radius=50, number=3000, time=[t0, t0 + timedelta(hours=14*24)],
                z=-700, oil_type='GENERIC MEDIUM CRUDE', m3_per_hour=100)
o.run(outfile=OUT)
print('done', OUT)
