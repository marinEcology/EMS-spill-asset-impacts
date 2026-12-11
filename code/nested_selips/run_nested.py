"""Nested re-run of Omri Lapidot's OpenOil scenarios (asset paper), Nov 2026.
Same settings as Omri's opendriftInitFunctions_OL.py (OpenDrift 1.14.8); only the current readers differ.
Usage: python run_nested.py SITE OIL DATE MODE [M3_PER_HOUR]
  SITE in E54 E65 H I G Tamar; OIL in crude|condensate; DATE YYYYMMDD; MODE lowres|nested
  lowres = CMEMS only (Omri's setup); nested = SELIPS (all parts) first, CMEMS fallback.
"""
import sys, glob, os, datetime as dt
from collections import namedtuple
from opendrift.readers import reader_netCDF_CF_generic as rg
from opendrift.models.openoil import OpenOil

B = os.path.expanduser('~/oilspill_nested_2026-11')
S = namedtuple('S', 'lon lat z')
SITES = {'E54': S(33.8529, 32.2637, -700), 'E65': S(34.063029, 31.923470, -700),
         'H': S(33.419625, 33.066910, -1300), 'I': S(33.860217, 33.353644, -1600),
         'G': S(33.346193, 32.717234, -1050), 'Tamar': S(34.010577, 33.000471, -1350)}
OILS = {'crude': 'GENERIC MEDIUM CRUDE', 'condensate': 'SABLE ISLAND CONDENSATE'}
site, oil, date, mode = sys.argv[1:5]
rate = float(sys.argv[5]) if len(sys.argv) > 5 else 100.0
s = SITES[site]

o = OpenOil(loglevel=20)
low = rg.Reader(f'{B}/forcing/lowRes/currents{date}_42_days.nc')
wind = rg.Reader(f'{B}/forcing/wind/WindData.nc')
wave = rg.Reader(f'{B}/forcing/waves/cmems_mod_glo_wav_my_0.2deg_PT3H-i_1772748068516.nc')
if mode == 'nested':
    hi = [rg.Reader(f) for f in sorted(glob.glob(f'{B}/forcing/highRes/selips_currents{date}_41_days*.nc'))]
    assert hi, 'no SELIPS file'
    o.add_reader(hi + [low])          # priority: SELIPS parts, then CMEMS fallback (gaps, outside domain, NaN)
else:
    o.add_reader(low)
o.add_reader(wind); o.add_reader(wave)
o.set_config('drift:vertical_mixing', True)
o.set_config('seed:droplet_diameter_min_subsea', 0.000001)
o.set_config('seed:droplet_diameter_max_subsea', 0.0005)
o.set_config('general:seafloor_action', 'deactivate')
o.set_config('general:use_auto_landmask', True)
o.set_config('general:coastline_action', 'stranding')
o.set_config('processes:biodegradation', True)
o.set_config('biodegradation:method', 'Adcroft')
o.set_config('drift:horizontal_diffusivity', 1)
t0 = low.start_time
o.seed_elements(lon=s.lon, lat=s.lat, radius=50, number=3000, time=[t0, t0 + dt.timedelta(hours=14*24)],
                z=s.z, oil_type=OILS[oil], m3_per_hour=rate)
out = f'{B}/drift_nc/{mode}/{site}_{oil}_{date}_r{int(rate)}_{mode}_drift.nc'
o.run(end_time=low.end_time, outfile=out)   # same end as Omri's runs (CMEMS end, 984 h)
print('DONE', out, 'end', low.end_time, 'readers', [r for r in o.env.readers])
