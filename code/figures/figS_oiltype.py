import os
"""Supplementary figure: crude vs condensate (30,000 t), max concentration maps for 4 paired scenarios + 500 ppb footprint overlap."""
import sys, numpy as np, pandas as pd, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.colors import ListedColormap
from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import *
style()
OUT = os.environ.get('OUT_DIR', 'figures_out')
z = np.load(os.environ.get('CMAX_NPZ', 'cmax30000.npz'))  # gridded max concentrations (see README)
lon = np.round(np.unique(z['lon']), 2); lat = np.round(np.unique(z['lat']), 2)
SEAS = {'20170701':'summer','20180615':'summer','20190701':'summer','20200625':'summer',
        '20170106':'winter','20171201':'winter','20190106':'winter','20200106':'winter',
        '20170124':'storm','20190111':'storm','20190202':'storm','20200314':'storm'}
CR, CO = 'GENERIC MEDIUM CRUDE', 'SABLE ISLAND CONDENSATE'
cellA = (0.01*111.32)**2*np.cos(np.deg2rad(lat))[:, None]*np.ones((1, len(lon)))
def idx(s, o, d): return np.where((z['site'] == s) & (z['oil'] == o) & (z['date'] == d))[0][0]
rows = []
for s in np.unique(z['site']):
    for d in np.unique(z['date']):
        a, b = z['cmax'][idx(s, CR, d)], z['cmax'][idx(s, CO, d)]
        r = dict(site=s, date=d, season=SEAS[d])
        for t in (66, 500, 1000):
            A, B = a > t, b > t
            r[f'area{t}_crude_km2'] = (cellA*A).sum(); r[f'area{t}_cond_km2'] = (cellA*B).sum()
            u = (cellA*(A | B)).sum(); r[f'jaccard{t}'] = (cellA*(A & B)).sum()/u if u else np.nan
        pos = (a > 1) & (b > 1)
        r['spearman_logC'] = pd.Series(np.log10(a[pos]+1)).corr(pd.Series(np.log10(b[pos]+1)), method='spearman') if pos.sum() > 10 else np.nan
        rows.append(r)
S = pd.DataFrame(rows); S.to_csv(f'{OUT}/SI_crude_vs_condensate_by_scenario.csv', index=False)
print(S[['jaccard66','jaccard500','jaccard1000','spearman_logC']].describe().round(2))
print((S.area500_cond_km2/S.area500_crude_km2).describe().round(2))

PICK = [('E65', '20180615'), ('E54', '20190106'), ('H', '20200314'), ('Tamar', '20190701')]
cmap = ListedColormap(mpl.colormaps['magma_r'](np.linspace(0.0, 0.95, 256)))
land = land_polys()
fig = plt.figure(figsize=(180*MM, 112*MM))
L, B0, W, Hh, gx, gy = 0.07, 0.13, 0.215, 0.37, 0.012, 0.03
ext = (32.3, 35.9, 31.0, 34.6)
for j, (s, d) in enumerate(PICK):
    for i, o in enumerate([CR, CO]):
        ax = fig.add_axes([L + j*(W+gx), B0 + (1-i)*(Hh+gy), W, Hh])
        F = np.log10(z['cmax'][idx(s, o, d)] + 1)
        for p in land: ax.add_patch(Polygon(p, fc=LAND, ec=LANDEDGE, lw=0.3, zorder=3))
        im = ax.pcolormesh(lon, lat, np.ma.masked_less_equal(F, 0), cmap=cmap, vmin=0, vmax=5, shading='nearest', rasterized=True)
        ax.contour(lon, lat, gaussian_filter(F, 1.5), [np.log10(501)], colors='#1F6FA8', linewidths=0.6, zorder=2)
        x0, y0 = {'E54': (33.8529, 32.2637), 'E65': (34.063029, 31.923470), 'H': (33.419625, 33.066910),
                  'Tamar': (34.010577, 33.000471)}[s]
        ax.plot(x0, y0, 'P', ms=4, mfc='w', mec='k', mew=0.5, zorder=6)
        ax.set_xlim(ext[:2]); ax.set_ylim(ext[2:]); ax.set_aspect(1/np.cos(np.deg2rad(32.8)))
        ax.set_xticks([33, 34, 35]); ax.set_yticks([31.5, 32.5, 33.5, 34.5])
        ax.set_xticklabels(['33°E', '34°E', '35°E'] if i == 1 else [])
        ax.set_yticklabels(['31.5°N', '32.5°N', '33.5°N', '34.5°N'] if j == 0 else [])
        for sp in ax.spines.values(): sp.set_visible(True); sp.set_linewidth(0.5)
        panel_label(ax, 'abcdefgh'[i*4 + j], x=0.0, ha='left', y=1.01) if False else ax.text(0.03, 0.97, 'abcdefgh'[i*4+j], transform=ax.transAxes, fontsize=8, fontweight='bold', va='top', zorder=7)
        if i == 0:
            dd = pd.to_datetime(d); ax.set_title(f'{s}, {SEAS[d]}\n{dd.day} {dd:%b %Y}', fontsize=6.5, pad=3)
        if j == 0: ax.set_ylabel(['Crude oil', 'Condensate'][i], fontsize=7, fontweight='bold', labelpad=2)
cax = fig.add_axes([0.30, 0.05, 0.40, 0.018])
cb = fig.colorbar(im, cax=cax, orientation='horizontal'); cb.outline.set_linewidth(0.4); cb.ax.tick_params(width=0.4, length=2)
cb.set_label('log$_{10}$(C$_{max}$ + 1) (ppb)', fontsize=6)
from matplotlib.lines import Line2D
fig.legend(handles=[Line2D([], [], color='#1F6FA8', lw=0.8, label='500 ppb')], loc='lower left', bbox_to_anchor=(0.73, 0.035), fontsize=6, frameon=False)
fig.savefig(f'{OUT}/FigS_crude_vs_condensate.pdf', dpi=450); fig.savefig(f'{OUT}/FigS_crude_vs_condensate.png', dpi=300)
fig.savefig(f'{OUT}/preview.png', dpi=110)
