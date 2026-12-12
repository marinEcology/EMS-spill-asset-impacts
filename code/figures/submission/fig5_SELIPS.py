import sys; sys.path.insert(0, '/data/iberenshtein/oil_figs/fig1data'); sys.path.insert(0, '/data/iberenshtein/oil_figs/final1212')
"""Fig. 4: source–asset connectivity (30,000 t crude). Both columns ordered north -> south."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from figlib import *
import figlib; figlib.OUT = '/data/iberenshtein/oil_figs/final1212/out'
style()

d = pd.read_pickle('/data/iberenshtein/oil_figs/omri_1209/summary_selips_1209.pkl')
x = d[(d.mag == 30000) & (d.OilType == 'GENERIC MEDIUM CRUDE')]
SITES_NS = ['I', 'H', 'Tamar', 'G', 'E54', 'E65']
PANELS = [
 ('MPAs', 'MPAs', 'Marine protected areas', '>66 ppb',
  ['Yam Rosh Haniqra Akhziv', 'Iyye Hof Rosh Ha-Niqra', 'Akhziv', 'Yam Rosh Karmel', 'Shiqmona', 'Yam Dor Ha-Bonim',
   'Iyye Hof Dor U-Maagan Mikhael', 'Yam Gador', 'Holot Nizzanim (harhava)', 'Yamit Evtah Darom', 'Yam Shiqma'],
  {'Yam Rosh Haniqra Akhziv': 'YRHA', 'Iyye Hof Rosh Ha-Niqra': 'IHRN', 'Akhziv': 'AKH', 'Yam Rosh Karmel': 'YRK',
   'Shiqmona': 'SHQ', 'Yam Dor Ha-Bonim': 'YDHB', 'Iyye Hof Dor U-Maagan Mikhael': 'IHDM', 'Yam Gador': 'YGD',
   'Holot Nizzanim (harhava)': 'HNZ', 'Yamit Evtah Darom': 'YED', 'Yam Shiqma': 'YSH'}),
 ('Desalination Plants', 'Desalination plants', 'Desalination plants', '>300 ppb',
  ['Western Galilee', 'Maagan Michael', 'Hadera', 'Sorek1', 'Sorek2', 'Palmahim', 'Ashdod', 'Ashkelon'],
  {'Sorek1': 'Sorek 1', 'Sorek2': 'Sorek 2'}),
 ('Ports', 'Ports', 'Ports', '>1,000 ppb', ['Haifa Port', 'Hadera Port', 'HMB', 'Ashdod Port', 'Ashkelon Port'],
  {'Haifa Port': 'Haifa', 'Hadera Port': 'Hadera', 'Ashdod Port': 'Ashdod', 'Ashkelon Port': 'Ashkelon'}),
 ('Power Plants', 'Power plants', 'Power plants', '>1,000 ppb',
  ['Haifa Power plant', 'Hadera Power plant', 'Tel Aviv Power plant', 'Ashdod Power plant', 'Ashkelon Power plant'],
  {'Haifa Power plant': 'Haifa', 'Hadera Power plant': 'Hadera', 'Tel Aviv Power plant': 'Tel Aviv (Reading)',
   'Ashdod Power plant': 'Ashdod', 'Ashkelon Power plant': 'Ashkelon'})]
NODE_W, GAP = 0.035, 0.035

def ribbon(ax, x0, a0, b0, x1, a1, b1, c, alpha=0.5):
    t = np.linspace(0, 1, 60); s = 3*t**2 - 2*t**3; xs = x0 + (x1 - x0)*t
    ax.fill_between(xs, a0 + (a1 - a0)*s, b0 + (b1 - b0)*s, color=c, alpha=alpha, lw=0, zorder=1)

def spread(ys, gap):
    """Push label centres (top->bottom order) apart to at least `gap`, keeping them inside 0..1."""
    ys = list(ys)
    for i in range(1, len(ys)):
        ys[i] = min(ys[i], ys[i-1] - gap)
    if ys and ys[-1] < 0:
        ys[-1] = max(ys[-1], 0.0)
        for i in range(len(ys) - 2, -1, -1): ys[i] = max(ys[i], ys[i+1] + gap)
    return ys

def sankey(ax, g, assets, rename, ckey):
    F = g.groupby(['SpillSite', 'AssetName']).days.sum().unstack(fill_value=0).reindex(index=SITES_NS, columns=assets, fill_value=0)
    tot = F.values.sum()
    srcs = [s for s in SITES_NS if F.loc[s].sum() > 0]; zero = [s for s in SITES_NS if F.loc[s].sum() == 0]
    sc = (1 - GAP*(len(srcs) - 1))/tot; sc2 = (1 - GAP*(len(assets) - 1))/tot
    # node tops
    yl, y = {}, 1.0
    for s in srcs: yl[s] = y; y -= F.loc[s].sum()*sc + GAP
    yr, y = {}, 1.0
    for a in assets: yr[a] = y; y -= max(F[a].sum()*sc2, 0.004) + GAP
    curL = dict(yl); curR = dict(yr)
    for s in srcs:                                         # flows: iterate assets in order so ribbons stack N->S
        for a in assets:
            v = F.loc[s, a]
            if v <= 0: continue
            hl, hr = v*sc, v*sc2
            ribbon(ax, NODE_W, curL[s], curL[s] - hl, 1 - NODE_W, curR[a], curR[a] - hr, SITE_C[s])
            curL[s] -= hl; curR[a] -= hr
    for s in srcs:
        h = F.loc[s].sum()*sc
        ax.add_patch(plt.Rectangle((0, yl[s] - h), NODE_W, h, fc=SITE_C[s], ec='none', zorder=3))
    labL = spread([yl[s] - F.loc[s].sum()*sc/2 for s in srcs], 0.06)
    for s, yc in zip(srcs, labL):
        ax.text(-0.30, yc, s, ha='right', va='center', fontsize=6, fontweight='bold')
        ax.text(-0.02, yc, f'{100*F.loc[s].sum()/tot:.0f}%', ha='right', va='center', fontsize=5, color=MUTED)
    for a in assets:
        h = max(F[a].sum()*sc2, 0.004)
        ax.add_patch(plt.Rectangle((1 - NODE_W, yr[a] - h), NODE_W, h, fc='#4D4D4D', ec='none', zorder=3))
    DX = 0.16 + max(len(n)*(0.066 if n.isupper() else 0.043) for n in (rename.get(a, a) for a in assets))   # days column just right of the longest name
    labR = spread([yr[a] - max(F[a].sum()*sc2, 0.004)/2 for a in assets], 0.055)
    for a, yc in zip(assets, labR):
        ax.text(1.02, yc, f'{rename.get(a, a)}', ha='left', va='center', fontsize=5.5)
        ax.text(1.02 + DX, yc, f'{F[a].sum():.0f}', ha='right', va='center', fontsize=5.5, color=MUTED)
    if zero:
        ax.text(0.0, -0.02, 'No exposure: ' + ', '.join(zero), fontsize=5, color=MUTED, va='top')
    ax.text(1.02 + DX, 1.04, 'days', ha='right', va='bottom', fontsize=5, color=MUTED)
    ax.set_xlim(-0.33, 1.95); ax.set_ylim(-0.08, 1.06); ax.axis('off')

W, H = 180, 120
fig = plt.figure(figsize=(W*MM, H*MM))
pos = [(0.03, 0.54), (0.43, 0.54), (0.03, 0.05), (0.43, 0.05)]
for (key, ckey, title, thr, assets, ren), (x0, y0), lab in zip(PANELS, pos, 'abcd'):
    ax = fig.add_axes([x0 + 0.04, y0, 0.40, 0.37])
    sankey(ax, x[x['Asset type'] == key], assets, ren, ckey)
    add_icon(fig, x0 + 0.045, y0 + 0.41, ckey, d_mm=4.2, fig_w_mm=W, fig_h_mm=H)
    fig.text(x0 + 0.065, y0 + 0.41, f'{title}', fontsize=6.5, fontweight='bold', va='center')
    fig.text(x0 + 0.065 + 0.0098*len(title) + 0.03, y0 + 0.41, thr, fontsize=5.5, color=MUTED, va='center')
    fig.text(x0, y0 + 0.41, lab, fontsize=8, fontweight='bold', va='center')
fig.text(0.07, 0.505, '', fontsize=5)
save(fig, 'SuppFig8_connectivity_SELIPS')
