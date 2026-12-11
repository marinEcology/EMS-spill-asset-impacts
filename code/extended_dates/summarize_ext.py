"""Extended CMEMS scenario set: exposure, costs and site ranks for the original 12 dates vs all dates."""
import glob, os, pickle, numpy as np, pandas as pd
from scipy.stats import rankdata
B = '/lustre1/home/berenshtein/iberenshtein/oilspill_cmems_ext_2026-11'; N = '/lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11'
O = f'{B}/out'; os.makedirs(O, exist_ok=True)
assets = pickle.load(open(f'{N}/compare/assets/assets.pkl', 'rb'))
THR = {'MPAs': 66, 'Desalination Plants': 500, 'Ports': 1000, 'Power Plants': 1000}; MASS = {30000: 1, 3000: 10, 300: 100}
TYPES = list(THR); SITES = ['E65', 'E54', 'G', 'Tamar', 'H', 'I']
LOSS = {'Hadera': .2521, 'Sorek1': .2997, 'Palmahim': .1985, 'Ashdod': .2154, 'Ashkelon': .3942, 'Sorek2': .3503, 'Western Galilee': .1985, 'Maagan Michael': 0,
        'Ashdod Port': 7.357, 'Haifa Port': 8.47, 'Hadera Port': 0, 'Gatan Port': 0, 'Ashkelon Port': 0,
        'Hadera Power plant': 972.25, 'Tel Aviv Power plant': 107.52, 'Ashdod Power plant': 422.81, 'Ashkelon Power plant': 565.26, 'Haifa Power plant': 0}
D = pd.read_csv(f'{B}/dates_all.csv', dtype={'date': str}).set_index('date')
files = sorted(glob.glob(f'{B}/runs/*.npz')) + sorted(glob.glob(f'{N}/compare/runs/*_lowres.npz'))
rows, seen = [], set()
for f in files:
    site, oil, date = os.path.basename(f).split('_')[:3]
    if (site, oil, date) in seen or date not in D.index: continue
    seen.add((site, oil, date)); hm = np.load(f)['hourmax']
    for k, a in enumerate(assets):
        for mt, fac in MASS.items():
            rows.append(dict(site=site, oil=oil, date=date, mass=mt, type=a['type'], asset=a['name'], days=(hm[k] > THR[a['type']] * fac).sum() / 24))
E = pd.DataFrame(rows); E['cost'] = E.asset.map(LOSS).fillna(0) * E.days
E = E.join(D[['category', 'set']], on='date'); E.to_csv(f'{O}/exposure_per_asset_scenario.csv', index=False)
S = E.groupby(['mass', 'type', 'site', 'oil', 'date', 'category', 'set']).agg(days=('days', 'sum'), cost=('cost', 'sum')).reset_index()
S.to_csv(f'{O}/exposure_site_scenario.csv', index=False)
log = open(f'{O}/summary.txt', 'w')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); log.write(s + '\n')
P('scenarios loaded', len(seen), '| dates', E.date.nunique(), '| by set', E.drop_duplicates('date').set.value_counts().to_dict(),
  '| by category', E.drop_duplicates('date').category.value_counts().to_dict())
missing = [(s, o, d) for d in D.index for s in SITES for o in ('crude', 'condensate') if (s, o, d) not in seen]
P('missing runs', len(missing), missing[:10])
rng = np.random.default_rng(1)
def ranks(j, dates):
    M = j.groupby(['site', 'date']).days.mean().unstack().reindex(index=SITES, columns=dates).fillna(0).values
    mean = M.mean(1); rk = rankdata(mean)
    idx = rng.integers(0, len(dates), (5000, len(dates))); br = rankdata(M[:, idx].mean(2), axis=0)
    return mean, rk, np.percentile(br, 2.5, axis=1), np.percentile(br, 97.5, axis=1)
RK = []
for label, sel in [('original12', S.set == 'original'), ('all', S.set.isin(['original', 'new'])), ('ministry', S.set == 'ministry')] + \
                  [(f'cat_{c}', S.set.isin(['original', 'new']) & (S.category == c)) for c in ('summer', 'winter', 'storm')]:
    for (mt, t), j in S[sel].groupby(['mass', 'type']):
        dates = sorted(j.date.unique()); mean, rk, lo, hi = ranks(j, dates)
        for i, s in enumerate(SITES):
            RK.append(dict(set=label, mass=mt, type=t, site=s, n_dates=len(dates), mean_days=mean[i], rank=rk[i], rank_lo=lo[i], rank_hi=hi[i]))
R = pd.DataFrame(RK); R.to_csv(f'{O}/ranks_bootstrap.csv', index=False)
P('\n== Mean exposure (days, summed over assets of a type; mean over oils and dates) and rank (6 = highest), 30,000 t ==')
for t in TYPES:
    for label in ('original12', 'all', 'cat_summer', 'cat_winter', 'cat_storm', 'ministry'):
        j = R[(R.set == label) & (R.mass == 30000) & (R.type == t)].set_index('site').reindex(SITES)
        if j.n_dates.isna().all(): continue
        P(f'{t:20s} {label:11s} n={int(j.n_dates.iloc[0]):3d} ' + ' '.join(f'{s}={j.loc[s, "mean_days"]:6.2f}(r{j.loc[s, "rank"]:.1f} [{j.loc[s, "rank_lo"]:.1f}-{j.loc[s, "rank_hi"]:.1f}])' for s in SITES))
P('\n== Potential losses per scenario (US$ M, 30,000 t) ==')
C = S[S.mass == 30000].groupby(['site', 'oil', 'date', 'category', 'set']).cost.sum().reset_index()
for label, sel in [('original12', C.set == 'original'), ('all', C.set.isin(['original', 'new'])), ('ministry', C.set == 'ministry')]:
    c = C[sel]
    P(f'{label:11s} n={len(c):4d} mean={c.cost.mean():8.1f} median={c.cost.median():7.1f} p95={c.cost.quantile(.95):8.1f} max={c.cost.max():8.1f} '
      f'({c.loc[c.cost.idxmax(), ["site", "oil", "date"]].tolist() if len(c) else ""})')
P('\nTop 10 scenarios by loss (all sets):'); P(C.sort_values('cost', ascending=False).head(10).to_string(index=False))
P('\n== Mean exposure by category and asset type (30,000 t, all sites, original+new) ==')
P(S[(S.mass == 30000) & S.set.isin(['original', 'new'])].groupby(['category', 'type']).days.mean().unstack().round(2).to_string())
log.close()
