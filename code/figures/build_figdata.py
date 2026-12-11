"""Inputs for the revised main figures from the extended CMEMS set (57 dates: 12 original + 45 new; Ministry dates flagged).
Losses: Supplementary Table 2 (NIS converted at 3.67 NIS/US$); assets without a value = 0."""
import glob, os, numpy as np, pandas as pd
B = '/lustre1/home/berenshtein/iberenshtein/oilspill_cmems_ext_2026-11'; N = '/lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11'
O = f'{B}/out/figdata'; os.makedirs(O, exist_ok=True)
NIS = {'Ashdod Port': 27, 'Haifa Port': 31.11, 'Sorek1': 1.1, 'Sorek2': 1.28, 'Palmahim': 0.72, 'Ashdod': 0.79, 'Ashkelon': 1.44,
       'Western Galilee': 0.79, 'Hadera': 0.925, 'Haifa Power plant': 763.416, 'Hadera Power plant': 3568.14,
       'Tel Aviv Power plant': 394.616, 'Ashdod Power plant': 1551.726, 'Ashkelon Power plant': 2074.5}
LOSS = {k: v / 3.67 for k, v in NIS.items()}
REN = {"Iyye Hof Dor U-Ma'agan Mikha'el": 'Iyye Hof Dor U-Maagan Mikhael', 'Yam Rosh Haniqra – Akhziv': 'Yam Rosh Haniqra Akhziv', 'Gatan Port': 'HMB'}
OIL = {'crude': 'GENERIC MEDIUM CRUDE', 'condensate': 'SABLE ISLAND CONDENSATE'}
E = pd.read_csv(f'{B}/out/exposure_per_asset_scenario.csv', dtype={'date': str})
E['cost_musd'] = E.asset.map(LOSS).fillna(0) * E.days
E['AssetName'] = E.asset.replace(REN)
S = E.rename(columns={'site': 'SpillSite', 'type': 'Asset type', 'mass': 'mag'}).assign(OilType=E.oil.map(OIL))
S.to_pickle(f'{O}/summary_all_ext.pkl'); S.to_csv(f'{O}/summary_all_ext.csv', index=False)
main = S[S.set.isin(['original', 'new'])]
# worst case (30,000 t), by total cost
tot = main[main.mag == 30000].groupby(['SpillSite', 'OilType', 'date']).cost_musd.sum().sort_values(ascending=False)
print('top 5 scenarios by cost (US$ M):'); print(tot.head(5).round(0).to_string())
(ws, wo, wd) = tot.index[0]
W = main[(main.mag == 30000) & (main.SpillSite == ws) & (main.OilType == wo) & (main.date == wd) & (main.days > 0)]
TYP = {'Power Plants': 'Power plants', 'Ports': 'Ports', 'Desalination Plants': 'Desalination plants', 'MPAs': 'MPAs'}
THR = {'MPAs': 66, 'Desalination Plants': 500, 'Ports': 1000, 'Power Plants': 1000}
NM = {'Sorek1': 'Sorek 1', 'Sorek2': 'Sorek 2', 'Haifa Port': 'Haifa', 'Hadera Port': 'Hadera', 'Ashdod Port': 'Ashdod', 'Ashkelon Port': 'Ashkelon',
      'Haifa Power plant': 'Haifa', 'Hadera Power plant': 'Hadera', 'Tel Aviv Power plant': 'Tel Aviv (Reading)', 'Ashdod Power plant': 'Ashdod',
      'Ashkelon Power plant': 'Ashkelon', 'Maagan Michael': 'Maagan Michael'}
w = pd.DataFrame({'site': W.SpillSite, 'asset_type': W['Asset type'].map(TYP), 'asset': W.AssetName.replace(NM), 'threshold_ppb': W['Asset type'].map(THR),
                  'exposure_days': W.days.round(2), 'cost_musd': np.where(W.asset.isin(LOSS), W.cost_musd.round(3), np.nan)})
w = w[w.asset_type != 'MPAs']
w.to_csv(f'{O}/worst_case_source_data.csv', index=False)
open(f'{O}/worst_case.txt', 'w').write(f'{ws},{wo},{wd},{tot.iloc[0]:.1f}\n')
print('worst case', ws, wo, wd, round(tot.iloc[0]), 'by type', W.groupby('Asset type').cost_musd.sum().round(1).to_dict())
# concentration maps (30,000 t, main set, both oils)
dates = set(main.date)
Lall = None; per = {}; worst = None; n = 0
for f in sorted(glob.glob(f'{B}/runs/*.npz')) + sorted(glob.glob(f'{N}/compare/runs/*_lowres.npz')):
    site, oil, date = os.path.basename(f).split('_')[:3]
    if date not in dates or (site, oil, date) in per.get('_seen', set()): continue
    per.setdefault('_seen', set()).add((site, oil, date)); n += 1
    c = np.load(f)['cmax'].astype(np.float32)
    Lall = c if Lall is None else np.maximum(Lall, c)
    per[site] = c if site not in per else np.maximum(per[site], c)
    if (site, OIL[oil], date) == (ws, wo, wd): worst = c
g = np.round(np.arange(31.0, 36.0001, 0.01), 2)
np.savez_compressed(f'{O}/maps_30000t.npz', lon=g, lat=g, cmax_all=Lall, worst=worst, n=n,
                    **{f'site_{k}': v for k, v in per.items() if k != '_seen'})
print('maps from', n, 'scenarios; peak ppb', float(Lall.max()))
