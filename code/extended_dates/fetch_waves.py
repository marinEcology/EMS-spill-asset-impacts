"""Download CMEMS global wave reanalysis (MFWAM, cmems_mod_glo_wav_my_0.2deg_PT3H-i) for the same box and
variables as the paper's wave file, for a longer period, and check it equals the paper file where they overlap.
Usage: python fetch_waves.py START END OUTFILE   (dates YYYY-MM-DD)"""
import sys, numpy as np, netCDF4 as nc, copernicusmarine as cm
s, e, out = sys.argv[1:4]
REF = '/data/iberenshtein/oil_figs/forcing/cmems_mod_glo_wav_my_0.2deg_PT3H-i_1772748068516.nc'
r = nc.Dataset(REF)
cm.subset(dataset_id='cmems_mod_glo_wav_my_0.2deg_PT3H-i', variables=['VSDX', 'VSDY', 'VHM0', 'VTPK', 'VTM02'],
          minimum_longitude=float(r['longitude'][0]) - 0.01, maximum_longitude=float(r['longitude'][-1]) + 0.01,
          minimum_latitude=float(r['latitude'][0]) - 0.01, maximum_latitude=float(r['latitude'][-1]) + 0.01,
          start_datetime=s + 'T00:00:00', end_datetime=e + 'T21:00:00', output_filename=out, overwrite=True)
n = nc.Dataset(out)
print('new', n['time'].units, n.dimensions['time'].size, n['longitude'][[0, -1]], n['latitude'][[0, -1]])
tn = nc.num2date(n['time'][:], n['time'].units, only_use_cftime_datetimes=False)
tr = nc.num2date(r['time'][:], r['time'].units, only_use_cftime_datetimes=False)
i0 = list(tn).index(tr[0])
for v in ('VSDX', 'VHM0'):
    x = n[v][i0:i0 + len(tr)]; y = r[v][:]
    print(v, 'max abs diff over paper period', float(np.nanmax(np.abs(np.ma.filled(x, np.nan) - np.ma.filled(y, np.nan)))))
