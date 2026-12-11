import numpy as np, netCDF4, os
ds = netCDF4.Dataset(os.path.expanduser('~/oil_figs/data/repro/Large_spillE65_GENERIC MEDIUM CRUDE_20180615_42_days_drift.nc'))
st = ds['status'][:].filled(-1); lon = ds['lon'][:].filled(np.nan); z = ds['z'][:].filled(np.nan); m = ds['mass_oil'][:].filled(np.nan)
str_ = np.array([(r == 1).any() for r in st])
t_str = np.array([np.argmax(r == 1) if (r == 1).any() else -1 for r in st])
after = [np.isfinite(lon[i, t_str[i]+1:]).sum() for i in np.where(str_)[0]]
print('stranded elements:', str_.sum(), '; finite positions recorded AFTER stranding step (sum):', int(np.sum(after)))
zs = np.array([z[i, t_str[i]] for i in np.where(str_)[0]]); ms = np.array([m[i, t_str[i]] for i in np.where(str_)[0]])
print('depth at stranding (m): min/median/max', np.nanmin(zs), np.nanmedian(zs), np.nanmax(zs))
print('share stranded below 30 m depth:', np.mean(zs < -30), '; stranded mass (t):', np.nansum(ms)/1000)
print('stranding time (days): median', np.median(t_str[str_])/24, 'min', t_str[str_].min()/24)
surf = (z > -1) & np.isfinite(z); print('element-steps in 0-1 m layer:', int(surf.sum()), 'of', int(np.isfinite(z).sum()))
