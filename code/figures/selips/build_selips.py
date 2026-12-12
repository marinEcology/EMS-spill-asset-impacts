import numpy as np, pandas as pd
W = '/data/iberenshtein/oil_figs/figs_selips'; D = f'{W}/data'
ref = pd.read_pickle('/data/iberenshtein/oil_figs/figs_ext/data/summary_all_ext.pkl')
L = pd.read_csv(f'{D}/days_selips_30000t.csv')
TYP = {'MPAs': 'MPAs', 'Desalination': 'Desalination Plants', 'Ports': 'Ports', 'Power plants': 'Power Plants'}
L['Asset type'] = L['Asset type'].map(TYP)
L['asset'] = [a.replace("'s Power plant", ' Power plant') if t == 'Power Plants' else (a + ' Port' if t == 'Ports' else a)
              for t, a in zip(L['Asset type'], L.asset)]
amap = ref.drop_duplicates(['Asset type', 'asset']).set_index(['Asset type', 'asset']).AssetName
r = ref[ref.days > 0]; daily = (r.cost_musd / r.days).groupby([r['Asset type'], r.AssetName]).median()
L['AssetName'] = [amap.get((t, a), None) for t, a in zip(L['Asset type'], L.asset)]
print('unmapped:', L[L.AssetName.isna()][['Asset type', 'asset']].drop_duplicates().values.tolist())
L['cost_musd'] = [d * daily.get((t, a), 0.0) for d, t, a in zip(L.days, L['Asset type'], L.AssetName)]
L['mag'] = 30000; L['set'] = 'selips'; L['date'] = L.date.astype(str)
L['oil'] = L.OilType.map({'GENERIC MEDIUM CRUDE': 'crude', 'SABLE ISLAND CONDENSATE': 'condensate'})
L.to_pickle(f'{D}/summary_selips.pkl'); L.to_csv(f'{D}/summary_selips_long.csv', index=False)

z = np.load(f'{D}/maps_selips_30000t_raw.npz')
np.savez_compressed(f'{D}/maps_selips_30000t.npz', **{k: z[k] for k in z.files})   # orientation verified (r=0.90 vs CMEMS as-is)

S = L.groupby(['SpillSite', 'OilType', 'date']).agg(cost_musd=('cost_musd', 'sum'), days=('days', 'sum')).reset_index()
S.sort_values('cost_musd').to_csv(f'{D}/selips_scenario_costs.csv', index=False)
print('SELIPS 30,000 t: n', len(S), 'mean US$M %.1f median %.1f zero-cost n %d' % (S.cost_musd.mean(), S.cost_musd.median(), (S.cost_musd == 0).sum()))
print('TOP 5\n', S.nlargest(5, 'cost_musd').round(1).to_string(index=False))
print('LOWEST NON-ZERO 5\n', S[S.cost_musd > 0].nsmallest(5, 'cost_musd').round(2).to_string(index=False))
print('zero-cost by site:', S[S.cost_musd == 0].groupby('SpillSite').size().to_dict())
print('by site mean/max US$M:', S.groupby('SpillSite').cost_musd.agg(['mean', 'max']).round(1).to_dict('index'))
print('by oil mean US$M:', S.groupby('OilType').cost_musd.mean().round(1).to_dict())
k = S.loc[S.cost_musd.idxmax()]
mx = L[(L.SpillSite == k.SpillSite) & (L.OilType == k.OilType) & (L.date == k.date) & (L.cost_musd > 0)]
print('max breakdown\n', mx[['Asset type', 'AssetName', 'days', 'cost_musd']].round(2).to_string(index=False))
o = ref[(ref.set == 'original') & (ref.mag == 30000)].groupby(['SpillSite', 'OilType', 'date']).cost_musd.sum()
print('CMEMS same 144: mean %.1f max %.1f %s zero n %d' % (o.mean(), o.max(), o.idxmax(), (o == 0).sum()))
E = L.groupby('Asset type').days.sum() / 144; Eo = ref[(ref.set == 'original') & (ref.mag == 30000)].groupby('Asset type').days.sum() / 144
print('mean exposure days per scenario SELIPS vs CMEMS:\n', pd.concat([E, Eo], axis=1, keys=['selips', 'cmems']).round(2).to_string())
