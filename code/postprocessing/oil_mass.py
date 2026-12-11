import numpy as np, netCDF4, os
D = os.path.expanduser('~/oil_figs/data/repro')
ds = netCDF4.Dataset(f'{D}/Large_spillE65_GENERIC MEDIUM CRUDE_20180615_42_days_drift.nc')
print([v for v in ds.variables])
m = ds['mass_oil'][:].filled(np.nan)              # (trajectory, time)
first = np.array([r[np.isfinite(r)][0] if np.isfinite(r).any() else np.nan for r in m])
print('initial mass per element (kg): min/median/max', np.nanmin(first), np.nanmedian(first), np.nanmax(first))
print('total initial mass (t):', np.nansum(first)/1000, ' elements seeded:', np.isfinite(first).sum())
for k in ['mass_evaporated', 'mass_dispersed', 'mass_biodegraded', 'mass_dissolved']:
    if k in ds.variables:
        v = ds[k][:].filled(np.nan); last = np.array([r[np.isfinite(r)][-1] if np.isfinite(r).any() else 0 for r in v])
        print(k, 'final total (t):', np.nansum(last)/1000)
st = ds['status'][:].filled(-1)
fin = np.array([r[r >= 0][-1] if (r >= 0).any() else -1 for r in st])
print('status meanings:', getattr(ds['status'], 'flag_meanings', ''), '\nfinal status counts:', dict(zip(*np.unique(fin, return_counts=True))))
print('global attrs:', {k: getattr(ds, k) for k in ds.ncattrs() if any(s in k for s in ['seed', 'm3', 'oil', 'time_step', 'opendrift_version', 'config_seed'])})
