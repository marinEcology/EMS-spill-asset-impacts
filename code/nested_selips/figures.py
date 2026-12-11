import numpy as np, pandas as pd, xarray as xr, shapefile, os
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.patches import Polygon as MP
B = '/lustre1/home/berenshtein/iberenshtein/oilspill_nested_2026-11'; C = f'{B}/compare'; O = f'{C}/out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7, 'axes.linewidth': .5, 'xtick.major.width': .5, 'ytick.major.width': .5, 'axes.titlesize': 7, 'savefig.dpi': 300})
MM = 1/25.4; SITES = ['E65', 'E54', 'G', 'Tamar', 'H', 'I']; TYPES = ['MPAs', 'Desalination Plants', 'Ports', 'Power Plants']
SC = dict(zip(SITES, plt.cm.magma_r(np.linspace(.25, .95, 6))))
def save(fig, n):
    for e in ('png', 'pdf'): fig.savefig(f'{O}/{n}.{e}', bbox_inches='tight')
land = shapefile.Reader(f'{C}/assets/ne_10m_land')
def coast(ax):
    for s in land.shapes():
        bb = s.bbox
        if bb[2] < 33 or bb[0] > 37 or bb[3] < 30 or bb[1] > 35: continue
        pts = np.array(s.points); parts = list(s.parts)+[len(pts)]
        for a, b in zip(parts[:-1], parts[1:]): ax.add_patch(MP(pts[a:b], fc='0.85', ec='0.4', lw=.3, zorder=3))
M = np.load(f'{O}/cmax_maps_subset.npz'); g = np.round(np.arange(31.0, 36.0001, 0.01), 2)
# ---- Fig 1: map pairs ----
SCN = [('E65', 'crude', '20180615'), ('E54', 'crude', '20180615'), ('Tamar', 'condensate', '20180615')]
fig, axs = plt.subplots(3, 2, figsize=(180*MM, 200*MM), constrained_layout=True)
for i, (s, o, d) in enumerate(SCN):
    for j, res in enumerate(['lowres', 'nested']):
        ax = axs[i, j]; c = M[f'{s}_{o}_{d}_{res}'].astype(float); c[c <= 0] = np.nan
        pc = ax.pcolormesh(g, g, c, cmap='magma_r', norm=LogNorm(1, 1e5), shading='nearest', rasterized=True)
        ax.contour(g, g, np.nan_to_num(c), levels=[66], colors='k', linewidths=.4)
        oth = M[f'{s}_{o}_{d}_{"nested" if res=="lowres" else "lowres"}']
        ax.contour(g, g, oth, levels=[66], colors='c', linewidths=.4, linestyles='--')
        coast(ax); ax.set_xlim(32.8, 35.4); ax.set_ylim(31.0, 34.0); ax.set_aspect(1/np.cos(np.deg2rad(32.5)))
        ax.set_title(f'{"abcdef"[2*i+j]}  {s} {o} {d[:4]}-{d[4:6]}-{d[6:]} — {"CMEMS low-res" if res=="lowres" else "SELIPS nested"}', loc='left')
fig.colorbar(pc, ax=axs, shrink=.5, label='Max concentration over depth & time (ppb)\nblack: 66 ppb this run; cyan dashed: 66 ppb other run')
save(fig, 'Fig_nested_vs_lowres_maps'); plt.close(fig)
# ---- Fig 2: exposure scatter ----
X = pd.read_csv(f'{O}/exposure_site_scenario.csv', dtype={'date': str}); X = X[X.mass == 30000]
fig, axs = plt.subplots(1, 4, figsize=(180*MM, 50*MM), constrained_layout=True)
for ax, t, l in zip(axs, TYPES, 'abcd'):
    j = X[X.type == t]
    for s in SITES:
        k = j[j.site == s]; ax.scatter(k.days_lowres, k.days_nested, s=7, color=SC[s], ec='k', lw=.15, label=s, marker='o' if True else 's')
    m = max(j.days_lowres.max(), j.days_nested.max(), .1)*1.05; ax.plot([0, m], [0, m], 'k-', lw=.4); ax.set_xlim(0, m); ax.set_ylim(0, m)
    ax.set_title(l, loc='left', fontweight='bold'); ax.set_xlabel('Low-res exposure (days)')
