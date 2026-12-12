"""Fig. 5: worst-case scenario (E65, 30,000 t crude, 15 Jun 2018): concentration map + exposure/cost Sankey."""
import sys, numpy as np, pandas as pd, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.colors import ListedColormap
from scipy.ndimage import gaussian_filter
sys.path.insert(0, '/data/iberenshtein/oil_figs/fig1data'); sys.path.insert(0, '/data/iberenshtein/oil_figs/final1212')
from figlib import *
import figlib; figlib.OUT = '/data/iberenshtein/oil_figs/final1212/out'
import sankey3 as S
style(); mpl.rcParams.update({'axes.spines.top': True, 'axes.spines.right': True})

# ---- data: exposure + costs from Omri's tables (days = hours/24; cost = days x loss per day)
df = pd.read_csv('/data/iberenshtein/oil_figs/omri_1209/worst_case_1209.csv')

# ---- figure
W, H = 180, 100
fig = plt.figure(figsize=(W*MM, H*MM))
z = np.load('/data/iberenshtein/oil_figs/si_season/cmax30000.npz')
lon = np.round(np.unique(z['lon']), 2); lat = np.round(np.unique(z['lat']), 2)
k = np.where((z['site'] == 'E65') & (z['oil'] == 'GENERIC MEDIUM CRUDE') & (z['date'] == '20180615'))[0][0]
F = np.log10(z['cmax'][k] + 1)
cmap = ListedColormap(mpl.colormaps['magma_r'](np.linspace(0.0, 0.95, 256)))
axA = fig.add_axes([0.03, 0.15, 0.27, 0.80])
for p in land_polys(): axA.add_patch(Polygon(p, fc=LAND, ec=LANDEDGE, lw=0.3, zorder=3))
im = axA.pcolormesh(lon, lat, np.ma.masked_less_equal(F, 0), cmap=cmap, vmin=0, vmax=5, shading='nearest', rasterized=True)
cs = axA.contour(lon, lat, gaussian_filter(F, 1.5), [np.log10(301), np.log10(1001)], colors='k', linewidths=0.4,
                 linestyles=['-', (0, (2, 1))], zorder=2)
axA.set_xlim(33.2, 35.6); axA.set_ylim(31.2, 34.0); axA.set_aspect(1/np.cos(np.deg2rad(32.6)))
axA.set_xticks([33.5, 34.5, 35.5]); axA.set_xticklabels(['33.5°E', '34.5°E', '35.5°E'])
axA.set_yticks([31.5, 32.5, 33.5]); axA.set_yticklabels(['31.5°N', '32.5°N', '33.5°N'])
axA.plot(34.063029, 31.923470, 'P', ms=5, mfc='w', mec='k', mew=0.5, zorder=6)
axA.text(34.0, 31.86, 'E65', fontsize=6, fontweight='bold', ha='right', va='top', zorder=6, bbox=dict(boxstyle='square,pad=0.1', fc='w', ec='none', alpha=0.85))
for n_, (xx, yy) in {'Ashkelon': (34.57, 31.67), 'Ashdod': (34.65, 31.82), 'Tel Aviv': (34.78, 32.08),
                     'Hadera': (34.88, 32.44), 'Haifa': (35.0, 32.80)}.items():
    axA.plot(xx, yy, 'o', ms=1.8, mfc='k', mec='k', zorder=6); axA.text(xx + 0.06, yy, n_, fontsize=5.5, va='center', zorder=6)
axA.text(33.25, 33.95, '30,000 t crude oil\n15 June 2018', fontsize=5.5, va='top', zorder=7, bbox=dict(boxstyle='square,pad=0.25', fc='w', ec='none', alpha=0.9))
panel_label(axA, 'a', x=-0.05)
# mean surface current over this scenario's 42-day window (CMEMS forcing used in the simulation)
q_ = np.load('/data/iberenshtein/oil_figs/si_season/cur/mean_20180615.npz')
QX, QY = np.meshgrid(q_['lon'], q_['lat']); st = 4
qv = axA.quiver(QX[::st, ::st], QY[::st, ::st], q_['u'][::st, ::st], q_['v'][::st, ::st], color='w', edgecolor='k', linewidth=0.2,
                scale=1.6, scale_units='inches', width=0.004, headwidth=3.5, headlength=4, zorder=4)
axA.quiverkey(qv, 0.80, 0.045, 0.2, '0.2 m s$^{-1}$', labelpos='N', coordinates='axes', fontproperties={'size': 5}, color='k', labelsep=0.03)
cax = fig.add_axes([0.06, 0.07, 0.21, 0.018])
cb = fig.colorbar(im, cax=cax, orientation='horizontal'); cb.outline.set_linewidth(0.4); cb.ax.tick_params(width=0.4, length=2)
cb.set_label('log$_{10}$(C$_{max}$ + 1) (ppb)', fontsize=5.5)
from matplotlib.lines import Line2D
axA.legend(handles=[Line2D([], [], color='k', lw=0.5, label='300 ppb'), Line2D([], [], color='k', lw=0.5, ls=(0, (2, 1)), label='1,000 ppb')],
           loc='upper left', bbox_to_anchor=(0.0, 0.86), fontsize=5, handlelength=1.6, borderaxespad=0.4, frameon=True, facecolor='w', edgecolor='none', framealpha=0.9).set_zorder(7)

S.sankey3(df, scenario='', fig=fig, rect=(0.29, 0.0, 0.71, 1.0))
fig.text(0.293, 1.0, 'b', fontsize=8, fontweight='bold', va='top')
save(fig, 'Fig6_worst_case')
print('total', df.cost_musd.sum())
