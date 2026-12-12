"""Fig. 2: maximum exposure duration by asset type, release volume and site (extended CMEMS set, 57 release dates).
Point = for one release site, the longest exposure of any single asset of that type in any scenario (both oils);
box = spread of these maxima across the six sites. Rebuild of the authors' version in matplotlib."""
import sys; sys.path.insert(0, '/data/iberenshtein/oil_figs/fig1data'); sys.path.insert(0, '/data/iberenshtein/oil_figs/final1212')
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from figlib import *
import figlib; figlib.OUT = '/data/iberenshtein/oil_figs/final1212/out'
style()
import matplotlib as mpl
mpl.rcParams.update({'font.size':7,'axes.labelsize':7,'xtick.labelsize':7,'ytick.labelsize':7,'legend.fontsize':7})
d = pd.read_pickle('/data/iberenshtein/oil_figs/omri_1209/summary_fig2_1209.pkl')
PAN = [('MPAs', 'MPAs', 'Marine protected areas'), ('Desalination Plants', 'Desalination plants', 'Desalination plants'),
       ('Ports', 'Ports', 'Ports'), ('Power Plants', 'Power plants', 'Power plants')]
MAGS = [300, 3000, 30000]; SITES = ['E54', 'E65', 'G', 'H', 'I', 'Tamar']
def maxima(sub):
    return sub.groupby(['Asset type', 'mag', 'SpillSite']).days.max().unstack().reindex(columns=SITES).fillna(0)
M = maxima(d); M0 = M
print('check vs original figure (12 dates):'); print(M0.xs(30000, level='mag').round(2).to_string())
print('extended (57 dates):'); print(M.round(2).to_string())
M.to_csv('/data/iberenshtein/oil_figs/final1212/out/Fig2_source_data.csv')
W, H = 130, 112
fig = plt.figure(figsize=(W*MM, H*MM)); rng = np.random.default_rng(3)
pos = [(0.11, 0.56), (0.53, 0.56), (0.11, 0.08), (0.53, 0.08)]
for (key, ck, title), (x0, y0), lab in zip(PAN, pos, 'abcd'):
    ax = fig.add_axes([x0, y0, 0.33, 0.345])
    for i, m in enumerate(MAGS):
        v = M.loc[(key, m)].values
        q1, med, q3 = np.percentile(v, [25, 50, 75]); lo, hi = v.min(), v.max()
        ax.add_patch(plt.Rectangle((i - 0.2, q1), 0.4, max(q3 - q1, 1e-9), fc='#F2F2F2', ec='#333333', lw=0.6, zorder=1))
        ax.plot([i - 0.2, i + 0.2], [med, med], color='#333333', lw=0.8, zorder=2)
        ax.plot([i, i], [hi, q3], color='#333333', lw=0.6, zorder=1); ax.plot([i, i], [lo, q1], color='#333333', lw=0.6, zorder=1)
        jit = np.linspace(-0.13, 0.13, len(SITES))
        for j, s in enumerate(SITES):
            ax.plot(i + jit[j], M.loc[(key, m), s], 'o', ms=4.6, mfc=SITE_C[s], mec='k', mew=0.4, zorder=3)
    ax.set_xticks(range(3)); ax.set_xticklabels(['300 t', '3,000 t', '30,000 t']); ax.set_xlim(-0.5, 2.5); ax.set_ylim(bottom=-0.02 * ax.get_ylim()[1])
    if x0 < 0.3: ax.set_ylabel('Maximum exposure (days)')
    fig.text(x0 - 0.075, y0 + 0.385, lab, fontsize=8, fontweight='bold', va='center')
    add_icon(fig, x0 + 0.005, y0 + 0.385, ck, d_mm=4.6, fig_w_mm=W, fig_h_mm=H)
    fig.text(x0 + 0.03, y0 + 0.385, title, fontsize=8, fontweight='bold', va='center')
from matplotlib.lines import Line2D
fig.legend(handles=[Line2D([], [], ls='none', marker='o', ms=4.2, mfc=SITE_C[s], mec='k', mew=0.4, label=s) for s in SITES],
           title='Release site', loc='center left', bbox_to_anchor=(0.87, 0.5), fontsize=7, title_fontsize=7)
save(fig, 'Fig2_exposure_duration')
