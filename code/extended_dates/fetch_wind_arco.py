"""Fill missing monthly ERA5 10-m wind files (wind/months/*.npz) from the Google ARCO ERA5 store
(gs://gcp-public-data-arco-era5, same ERA5 data; verified = WindData.nc to <7e-4 m/s, Jan 2018).
Same box/grid/format as fetch_wind.py. Usage: python fetch_wind_arco.py 2007-01 2026-03 OUTDIR"""
import sys, os, calendar, numpy as np, pandas as pd, xarray as xr, dask
from concurrent.futures import ThreadPoolExecutor
a, b, OUT = sys.argv[1:4]
ds = xr.open_zarr('gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3', chunks={'time': 1},
                  storage_options=dict(token='anon'), consolidated=True)
V = {'u10': '10m_u_component_of_wind', 'v10': '10m_v_component_of_wind'}
box = dict(latitude=slice(36, 31), longitude=slice(31, 36))
months = [(p.year, p.month) for p in pd.period_range(a, b, freq='M')]
todo = [(y, m, v) for (y, m) in months for v in V if not os.path.exists(f'{OUT}/months/{v}_{y}{m:02d}.npz')]
print('months to fill', len(todo), flush=True)
def one(job):
    y, m, v = job
    nd = calendar.monthrange(y, m)[1]
    x = ds[V[v]].sel(time=slice(f'{y}-{m:02d}-01T00', f'{y}-{m:02d}-{nd}T23'), **box)
    with dask.config.set(scheduler='threads', num_workers=24):
        arr = x.values.astype(np.float32)
    assert arr.shape == (nd * 24, 21, 21) and np.isfinite(arr).all(), (v, y, m, arr.shape)
    hrs = ((x.time.values - np.datetime64('1900-01-01T00')) / np.timedelta64(1, 'h')).astype(float)
    f = f'{OUT}/months/{v}_{y}{m:02d}.npz'; np.savez(f + '.tmp.npz', a=arr, t=hrs); os.replace(f + '.tmp.npz', f)
    print('ok', v, y, m, flush=True)
with ThreadPoolExecutor(12) as ex: list(ex.map(one, todo))
print('ARCO DONE')
