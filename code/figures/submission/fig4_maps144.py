import sys; sys.path.insert(0, '/data/iberenshtein/oil_figs/fig1data'); sys.path.insert(0, '/data/iberenshtein/oil_figs/final1212')
"""Fig. 2: maximum simulated oil concentration, 30,000-t scenarios (144 runs) and site-specific envelopes."""
import numpy as np, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.colors import ListedColormap
import pandas as pd
from figlib import *
from scipy.ndimage import gaussian_filter
style()

z = np.load('/data/iberenshtein/oil_figs/si_season/cmax30000.npz')
lon = np.round(np.unique(z['lon']), 2); lat = np.round(np.unique(z['lat']), 2)
C = z['cmax']                       # (144, lat, lon) — MATLAB row = lat, col = lon
site = z['site']
L = np.log10(C + 1)
Lall = L.max(0)
THR = np.log10(500 + 1)
SITES = {'E54': (33.8529, 32.2637), 'E65': (34.063029, 31.923470), 'H': (33.419625, 33.066910),
         'I': (33.860217, 33.353644), 'G': (33.346193, 32.717234), 'Tamar': (34.010577, 33.000471)}
land = land_polys()
eez = pd.read_csv(f'{DATA}/shapesAteret/il_eez_wgz.csv')[['POINT_X', 'POINT_Y']].values
cmap = ListedColormap(mpl.colormaps['magma_r'](np.linspace(0.0, 0.95, 256)))
VMAX = 5.0
GREY = ListedColormap(mpl.colormaps['Greys'](np.linspace(0.10, 0.62, 256)))
FOOT = '#2BB3C0'          # categorical 'footprint' colour, deliberately outside the concentration colour scale

def base(ax, labels=True):
    for p in land: ax.add_patch(Polygon(p, fc=LAND, ec=LANDEDGE, lw=0.3, zorder=3))
    ax.plot(eez[:, 0], eez[:, 1], color='k', lw=0.7 if labels else 0.5, zorder=4)   # Israel EEZ border
    ax.set_xlim(32, 36); ax.set_ylim(31, 35); ax.set_aspect(1/np.cos(np.deg2rad(33)))
    for s in ax.spines.values(): s.set_visible(True); s.set_linewidth(0.5)
    ax.set_xticks(range(32, 37)); ax.set_yticks(range(31, 36))
    if labels:
        ax.set_xticklabels([f'{v}°E' for v in range(32, 37)]); ax.set_yticklabels([f'{v}°N' for v in range(31, 36)])
    else:
        ax.set_xticklabels([]); ax.set_yticklabels([])

def field(ax, F):
    m = ax.pcolormesh(lon, lat, np.ma.masked_less_equal(F, 0), cmap=cmap, vmin=0, vmax=VMAX, shading='nearest',
                      rasterized=True, zorder=1)
    ax.contour(lon, lat, gaussian_filter(F, 1.5), [THR], colors='k', linewidths=0.45, zorder=2)   # light smoothing (~1.5 km) for a legible contour
    return m

fig = plt.figure(figsize=(180*MM, 100*MM))
axA = fig.add_axes([0.05, 0.09, 0.44, 0.86]); base(axA)
im = field(axA, Lall)
for k, (x, y) in SITES.items():
    axA.plot(x, y, 'P', ms=5, mfc='w', mec='k', mew=0.5, zorder=6)
    axA.text(x + 0.07, y + 0.05, k, fontsize=6, fontweight='bold', zorder=6,
             bbox=dict(boxstyle='square,pad=0.1', fc='w', ec='none', alpha=0.85))
for k, (x, y) in {'Ashkelon': (34.57, 31.67), 'Tel Aviv': (34.78, 32.08), 'Haifa': (35.0, 32.80), 'Beirut': (35.50, 33.89)}.items():
    axA.plot(x, y, 'o', ms=2, mfc='k', mec='k', zorder=6); axA.text(x + 0.07, y, k, fontsize=5.5, va='center', zorder=6)
