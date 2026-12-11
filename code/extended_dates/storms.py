"""Storm selection following the 2024 report: multi-day events with ERA5 10-m winds > 30 kn
in the Israeli EEZ, ranked by duration; spill starts 3 days before the storm.
Mode 'tune': find the event definition that reproduces the report's four storms from 2017-2020.
Mode 'select WINDFILE Y0 Y1 N GAP RANK MINDUR': list the top-N events.
"""
import sys, datetime as dt, numpy as np, pandas as pd, netCDF4 as nc
from matplotlib.path import Path
import os
AREA = os.environ.get('AREA', 'eez'); KT30 = float(os.environ.get('THR_KT', 30)) * 0.514444
eez = pd.read_csv('/data/iberenshtein/oil_figs/fig1data/shapesAteret/il_eez_wgz.csv')[['POINT_X', 'POINT_Y']].values

def series(f):
    d = nc.Dataset(f); lon = d['longitude'][:]; lat = d['latitude'][:]
    LO, LA = np.meshgrid(lon, lat); m = Path(eez).contains_points(np.c_[LO.ravel(), LA.ravel()]).reshape(LO.shape)
    if AREA == 'domain': m[:] = True
    t = nc.num2date(d['time'][:], d['time'].units, only_use_cftime_datetimes=False)
    sp = np.hypot(d['u10'][:][:, m], d['v10'][:][:, m]).max(1)
    return pd.Series(np.asarray(sp), index=pd.DatetimeIndex(t)), int(m.sum())

def events(s, gap_h, rank, mindur_h):
    ex = s.index[s.values > KT30]
    if len(ex) == 0: return pd.DataFrame()
    ev = []; st = ex[0]; last = ex[0]; n = 1
    for t in ex[1:]:
        if (t - last) <= pd.Timedelta(hours=gap_h + 1): last = t; n += 1
        else: ev.append((st, last, n)); st = last = t; n = 1
    ev.append((st, last, n))
    df = pd.DataFrame(ev, columns=['start', 'end', 'hours_above'])
    df['span_h'] = (df.end - df.start).dt.total_seconds() / 3600 + 1
    df['days'] = (df.end.dt.normalize() - df.start.dt.normalize()).dt.days + 1
    df['max_ms'] = [s[a:b].max() for a, b in zip(df.start, df.end)]
    df = df[(df.span_h >= mindur_h) & (df.days >= 2)]
    key = {'span': 'span_h', 'hours': 'hours_above', 'days': 'days'}[rank]
    df = df.sort_values([key, 'max_ms'], ascending=False)
    df['release'] = (df.start.dt.normalize() - pd.Timedelta(days=3)).dt.strftime('%Y%m%d')
    return df

if sys.argv[1] == 'tune':
    s, npts = series('/data/iberenshtein/oil_figs/forcing/WindData.nc')
    target = {'20170124', '20190202', '20190111', '20200314'}
    print('EEZ grid points', npts)
    for gap in (0, 3, 6, 12, 24, 36, 48):
        for rank in ('span', 'hours', 'days'):
            for mind in (1, 12, 24):
                df = events(s, gap, rank, mind)
                top = list(df.release[:4])
                hit = len(target & set(top))
                if hit >= 3: print(gap, rank, mind, hit, top)
else:
    f, y0, y1, N, gap, rank, mind = sys.argv[2:9]
    s, npts = series(f); s = s[f'{y0}-01-01':f'{y1}-12-31']
    df = events(s, int(gap), rank, int(mind))
    pd.set_option('display.width', 200)
    print('EEZ points', npts, 'events', len(df)); print(df.head(int(N) + 10).to_string())
    df.head(int(N)).to_csv(f'storms_{y0}_{y1}_top{N}.csv', index=False)
