"""Effective exposure days weighted by the disruption fraction f(C) (linear, log-linear) vs days at the lower threshold."""
import glob, os, pickle, numpy as np, pandas as pd
B = '/lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11'; C = f'{B}/compare'; O = f'{C}/out/effdays'; os.makedirs(O, exist_ok=True)
assets = pickle.load(open(f'{C}/assets/assets.pkl', 'rb'))
MASS = {30000: 1, 3000: 10, 300: 100}
TH = {'Desalination Plants': (300, 500), 'Ports': (1000, 10000), 'Power Plants': (1000, 10000)}
def f(c, lo, hi, kind):
    x = (np.log10(np.maximum(c, 1e-9)) - np.log10(lo)) / (np.log10(hi) - np.log10(lo)) if kind == 'log' else (c - lo) / (hi - lo)
    return np.clip(x, 0, 1) * (c > lo)
rows = []
for fn in sorted(glob.glob(f'{C}/runs/*.npz')):
    site, oil, date, _, res = os.path.basename(fn)[:-4].split('_')
    hm0 = np.load(fn)['hourmax']
    for mt, fac in MASS.items():
        hm = hm0 / fac
        for k, a in enumerate(assets):
            t = a['type']
            if t not in TH: continue
            c = hm[k]; lo, hi = TH[t]
            rows.append(dict(res=res, mass=mt, site=site, oil=oil, date=date, type=t, asset=a['name'],
                             days_lower=(c > lo).sum() / 24, days_upper=(c > hi).sum() / 24,
                             eff_linear=f(c, lo, hi, 'lin').sum() / 24, eff_log=f(c, lo, hi, 'log').sum() / 24))
pd.DataFrame(rows).to_csv(f'{O}/effdays_all.csv', index=False)
