"""Reduce 30,000-t all-depth concentration cubes (501x501x985) to per-scenario max maps."""
import glob, os, re, numpy as np, scipy.io as sio
from multiprocessing import Pool
D = os.path.expanduser('~/oil_figs/data/max30000')
OUT = os.path.expanduser('~/oil_figs/data/cmax30000.npz')
files = sorted(glob.glob(f'{D}/Alldepth*.mat'))

def one(f):
    m = sio.loadmat(f, variable_names=['Alldepth_conc_grided'])
    c = m['Alldepth_conc_grided']
    cmax = np.nanmax(c, axis=2).astype(np.float32)
    # hours above 500 ppb anywhere in the column (desalination threshold) and above 66 ppb (MPA) per cell
    h500 = (c > 500).sum(axis=2).astype(np.int16)
    name = os.path.basename(f)
    mm = re.search(r'spill_?(E54|E65|G|H|I|Tamar)_(.+?)_(\d{8})_42', name)
    return name, mm.groups() if mm else (None, None, None), cmax, h500

if __name__ == '__main__':
    n = int(os.environ.get('SLURM_CPUS_PER_TASK', 4))
    with Pool(n) as p:
        res = p.map(one, files, chunksize=1)
    g = sio.loadmat(files[0], variable_names=['Lon_q', 'Lat_q'])
    np.savez_compressed(OUT,
        names=np.array([r[0] for r in res]),
        site=np.array([r[1][0] for r in res]), oil=np.array([r[1][1] for r in res]),
        date=np.array([r[1][2] for r in res]),
        cmax=np.stack([r[2] for r in res]), h500=np.stack([r[3] for r in res]),
        lon=g['Lon_q'].ravel(), lat=g['Lat_q'].ravel())
    print('saved', OUT, len(res), 'scenarios')
