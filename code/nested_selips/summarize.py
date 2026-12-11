"""Nested (SELIPS) vs low-res (CMEMS) comparison: validation, footprints, exposure, ranks, bootstrap, costs, figures."""
import glob, os, re, pickle, numpy as np, pandas as pd, xarray as xr
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from pyproj import Geod
B = '/lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11'; C = f'{B}/compare'; O = f'{C}/out'; os.makedirs(O, exist_ok=True)
assets = pickle.load(open(f'{C}/assets/assets.pkl', 'rb'))
TYPES = ['MPAs', 'Desalination Plants', 'Ports', 'Power Plants']; THR = {'MPAs': 66, 'Desalination Plants': 500, 'Ports': 1000, 'Power Plants': 1000}
OFILE = {'MPAs': 'mpa', 'Desalination Plants': 'Dess', 'Ports': 'Ports', 'Power Plants': 'PowerPlant'}
SITES = ['E65', 'E54', 'G', 'Tamar', 'H', 'I']; MASS = {30000: 1, 3000: 10, 300: 100}
OILN = {'GENERIC MEDIUM CRUDE': 'crude', 'SABLE ISLAND CONDENSATE': 'condensate'}
# daily loss US$M/day (from Omri Fig5 source data; WG and Haifa port scaled; Haifa PP unknown -> 0, flagged)
LOSS = {'Hadera': .2521, 'Sorek1': .2997, 'Palmahim': .1985, 'Ashdod': .2154, 'Ashkelon': .3942, 'Sorek2': .3503, 'Western Galilee': .1985, 'Maagan Michael': 0,
        'Ashdod Port': 7.357, 'Haifa Port': 8.47, 'Hadera Port': 0, 'Gatan Port': 0, 'Ashkelon Port': 0,
        'Hadera Power plant': 972.25, 'Tel Aviv Power plant': 107.52, 'Ashdod Power plant': 422.81, 'Ashkelon Power plant': 565.26, 'Haifa Power plant': 0}
g = np.round(np.arange(31.0, 36.0001, 0.01), 2); geod = Geod(ellps='WGS84')
area_km2 = np.array([abs(geod.polygon_area_perimeter([31, 31.01, 31.01, 31], [la, la, la+.01, la+.01])[0]) for la in g])/1e6
rows, cm = [], {}
for f in sorted(glob.glob(f'{C}/runs/*.npz')):
    b = os.path.basename(f)[:-4]; site, oil, date, _, res = b.split('_')
    d = np.load(f); cm[(site, oil, date, res)] = d['cmax']; hm = d['hourmax']
    for k, a in enumerate(assets):
        for mt, fac in MASS.items():
            rows.append(dict(site=site, oil=oil, date=date, res=res, mass=mt, type=a['type'], asset=a['name'], k=k,
                             days=(hm[k] > THR[a['type']]*fac).sum()/24, maxc=hm[k].max()/fac))
E = pd.DataFrame(rows); E['cost'] = E.asset.map(LOSS).fillna(0)*E.days
E.to_csv(f'{O}/exposure_per_asset_scenario.csv', index=False)
log = open(f'{O}/summary.txt', 'w')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); log.write(s+'\n')
P('runs loaded', len(cm), 'nested', sum(1 for k in cm if k[3] == 'nested'), 'lowres', sum(1 for k in cm if k[3] == 'lowres'))
# ---------- 1. validation vs Omri ----------
val = []
for t in TYPES:
    for mt in MASS:
        o = pd.read_csv(f'{C}/assets/omri_summary/{OFILE[t]}_summary_days_above_trsh_{mt}ton.csv', header=None, names=['site', 'oil', 'date', 'asset', 'hours', 'maxc'])
        o['oil'] = o.oil.map(OILN); o['date'] = o.date.astype(str); o['k'] = o.groupby(['site', 'oil', 'date']).cumcount()
        o['omri_days'] = o.hours/24
        m = E[(E.res == 'lowres') & (E.type == t) & (E.mass == mt)].copy(); m['k'] = m.groupby(['site', 'oil', 'date']).cumcount()
        j = m.merge(o[['site', 'oil', 'date', 'k', 'omri_days', 'maxc']].rename(columns={'maxc': 'omri_maxc'}), on=['site', 'oil', 'date', 'k'])
        j['type'] = t; j['mass'] = mt; val.append(j)
V = pd.concat(val); V.to_csv(f'{O}/validation_lowres_vs_omri.csv', index=False)
P('\n== VALIDATION (low-res Python vs Omri MATLAB), per asset x scenario ==')
for (t, mt), j in V.groupby(['type', 'mass']):
    ex = np.mean(np.isclose(j.days, j.omri_days, atol=1/24+1e-9)); r = np.corrcoef(j.days, j.omri_days)[0, 1] if j.omri_days.std() > 0 else np.nan
    P(f'{t:20s} {mt:6d}t n={len(j):5d} within1h={ex:.3f} r={r:.3f} sumdays py={j.days.sum():8.1f} omri={j.omri_days.sum():8.1f} maxc_r={np.corrcoef(np.log1p(j.maxc), np.log1p(j.omri_maxc))[0,1]:.3f}')
# site mean days (sum over assets of a type, mean over 24 oil x date scenarios)
S = E.groupby(['res', 'mass', 'type', 'site', 'oil', 'date']).agg(days=('days', 'sum'), cost=('cost', 'sum')).reset_index()
ci = pd.read_csv(f'{C}/assets/FigS_rank_stability_CI_v3.csv')
P('\nCI-file check (30000t lowres, mean of per-scenario summed days):')
TN = {'Marine protected areas': 'MPAs', 'Desalination plants': 'Desalination Plants', 'Ports': 'Ports', 'Power plants': 'Power Plants'}
for _, r in ci.iterrows():
    t = TN.get(r.asset, r.asset); x = S[(S.res == 'lowres') & (S.mass == 30000) & (S.type == t) & (S.site == r.site)].days.mean()
    P(f'  {t:20s} {r.site:6s} omri={r.mean_days:7.2f} py={x:7.2f}')
