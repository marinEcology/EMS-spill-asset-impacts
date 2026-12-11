"""Per-run post-processing (Python port of Omri's Oil_Conc_map.m + Days_above_threshold_*.m).
Saves cmax (501x501, max over depth & time, ppb) and hourly max conc per asset (n_assets x ntime)."""
import sys, os, glob, pickle, numpy as np, xarray as xr
from pyproj import Geod
B = '/lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11'
files = sorted(glob.glob(f'{B}/drift_nc/nested/*_drift.nc')) + sorted(glob.glob(f'{B}/drift_nc/lowres/*_drift.nc'))
f = files[int(sys.argv[1])]
out = f'{B}/compare/runs/' + os.path.basename(f).replace('_drift.nc', '.npz')
if os.path.exists(out): sys.exit(0)
assets = pickle.load(open(f'{B}/compare/assets/assets.pkl', 'rb'))
edges = np.array([0, 1, 5, 30, 50, 100, 300, 500, 700, 1000, 1300, 1600, 2000, 2500, 3000.]); dz = np.diff(edges)
g = np.round(np.arange(31.0, 36.0001, 0.01), 2)
geod = Geod(ellps='WGS84')
area_row = np.array([abs(geod.polygon_area_perimeter([31, 31.01, 31.01, 31], [la, la, la+0.01, la+0.01])[0]) for la in g])  # areaquad(lat,lon,lat+.01,lon+.01)
ds = xr.open_dataset(f)
lon = ds['lon'].values; lat = ds['lat'].values; z = ds['z'].values; m = ds['mass_oil'].values   # (traj, time)
nt = lon.shape[1]
cmax = np.zeros((501, 501), np.float32)
hm = np.zeros((len(assets), nt), np.float32)
acell = [(a['cells'][:, 0], a['cells'][:, 1]) for a in assets]
for t in range(nt):
    lo, la, zz, mm = lon[:, t], lat[:, t], z[:, t], m[:, t]
    ok = np.isfinite(lo) & np.isfinite(la) & np.isfinite(zz) & np.isfinite(mm) & (mm != 0)
    if not ok.any(): continue
    ci = np.floor(lo[ok]*100+0.5).astype(int)-3100; ri = np.floor(la[ok]*100+0.5).astype(int)-3100
    d = -zz[ok]; li = np.searchsorted(edges, d, side='left')-1   # layer j: z<=-edges[j] & z>-edges[j+1]  -> edges[j]<=d<edges[j+1]
    li = np.where((d >= edges[0]) & (d < edges[-1]), np.searchsorted(edges, d, side='right')-1, -1)
    sel = (ci >= 0) & (ci <= 500) & (ri >= 0) & (ri <= 500) & (li >= 0)
    if not sel.any(): continue
    ci, ri, li, w = ci[sel], ri[sel], li[sel], mm[ok][sel]
    key = (li*501 + ri)*501 + ci
    u, inv = np.unique(key, return_inverse=True); s = np.bincount(inv, weights=w)
    lu = u // (501*501); rc = u % (501*501); ru = rc // 501; cu = rc % 501
    conc = 1e6*s/(area_row[ru]*dz[lu])
    grid = np.zeros((501, 501), np.float32)
    np.maximum.at(grid, (ru, cu), conc.astype(np.float32))
    np.maximum(cmax, grid, out=cmax)
    for k, (r, c) in enumerate(acell):
        if len(r): hm[k, t] = grid[r, c].max()
np.savez_compressed(out, cmax=cmax, hourmax=hm, nt=nt)
print(os.path.basename(out), nt, float(cmax.max()))
