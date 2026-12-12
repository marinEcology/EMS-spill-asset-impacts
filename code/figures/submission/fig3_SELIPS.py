import sys; sys.path.insert(0, '/data/iberenshtein/oil_figs/fig1data'); sys.path.insert(0, '/data/iberenshtein/oil_figs/final1212')
"""Fig. 6: impact-ranking matrices (30,000 t crude, 72 scenarios): colour = rank, text = aggregated value."""
import numpy as np, pandas as pd, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from figlib import *
import figlib; figlib.OUT = '/data/iberenshtein/oil_figs/final1212/out'
style()

d = pd.read_pickle('/data/iberenshtein/oil_figs/omri_1209/summary_selips_1209.pkl')
x = d[(d.mag == 30000) & (d.OilType == 'GENERIC MEDIUM CRUDE')].copy()
x['cost'] = x.cost_musd
COLS = [('MPAs', 'MPAs'), ('Desalination Plants', 'Desalination plants'), ('Ports', 'Ports'), ('Power Plants', 'Power plants')]
E = x.groupby(['SpillSite', 'Asset type']).days.sum().unstack()
Cst = x.groupby(['SpillSite', 'Asset type']).cost.sum().unstack().drop(columns='MPAs')
cmap = ListedColormap(mpl.colormaps['magma_r'](np.linspace(0.03, 0.42, 6)))
norm = BoundaryNorm(np.arange(0.5, 7.5, 1), 6)

def matrix(ax, V, cols, fmt, unit):
    R = V.rank(method='min')
    R['Mean rank'] = R.mean(axis=1)
    order = R['Mean rank'].sort_values(ascending=False).index
    R, V = R.loc[order], V.loc[order]
    nC = len(cols)
    for i, s in enumerate(order):
        for j, (key, _) in enumerate(cols):
            r = R.loc[s, key]; v = V.loc[s, key]
            ax.add_patch(plt.Rectangle((j, i), 0.96, 0.92, fc=cmap(norm(r)), ec='none'))
            ax.text(j + 0.48, i + 0.30, f'{int(r)}', ha='center', va='center', fontsize=7, fontweight='bold', color=INK)
            ax.text(j + 0.48, i + 0.74, fmt(v), ha='center', va='center', fontsize=5, color='#333333')
        m = R.loc[s, 'Mean rank']
        ax.add_patch(plt.Rectangle((nC + 0.25, i), 0.96, 0.92, fc=cmap(norm(m)), ec='none'))
        ax.text(nC + 0.73, i + 0.46, f'{m:.1f}', ha='center', va='center', fontsize=7, fontweight='bold', color=INK)
        ax.text(-0.12, i + 0.46, s, ha='right', va='center', fontsize=6.5, fontweight='bold')
    ax.set_xlim(-0.6, nC + 1.3); ax.set_ylim(len(order) + 0.05, -1.25); ax.axis('off')
    for j, (key, ck) in enumerate(cols):
        ax.text(j + 0.48, -0.08, ck.replace('Desalination plants', 'Desalination\nplants').replace('Marine', 'Marine'),
                ha='center', va='bottom', fontsize=5.5, linespacing=1.1)
    ax.text(nC + 0.73, -0.08, 'Mean\nrank', ha='center', va='bottom', fontsize=5.5, linespacing=1.1)
    ax.text(nC + 1.3, len(order) + 0.05, unit, ha='right', va='top', fontsize=5, color=MUTED)
    return order

W, H = 180, 72
fig = plt.figure(figsize=(W*MM, H*MM))
axA = fig.add_axes([0.05, 0.08, 0.44, 0.74]); axB = fig.add_axes([0.53, 0.08, 0.36, 0.74])
matrix(axA, E[[c for c, _ in COLS]], COLS, lambda v: f'{v:,.1f} d' if v > 0 else '0', '')
matrix(axB, Cst[[c for c, _ in COLS[1:]]], COLS[1:], lambda v: f'${v:,.0f} M' if v >= 1 else (f'${v:.2f} M' if v > 0 else '0'),
       '')
fig.text(0.05, 0.97, 'a', fontsize=8, fontweight='bold', va='top'); fig.text(0.075, 0.965, 'Exposure duration', fontsize=6.5, fontweight='bold', va='top')
fig.text(0.53, 0.97, 'b', fontsize=8, fontweight='bold', va='top'); fig.text(0.555, 0.965, 'Potential economic cost', fontsize=6.5, fontweight='bold', va='top')
# icons over the columns
for ax, cols in [(axA, COLS), (axB, COLS[1:])]:
    for j, (_, ck) in enumerate(cols):
        fx, fy = fig.transFigure.inverted().transform(ax.transData.transform((j + 0.48, -0.95)))
        add_icon(fig, fx, fy + 0.035, ck, d_mm=3.8, fig_w_mm=W, fig_h_mm=H)
cax = fig.add_axes([0.925, 0.2, 0.013, 0.5])
cb = mpl.colorbar.ColorbarBase(cax, cmap=cmap, norm=norm, ticks=range(1, 7)); cb.outline.set_linewidth(0.4)
cb.ax.tick_params(width=0.4, length=2); cb.set_label('Impact rank (1 = lowest, 6 = highest)')
save(fig, 'SuppFig7_rank_matrices_SELIPS')
