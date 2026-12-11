"""Merge the contiguous run of completed monthly ERA5 files (from 2007-01) into WindData_partial.nc."""
import os, numpy as np, netCDF4 as nc, datetime as dt
OUT = '/data/iberenshtein/oil_figs/ext/wind'
REF = nc.Dataset('/data/iberenshtein/oil_figs/forcing/WindData.nc')
U, V, T = [], [], []; y, m = 2007, 1
while os.path.exists(f'{OUT}/months/u10_{y}{m:02d}.npz') and os.path.exists(f'{OUT}/months/v10_{y}{m:02d}.npz'):
    du = np.load(f'{OUT}/months/u10_{y}{m:02d}.npz'); dv = np.load(f'{OUT}/months/v10_{y}{m:02d}.npz')
    U.append(du['a']); V.append(dv['a']); T.append(du['t']); y, m = (y + 1, 1) if m == 12 else (y, m + 1)
U = np.concatenate(U); V = np.concatenate(V); T = np.concatenate(T); assert np.all(np.diff(T) == 1)
o = nc.Dataset(f'{OUT}/WindData_partial.nc', 'w')
o.createDimension('longitude', 21); o.createDimension('latitude', 21); o.createDimension('time', None)
for name in ('longitude', 'latitude'):
    v = o.createVariable(name, 'f4', (name,)); v.setncatts({k: REF[name].getncattr(k) for k in REF[name].ncattrs()}); v[:] = REF[name][:]
v = o.createVariable('time', 'i4', ('time',)); v.setncatts({k: REF['time'].getncattr(k) for k in REF['time'].ncattrs()}); v[:] = T.astype(int)
for name, arr in (('u10', U), ('v10', V)):
    v = o.createVariable(name, 'f4', ('time', 'latitude', 'longitude'), zlib=True); v.units = 'm s**-1'
    v.long_name = REF[name].long_name; v.standard_name = REF[name].standard_name; v[:] = arr
o.close()
end = dt.datetime(1900, 1, 1) + dt.timedelta(hours=float(T[-1]))
print('partial wind to', end)