axA.text(0.03, 0.97, 'All sites, n = 144', transform=axA.transAxes, fontsize=6, va='top', zorder=6)
axA.text(33.62, 32.45, 'Israel EEZ', fontsize=6, color=INK, ha='center', zorder=6,
         bbox=dict(boxstyle='square,pad=0.1', fc='w', ec='none', alpha=0.85))
def scalebar(ax, x, y, km):
    d = km/(111.32*np.cos(np.deg2rad(y)))
    ax.plot([x, x + d], [y, y], color='k', lw=1.0, solid_capstyle='butt', zorder=7)
    ax.text(x + d/2, y + 0.05, f'{km} km', ha='center', va='bottom', fontsize=5.5, zorder=7)
scalebar(axA, 32.15, 31.12, 50)
panel_label(axA, 'a')

order = ['I', 'Tamar', 'H', 'G', 'E54', 'E65']
x0s, y0s, w, h = [0.53, 0.685], [0.67, 0.385, 0.10], 0.15, 0.275
for n, k in enumerate(order):
    ax = fig.add_axes([x0s[n % 2], y0s[n//2], w, h]); base(ax, labels=False)
    # background: entire extent from all sites (grey, same quantity as a); overlay: this site's >500 ppb footprint
    ax.pcolormesh(lon, lat, np.ma.masked_less_equal(Lall, 0), cmap=GREY, vmin=0, vmax=VMAX, shading='nearest',
                  rasterized=True, zorder=1)
    Fs = gaussian_filter(L[site == k].max(0), 1.5)
    ax.contourf(lon, lat, Fs, [THR, 99], colors=[FOOT], alpha=0.7, zorder=2)
    ax.contour(lon, lat, Fs, [THR], colors='#0B5E66', linewidths=0.5, zorder=2)
    ax.contour(lon, lat, gaussian_filter(Lall, 1.5), [THR], colors='#333333', linewidths=0.4, linestyles=[(0, (2, 1))], zorder=2)
    ax.plot(*SITES[k], 'P', ms=4, mfc='w', mec='k', mew=0.5, zorder=6)
    ax.text(0.05, 0.95, f'{k}', transform=ax.transAxes, fontsize=6.5, fontweight='bold', va='top', zorder=6)
    if n//2 == 2: ax.set_xticklabels(['', '33°E', '', '35°E', ''])
    if n % 2 == 0: ax.set_yticklabels(['', '32°N', '', '34°N', ''])
    if n == 0: panel_label(ax, 'b', x=-0.1)

cax = fig.add_axes([0.875, 0.25, 0.012, 0.55])
cb = fig.colorbar(im, cax=cax, extend='max'); cb.outline.set_linewidth(0.4); cb.ax.tick_params(width=0.4, length=2)
cb.set_label('Maximum oil concentration, log$_{10}$(C$_{max}$ + 1) (ppb)')
pass  # 500 ppb tick on colour bar removed
cax.text(1.0, THR, '', fontsize=5)
if False: cax.text(-0.5, THR, '500 ppb', fontsize=5, ha='right', va='center', transform=cax.get_yaxis_transform())
from matplotlib.patches import Patch
if False: fig.legend(handles=[Patch(fc=mpl.colormaps['Greys'](0.4), label='All sites: maximum concentration (as in a); dashed: all-site >500 ppb extent'),
                    Patch(fc=FOOT, alpha=0.7, ec='#0B5E66', lw=0.5, label='Area where this site exceeds 500 ppb (extent only)')],
           loc='lower center', bbox_to_anchor=(0.69, -0.015), ncol=2, fontsize=5.5, handlelength=1.4, columnspacing=1.2)
save(fig, 'Fig4_max_concentration')
print('max log', Lall.max(), {k: float((L[site == k].max(0) > THR).sum()) for k in order})
