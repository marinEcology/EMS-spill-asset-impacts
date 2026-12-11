"""Compare a rebuilt CMEMS current file with Omri's original (same date)."""
import sys, numpy as np, netCDF4 as nc
a = nc.Dataset(sys.argv[1]); b = nc.Dataset(sys.argv[2])
print('time new', nc.num2date(a['time'][[0, -1]], a['time'].units), 'old', nc.num2date(b['time'][[0, -1]], b['time'].units))
for v in ('u', 'v', 'temperature'):
    for k in (0, 40, 80, 100):
        x = np.ma.filled(a[v][:, k].astype(float), np.nan); y = np.ma.filled(b[v][:, k].astype(float), np.nan)
        ok = np.isfinite(x) & np.isfinite(y) & (np.abs(y) < 1e3)
        print(v, 'depth %.0f' % a['depth'][k], 'valid new/old %.3f/%.3f' % (np.isfinite(x).mean(), (np.isfinite(y) & (np.abs(y) < 1e3)).mean()),
              'r %.4f' % np.corrcoef(x[ok], y[ok])[0, 1], 'rmse %.4f' % np.sqrt(np.mean((x[ok] - y[ok]) ** 2)), 'mean new/old %.4f/%.4f' % (x[ok].mean(), y[ok].mean()))
y = b['u'][0, 0]; print('old land value example', y.ravel()[:3], type(y), getattr(b['u'], '_FillValue', None))