axs[0].set_ylabel('Nested exposure (days)'); axs[0].legend(frameon=False, fontsize=6, handletextpad=.1)
save(fig, 'Fig_nested_vs_lowres_exposure_scatter'); plt.close(fig)
# ---- Fig 3: rank matrices ----
R = pd.read_csv(f'{O}/ranks_bootstrap.csv')
fig, axs = plt.subplots(1, 2, figsize=(180*MM, 70*MM), constrained_layout=True)
lab = [f'{t} {m//1000 if m>=1000 else m}{"k" if m>=1000 else ""}t' for m in (30000, 3000) for t in TYPES]
for ax, res, l in zip(axs, ['lowres', 'nested'], 'ab'):
    A = np.array([[R[(R.res == res) & (R.mass == m) & (R.type == t) & (R.site == s)]['rank'].item() for s in SITES] for m in (30000, 3000) for t in TYPES])
    LO = np.array([[R[(R.res == res) & (R.mass == m) & (R.type == t) & (R.site == s)][['rank_lo', 'rank_hi']].values[0] for s in SITES] for m in (30000, 3000) for t in TYPES])
    im = ax.imshow(A, cmap='magma_r', vmin=1, vmax=6, aspect='auto')
    for r in range(A.shape[0]):
        for c in range(6): ax.text(c, r, f'{A[r,c]:g}\n[{LO[r,c,0]:g}–{LO[r,c,1]:g}]', ha='center', va='center', fontsize=5, color='w' if A[r, c] > 4 else 'k')
    ax.set_xticks(range(6), SITES); ax.set_yticks(range(len(lab)), lab if l == 'a' else []); ax.axhline(3.5, color='w', lw=1)
    ax.set_title(f'{l}  {"CMEMS low-res" if res=="lowres" else "SELIPS nested"} — rank (1 lowest, 6 highest) [95% bootstrap]', loc='left')
fig.colorbar(im, ax=axs, shrink=.6, label='Rank')
save(fig, 'Fig_nested_vs_lowres_rank_matrices'); plt.close(fig)
# ---- Fig 4: particle separation ----
fig, ax = plt.subplots(figsize=(88*MM, 60*MM), constrained_layout=True); sep = []
for (s, o, d), col in zip(SCN + [('G', 'crude', '20180615'), ('E65', 'crude', '20170106'), ('E54', 'condensate', '20190701')], plt.cm.magma_r(np.linspace(.3, .95, 6))):
    a = xr.open_dataset(f'{B}/drift_nc/nested/{s}_{o}_{d}_r100_nested_drift.nc'); b = xr.open_dataset(f'{B}/drift_nc/lowres/{s}_{o}_{d}_r100_lowres_drift.nc')
    n = min(a.sizes['trajectory'], b.sizes['trajectory']); nt = min(a.sizes['time'], b.sizes['time'])
    la1, lo1 = a.lat.values[:n, :nt], a.lon.values[:n, :nt]; la2, lo2 = b.lat.values[:n, :nt], b.lon.values[:n, :nt]
    dy = (la1-la2)*111.2; dx = (lo1-lo2)*111.2*np.cos(np.deg2rad((la1+la2)/2)); D = np.hypot(dx, dy)
    med = np.nanmedian(D, 0); q1, q3 = np.nanpercentile(D, [25, 75], 0); h = np.arange(nt)/24
    ax.plot(h, med, color=col, lw=.8, label=f'{s} {o} {d}'); ax.fill_between(h, q1, q3, color=col, alpha=.15, lw=0)
    for day in (1, 3, 7, 14, 30):
        i = min(day*24, nt-1); sep.append(dict(site=s, oil=o, date=d, day=day, median_km=med[i], q25=q1[i], q75=q3[i]))
ax.set_xlabel('Days since release start'); ax.set_ylabel('Nested–low-res particle separation (km)'); ax.legend(frameon=False, fontsize=5)
save(fig, 'Fig_nested_vs_lowres_separation'); plt.close(fig)
pd.DataFrame(sep).to_csv(f'{O}/separation.csv', index=False); print(pd.DataFrame(sep).pivot_table(index=['site', 'oil', 'date'], columns='day', values='median_km').round(1))
# ---- summary CSV ----
F = pd.read_csv(f'{O}/footprints.csv')
fs = F.groupby(['mass', 'thr']).agg(jaccard_median=('jaccard', 'median'), jaccard_q25=('jaccard', lambda v: v.quantile(.25)), jaccard_q75=('jaccard', lambda v: v.quantile(.75)),
                                     area_nested_km2_median=('area_nested', 'median'), area_lowres_km2_median=('area_lowres', 'median')).reset_index()
fs.insert(0, 'metric', 'footprint')
X = pd.read_csv(f'{O}/exposure_site_scenario.csv')
es = X.groupby(['mass', 'type']).agg(days_nested_mean=('days_nested', 'mean'), days_lowres_mean=('days_lowres', 'mean'), cost_nested_musd_mean=('cost_nested', 'mean'), cost_lowres_musd_mean=('cost_lowres', 'mean')).reset_index()
es.insert(0, 'metric', 'exposure_by_type'); pd.concat([fs, es]).to_csv(f'{O}/nested_vs_lowres_summary.csv', index=False)
# CI-file aggregation probe (Omri's ports 30000t)
o = pd.read_csv(f'{C}/assets/omri_summary/Ports_summary_days_above_trsh_30000ton.csv', header=None, names=['site', 'oil', 'date', 'asset', 'hours', 'maxc'])
t = o.groupby(['site', 'oil', 'date']).hours.sum()/24; print('Omri ports E65 mean all', t['E65'].mean(), 'crude only', t['E65'].xs('GENERIC MEDIUM CRUDE').mean(), 'nonzero', t['E65'][t['E65'] > 0].mean())
print(os.listdir(O))
