"""Download ERA5 hourly 10-m wind (u10, v10) for 31-36E, 31-36N from NCAR RDA ds633.0 (OPeNDAP)
and write WindData_<y0>_<y1>.nc in the same layout as the paper's WindData.nc (ECMWF/CDS ERA5).
Verified 2026-11-25: RDA values equal WindData.nc to <3e-4 m/s (Jan 2018).
Usage: python fetch_wind.py 2007-01 2026-03 OUTDIR
"""
import sys, os, time, calendar, datetime as dt
import numpy as np, netCDF4 as nc
from concurrent.futures import ThreadPoolExecutor

a, b, OUT = sys.argv[1:4]
os.makedirs(f'{OUT}/months', exist_ok=True)
REF = nc.Dataset('/data/iberenshtein/oil_figs/forcing/WindData.nc')
RLON = REF['longitude'][:].astype(float); RLAT = REF['latitude'][:].astype(float)
URL = 'https://thredds.rda.ucar.edu/thredds/dodsC/files/g/d633000/e5.oper.an.sfc/{ym}/e5.oper.an.sfc.{code}.ll025sc.{ym}0100_{ym}{nd:02d}23.nc'
CODES = {'u10': ('128_165_10u', 'VAR_10U'), 'v10': ('128_166_10v', 'VAR_10V')}

def months():
    y, m = map(int, a.split('-')); y1, m1 = map(int, b.split('-'))
    while (y, m) <= (y1, m1):
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)

def get(ym_var):
    (y, m), var = ym_var
    f = f'{OUT}/months/{var}_{y}{m:02d}.npz'
    if os.path.exists(f): return f
    code, vname = CODES[var]; nd = calendar.monthrange(y, m)[1]
    url = URL.format(ym=f'{y}{m:02d}', code=code, nd=nd)
    for k in range(6):
        try:
            d = nc.Dataset(url)
            lon = d['longitude'][:].astype(float); lat = d['latitude'][:].astype(float)
            j = [int(np.argmin(abs(lon - x))) for x in RLON]; i = [int(np.argmin(abs(lat - y_))) for y_ in RLAT]
            assert np.allclose(lon[j], RLON) and np.allclose(lat[i], RLAT)
            sl_i = slice(min(i), max(i) + 1); sl_j = slice(min(j), max(j) + 1)
            arr = np.asarray(d[vname][:, sl_i, sl_j], dtype=np.float32)
            la = lat[sl_i]; lo = lon[sl_j]
            arr = arr[:, [int(np.argmin(abs(la - y_))) for y_ in RLAT]][:, :, [int(np.argmin(abs(lo - x))) for x in RLON]]
            tt = nc.num2date(d['time'][:], d['time'].units, only_use_cftime_datetimes=False)
            hrs = np.array([(t - dt.datetime(1900, 1, 1)).total_seconds() / 3600 for t in tt])
            assert len(hrs) == nd * 24, (len(hrs), nd)
            np.savez(f + '.tmp.npz', a=arr, t=hrs); os.replace(f + '.tmp.npz', f)
            print('ok', var, y, m, flush=True); return f
        except Exception as e:
            print('retry', var, y, m, k, repr(e)[:120], flush=True); time.sleep(30 * (k + 1))
    raise RuntimeError(f'failed {var} {y}-{m}')

jobs = [(ym, v) for ym in months() for v in CODES]
with ThreadPoolExecutor(6) as ex: list(ex.map(get, jobs))

# merge
U = []; V = []; T = []
for ym in months():
    du = np.load(f'{OUT}/months/u10_{ym[0]}{ym[1]:02d}.npz'); dv = np.load(f'{OUT}/months/v10_{ym[0]}{ym[1]:02d}.npz')
    assert np.array_equal(du['t'], dv['t']); U.append(du['a']); V.append(dv['a']); T.append(du['t'])
U = np.concatenate(U); V = np.concatenate(V); T = np.concatenate(T)
assert np.all(np.diff(T) == 1), 'time gaps'
fo = f'{OUT}/WindData_{a[:4]}_{b[:4]}.nc'
o = nc.Dataset(fo + '.tmp', 'w')
o.createDimension('longitude', len(RLON)); o.createDimension('latitude', len(RLAT)); o.createDimension('time', None)
for name in ('longitude', 'latitude'):
    v = o.createVariable(name, 'f4', (name,)); v.setncatts({k: REF[name].getncattr(k) for k in REF[name].ncattrs()}); v[:] = REF[name][:]
v = o.createVariable('time', 'i4', ('time',)); v.setncatts({k: REF['time'].getncattr(k) for k in REF['time'].ncattrs()}); v[:] = T.astype(int)
for name, arr in (('u10', U), ('v10', V)):
    v = o.createVariable(name, 'f4', ('time', 'latitude', 'longitude'), zlib=True, complevel=4)
    v.units = 'm s**-1'; v.long_name = REF[name].long_name; v.standard_name = REF[name].standard_name; v[:] = arr
o.source = 'ERA5 hourly 10-m wind, ECMWF; retrieved from NCAR RDA ds633.0 (doi:10.5065/BH6N-5N20) via OPeNDAP'
o.history = f'{dt.datetime.utcnow():%Y-%m-%d} fetch_wind.py; same grid/variables as the paper WindData.nc'
o.close(); os.replace(fo + '.tmp', fo)
# check overlap with the paper file
Rt = REF['time'][:]; i0 = int(np.searchsorted(T, Rt[0])); n = len(Rt)
if i0 + n <= len(T):
    print('overlap max|du|', float(np.abs(U[i0:i0 + n] - REF['u10'][:]).max()), 'max|dv|', float(np.abs(V[i0:i0 + n] - REF['v10'][:]).max()))
print('WROTE', fo, U.shape)