# ---------- 2. footprints ----------
P('\n== FOOTPRINTS (cmax above thr, nested vs lowres) ==')
fp = []
for (site, oil, date, res), c in cm.items():
    if res != 'nested' or (site, oil, date, 'lowres') not in cm: continue
    cl = cm[(site, oil, date, 'lowres')]
    for mt, fac in MASS.items():
        for thr in (66, 500, 1000):
            a, b_ = c > thr*fac, cl > thr*fac; A = area_km2[:, None]
            inter, uni = (A*(a & b_)).sum(), (A*(a | b_)).sum()
            fp.append(dict(site=site, oil=oil, date=date, mass=mt, thr=thr, area_nested=(A*a).sum(), area_lowres=(A*b_).sum(), jaccard=inter/uni if uni > 0 else np.nan))
F = pd.DataFrame(fp); F.to_csv(f'{O}/footprints.csv', index=False)
for (mt, thr), j in F.groupby(['mass', 'thr']):
    P(f'{mt:6d}t {thr:5d}ppb  Jaccard median={j.jaccard.median():.2f} IQR=({j.jaccard.quantile(.25):.2f}-{j.jaccard.quantile(.75):.2f})  area ratio nested/lowres median={np.nanmedian(j.area_nested/j.area_lowres.replace(0,np.nan)):.2f}  median area N={j.area_nested.median():.0f} L={j.area_lowres.median():.0f} km2')
# ---------- 3. exposure & costs ----------
P('\n== EXPOSURE (mean over 144 scenarios of per-scenario summed days) & COST ==')
X = S.pivot_table(index=['mass', 'type', 'site', 'oil', 'date'], columns='res', values=['days', 'cost']).reset_index()
X.columns = ['_'.join([c for c in col if c]) for col in X.columns]; X.to_csv(f'{O}/exposure_site_scenario.csv', index=False)
for (mt, t), j in X.groupby(['mass', 'type']):
    P(f'{mt:6d}t {t:20s} days N={j.days_nested.mean():6.2f} L={j.days_lowres.mean():6.2f} ratio={j.days_nested.mean()/max(j.days_lowres.mean(),1e-9):5.2f}  cost N={j.cost_nested.mean():8.1f} L={j.cost_lowres.mean():8.1f} US$M')
for mt in MASS:
    j = X[X.mass == mt].groupby(['site', 'oil', 'date'])[['cost_nested', 'cost_lowres']].sum()
    P(f'{mt:6d}t total cost per scenario mean N={j.cost_nested.mean():.0f} L={j.cost_lowres.mean():.0f} US$M; max N={j.cost_nested.max():.0f} ({j.cost_nested.idxmax()}) L={j.cost_lowres.max():.0f} ({j.cost_lowres.idxmax()})')
wc = X[(X.mass == 30000) & (X.site == 'E65') & (X.oil == 'crude') & (X.date == '20180615')]
P('worst-case E65 crude 20180615 cost N=%.0f L=%.0f US$M' % (wc.cost_nested.sum(), wc.cost_lowres.sum()))
# ---------- 4. ranks + bootstrap ----------
P('\n== RANKS (1 lowest .. 6 highest; mean days per site) + bootstrap over dates ==')
rng = np.random.default_rng(1); dates = sorted(S.date.unique()); NB = 10000
idx = rng.integers(0, len(dates), (NB, len(dates)))
RK = []
for (res, mt, t), j in S.groupby(['res', 'mass', 'type']):
    M = j.groupby(['site', 'date']).days.mean().unstack().reindex(index=SITES, columns=dates).values  # mean over oils
    mean = M.mean(1); rank = pd.Series(mean).rank(method='average').values
    bm = M[:, idx].mean(2)  # site x NB
    from scipy.stats import rankdata; br = rankdata(bm, axis=0)
    for i, s in enumerate(SITES):
        RK.append(dict(res=res, mass=mt, type=t, site=s, mean_days=mean[i], rank=rank[i], rank_lo=np.percentile(br[i], 2.5), rank_hi=np.percentile(br[i], 97.5),
                       p_top=np.mean(br[i] >= 6), p_top2=np.mean(br[i] >= 5)))
R = pd.DataFrame(RK); R.to_csv(f'{O}/ranks_bootstrap.csv', index=False)
for (mt, t), j in R.groupby(['mass', 'type']):
    a = j[j.res == 'nested'].set_index('site').reindex(SITES); b = j[j.res == 'lowres'].set_index('site').reindex(SITES)
    P(f'{mt:6d}t {t:20s} N:' + ' '.join(f'{s}={a.loc[s,"rank"]:.1f}' for s in SITES) + ' | L:' + ' '.join(f'{s}={b.loc[s,"rank"]:.1f}' for s in SITES)
      + f' | top2 N={",".join(a["rank"].nlargest(2).index)} L={",".join(b["rank"].nlargest(2).index)} P(E65,E54 top2 N)={a.loc["E65","p_top2"]:.2f},{a.loc["E54","p_top2"]:.2f}')
pickle.dump(dict(cm_keys=list(cm)), open(f'{O}/keys.pkl', 'wb'))
np.savez_compressed(f'{O}/cmax_maps_subset.npz', **{'_'.join(k): v for k, v in cm.items() if k[2] == '20180615'})
log.close()
