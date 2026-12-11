"""Mean surface current over a scenario's 42-day CMEMS window (same as si_season/cur/mean_*.npz)."""
import sys, numpy as np, netCDF4 as nc
date, out = sys.argv[1:3]
d = nc.Dataset(f'/data/iberenshtein/oil_figs/ext/currents/currents{date}_42_days.nc')
u = np.nanmean(np.ma.filled(d['u'][:, 0].astype(float), np.nan), 0); v = np.nanmean(np.ma.filled(d['v'][:, 0].astype(float), np.nan), 0)
np.savez(out, lon=d['lon'][:], lat=d['lat'][:], u=u, v=v); print('mean current', date, np.nanmax(np.hypot(u, v)))
