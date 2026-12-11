import numpy as np, netCDF4, os
ds = netCDF4.Dataset(os.path.expanduser('~/oil_figs/data/repro/Large_spillE65_GENERIC MEDIUM CRUDE_20180615_42_days_drift.nc'))
h = ds['sea_floor_depth_below_sea_level'][:].filled(np.nan); st = ds['status'][:].filled(-1)
first = np.array([r[np.isfinite(r)][0] for r in h]); print('seafloor depth at seeding (m): median', np.nanmedian(first), 'range', np.nanmin(first), np.nanmax(first))
d = ds['diameter'][:].filled(np.nan); d0 = np.array([r[np.isfinite(r)][0] for r in d]); print('droplet diameter at seed (m): min/median/max', d0.min(), np.median(d0), d0.max())
print('time span:', ds['time'].units, float(ds['time'][0]), float(ds['time'][-1]), '-> days', (float(ds['time'][-1]) - float(ds['time'][0]))/86400)
