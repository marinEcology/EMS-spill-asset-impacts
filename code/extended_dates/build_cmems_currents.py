"""Build a 42-day CMEMS Mediterranean reanalysis current file in the layout of Omri's
currentsYYYYMMDD_42_days.nc (made with MATLAB ConvertLowRes): daily means stamped 12:00,
lon 32-36E, lat 30.98-35.02N, all 141 depth levels, variables u, v, temperature, salinity.
Source: MEDSEA_MULTIYEAR_PHY_006_004 (cmems_mod_med_phy-{cur,temp,sal}_my_4.2km_P1D-m).
Usage: python build_cmems_currents.py YYYYMMDD OUTDIR
"""
import sys, os, datetime as dt
import numpy as np, netCDF4 as nc, copernicusmarine as cm

date, OUT = sys.argv[1:3]
REF = nc.Dataset('/data/iberenshtein/oil_figs/forcing/LowRes/currents20180615_42_days.nc')
d0 = dt.datetime.strptime(date, '%Y%m%d'); d1 = d0 + dt.timedelta(days=41)
box = dict(minimum_longitude=31.99, maximum_longitude=36.01, minimum_latitude=30.97, maximum_latitude=35.03,
           start_datetime=d0.strftime('%Y-%m-%dT00:00:00'), end_datetime=d1.strftime('%Y-%m-%dT00:00:00'))
src = {'cur': ('cmems_mod_med_phy-cur_my_4.2km_P1D-m', ['uo', 'vo']),
       'temp': ('cmems_mod_med_phy-temp_my_4.2km_P1D-m', ['thetao']),
       'sal': ('cmems_mod_med_phy-sal_my_4.2km_P1D-m', ['so'])}
data = {}
for key, (dsid, vars_) in src.items():
    ds = cm.open_dataset(dataset_id=dsid, variables=vars_, **box)
    for v in vars_:
        data[v] = ds[v].transpose('time', 'depth', 'latitude', 'longitude').values.astype(np.float32)
    lon, lat, dep, tim = ds.longitude.values, ds.latitude.values, ds.depth.values, ds.time.values
assert len(tim) == 42, len(tim)
rlon, rlat = REF['lon'][:], REF['lat'][:]
assert len(lon) == len(rlon) and np.allclose(lon, rlon, atol=1e-3) and np.allclose(lat, rlat, atol=1e-3), 'grid differs from reference'
assert len(dep) == len(REF['depth']) and np.allclose(dep, REF['depth'][:], rtol=1e-4), 'depths differ'
os.makedirs(OUT, exist_ok=True)
fo = f'{OUT}/currents{date}_42_days.nc'
o = nc.Dataset(fo + '.tmp', 'w', format='NETCDF4')
o.createDimension('X', len(lon)); o.createDimension('Y', len(lat)); o.createDimension('depth', len(dep)); o.createDimension('time', 42)
def cp(name, dims, arr, dtype='f4', z=False):
    v = o.createVariable(name, dtype, dims, zlib=z, complevel=3)
    v.setncatts({k: REF[name].getncattr(k) for k in REF[name].ncattrs() if k != '_FillValue'}); v[:] = arr
cp('lon', ('X',), rlon, 'f8'); cp('lat', ('Y',), rlat, 'f8'); cp('depth', ('depth',), REF['depth'][:], 'f8')
mins = np.array([((d0 + dt.timedelta(days=k, hours=12)) - dt.datetime(1900, 1, 1)).total_seconds() / 60 for k in range(42)])
cp('time', ('time',), mins, 'f8')
for name, v in (('salinity', 'so'), ('temperature', 'thetao'), ('u', 'uo'), ('v', 'vo')):
    cp(name, ('time', 'depth', 'Y', 'X'), data[v], z=True)
o.source = 'CMEMS MEDSEA_MULTIYEAR_PHY_006_004 daily means (cmems_mod_med_phy-*_my_4.2km_P1D-m), stamped 12:00'
o.history = f'{dt.datetime.utcnow():%Y-%m-%d} build_cmems_currents.py (Python rebuild of ConvertLowRes layout)'
o.close(); os.replace(fo + '.tmp', fo)
print('WROTE', fo, {k: float(np.nanmax(np.abs(a))) for k, a in data.items()}, 'NaN frac u', float(np.isnan(data['uo']).mean()))
