"""Fig. 1 (SI): study area, release sites and the four asset classes — built from Omri's GIS layers."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from matplotlib.lines import Line2D
from figlib import *
import scipy.io as sio
style()

SITES = {'E54': (33.8529, 32.2637), 'E65': (34.063029, 31.923470), 'H': (33.419625, 33.066910),
         'I': (33.860217, 33.353644), 'G': (33.346193, 32.717234), 'Tamar': (34.010577, 33.000471)}
land = land_polys()
import netCDF4 as nc
_b = nc.Dataset(f'{DATA}/etopo_bathy.nc'); _v = [k for k in _b.variables if k not in ('latitude','longitude','lat','lon')][0]
BLON = _b[[k for k in _b.variables if 'lon' in k][0]][:]; BLAT = _b[[k for k in _b.variables if 'lat' in k][0]][:]
DEP = -np.ma.filled(_b[_v][:].astype(float), np.nan); DEP[DEP <= 0] = np.nan; _LO, _LA = np.meshgrid(np.asarray(BLON), np.asarray(BLAT)); DEP[(_LO > 35.3) & (_LA < 33.0)] = np.nan  # mask inland lakes only
from matplotlib.colors import LinearSegmentedColormap
BCM = LinearSegmentedColormap.from_list('bathy', ['#f4f9fc', '#c6dbea', '#8fb6d3'])
def bathy(ax, levels, lab):
    m = ax.pcolormesh(BLON, BLAT, DEP, cmap=BCM, vmin=0, vmax=3000, shading='auto', zorder=0, rasterized=True)
    cs = ax.contour(BLON, BLAT, DEP, levels=levels, colors='#7a8c99', linewidths=0.3, zorder=0.5)
    ax.clabel(cs, levels=lab, fontsize=4.5, fmt='%d m', inline=True, inline_spacing=1)
    return m
eez = pd.read_csv(f'{DATA}/shapesAteret/il_eez_wgz.csv')[['POINT_X', 'POINT_Y']].values

# --- assets
MPA_KEEP = ["Iyye Hof Rosh Ha-Niqra", "Akhziv", "Yam Rosh Haniqra – Akhziv", "Yam Rosh Karmel", "Shiqmona",
            "Yam Dor Ha-Bonim", "Iyye Hof Dor U-Ma'agan Mikha'el", "Yam Gador", "Yamit Evtah Darom",
            "Holot Nizzanim (harhava)", "Yam Shiqma"]
ms, mr = load_layer('MPAs/MPAs in teritorrial waters Jan 2024', utm36)
mpas = [(r['PARK_ENG_N'], s) for s, r in zip(ms, mr) if r['PARK_ENG_N'] in MPA_KEEP]
# number MPAs north -> south
names_ns = sorted(set(n for n, _ in mpas), key=lambda n: -max(np.vstack(s)[:, 1].max() for m, s in mpas if m == n))
HEB = {'מעגן מיכאל': 'Maagan Michael', 'חדרה': 'Hadera', 'שורק 1': 'Sorek 1', 'פלמחים': 'Palmahim',
       'אשדוד': 'Ashdod', 'אשקלון': 'Ashkelon', 'שורק 2': 'Sorek 2', 'גליל מערבי': 'Western Galilee'}
ds, dr = load_layer('DesalinationPlants/DesalinationPlants', itm)
desal = pd.DataFrame([(HEB[r['Name']], *np.vstack(s).mean(0)) for s, r in zip(ds, dr)], columns=['n', 'x', 'y']).groupby('n').mean()
ps, _ = load_layer('PowerPlants/PowerPlant', utm36)
pp = np.array([np.vstack(s).mean(0) for s in ps])
ports_box = [np.asarray(p) for p in sio.loadmat(f'{DATA}/sitesAteret.mat', squeeze_me=True,
                                                struct_as_record=False)['sitesAteret'][7].pols]
PORT_N = ['Haifa', 'Hadera', 'HMB', 'Ashdod', 'Ashkelon']

def base(ax, ext):
    ax.set_facecolor('#f4f9fc')
    for p in land: ax.add_patch(Polygon(p, fc=LAND, ec=LANDEDGE, lw=0.3, zorder=1))
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect(1/np.cos(np.deg2rad(32.3)))
    for s in ax.spines.values(): s.set_visible(True); s.set_linewidth(0.5)

def deg(ax, xt, yt, fmt='{:g}'):
    ax.set_xticks(xt); ax.set_xticklabels([fmt.format(v) + '°E' for v in xt])
    ax.set_yticks(yt); ax.set_yticklabels([fmt.format(v) + '°N' for v in yt])

def scalebar(ax, x, y, km):
    d = km/(111.32*np.cos(np.deg2rad(y)))
    ax.plot([x, x+d], [y, y], color='k', lw=1.0, solid_capstyle='butt', zorder=8)
    ax.text(x+d/2, y+0.025*(ax.get_ylim()[1]-ax.get_ylim()[0])/1.6, f'{km} km', ha='center', va='bottom', fontsize=5.5)

def assets(ax, big=False):
    s = 1.7 if big else 1.0
    for n, poly in mpas:
        for part in poly: ax.add_patch(Polygon(part, fc=ASSET_C['MPAs'], ec='none', alpha=0.85, zorder=3))
    for b in ports_box:
        if big: ax.add_patch(Polygon(b, fc='none', ec=ASSET_C['Ports'], lw=0.5, ls=(0, (2, 1)), zorder=3))
        ax.plot(*b.mean(0), 'D', ms=2.4*s, mfc=ASSET_C['Ports'], mec='k', mew=0.25, zorder=5)
    ax.plot(pp[:, 0], pp[:, 1], '^', ms=2.6*s, mfc=ASSET_C['Power plants'], mec='k', mew=0.25, zorder=6, ls='none')
    ax.plot(desal.x, desal.y, 's', ms=2.2*s, mfc=ASSET_C['Desalination plants'], mec='k', mew=0.25, zorder=6, ls='none')

fig = plt.figure(figsize=(180*MM, 112*MM))
axA = fig.add_axes([0.05, 0.07, 0.50, 0.88]); axB = fig.add_axes([0.60, 0.07, 0.38, 0.88])

# ---------------- a
base(axA, (32.0, 36.0, 31.0, 35.0)); deg(axA, [32, 33, 34, 35, 36], [31, 32, 33, 34, 35])
BM = bathy(axA, [200, 1000, 2000], [200, 1000, 2000])
axA.plot(eez[:, 0], eez[:, 1], color='k', lw=0.7, zorder=4)
assets(axA)
for k, (x, y) in SITES.items():
    axA.plot(x, y, 'P', ms=5.5, mfc='w', mec='k', mew=0.6, zorder=7)
    axA.text(x + 0.07, y + 0.05, k, fontsize=6.5, fontweight='bold', zorder=7)
for t, (x, y, c) in {'Cyprus': (33.0, 34.85, MUTED), 'Lebanon': (35.75, 33.75, MUTED), 'Israel': (35.45, 32.35, MUTED),
                     'Egypt': (33.5, 31.03, MUTED), 'Israel EEZ': (33.25, 32.0, INK)}.items():
    axA.text(x, y, t, fontsize=6, color=c, ha='center', zorder=7)
x0, x1, y0, y1 = 34.3, 35.3, 31.55, 33.15
axA.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fc='none', ec='k', lw=0.5, ls=(0, (1.5, 1)), zorder=8))
axA.text(x1 - 0.03, y0 + 0.03, 'b', fontsize=6.5, fontweight='bold', ha='right', va='bottom', zorder=8)
scalebar(axA, 32.2, 31.25, 50)
panel_label(axA, 'a')

# ---------------- b
base(axB, (x0, x1, y0, y1)); deg(axB, [34.5, 35.0], [31.6, 32.0, 32.4, 32.8], '{:.1f}')
bathy(axB, [50, 100, 200, 500, 1000], [100, 500, 1000])
assets(axB, big=True)
# town labels on land with leader lines
towns = [('Western\nGalilee', 32.973, 'D'), ('Haifa', 32.83, 'PDP'), ('Maagan\nMichael', 32.567, 'D'),
         ('Hadera', 32.47, 'DPD'), ('Tel Aviv\n(Reading)', 32.109, 'P'), ('Sorek 1 & 2,\nPalmahim', 31.94, 'DDD'),
         ('Ashdod', 31.85, 'DPD'), ('Ashkelon', 31.645, 'DPD')]
cands = np.vstack([desal[['x', 'y']].values, pp, np.array([b.mean(0) for b in ports_box])])
for name, y, _ in towns:
    near = cands[np.abs(cands[:, 1] - y) < 0.04]
    xm = near[:, 0].max() if len(near) else 34.9
    axB.text(xm + 0.035, y, name, fontsize=5.2, va='center', ha='left', zorder=9, linespacing=1.0)
axB.annotate('HMB', ports_box[2].mean(0), xytext=(34.62, 32.38), fontsize=5.5, ha='center',
             arrowprops=dict(arrowstyle='-', lw=0.3, color=MUTED), zorder=9)
OFF = {2: (0.0, 0.035), 3: (0.0, -0.03), 9: (0, 0.02), 10: (0, -0.025)}
for i, n in enumerate(names_ns, 1):
    pts = np.vstack([np.vstack(s) for m, s in mpas if m == n]); xw = pts[:, 0].min(); yc = pts[:, 1].mean()
    dx, dy = OFF.get(i, (0, 0))
    axB.text(xw - 0.012 + dx, yc + dy, str(i), fontsize=5, color='#00704F', fontweight='bold', ha='right', va='center', zorder=9)
scalebar(axB, 34.35, 32.98, 20)
panel_label(axB, 'b')

h = [Line2D([], [], ls='none', marker='s', ms=3.6, mfc=ASSET_C['Desalination plants'], mec='k', mew=0.25, label='Desalination plant'),
     Line2D([], [], ls='none', marker='D', ms=3.6, mfc=ASSET_C['Ports'], mec='k', mew=0.25, label='Port (analysis box, b)'),
     Line2D([], [], ls='none', marker='^', ms=4, mfc=ASSET_C['Power plants'], mec='k', mew=0.25, label='Power plant'),
     plt.Rectangle((0, 0), 1, 1, fc=ASSET_C['MPAs'], alpha=0.85, label='Marine protected area'),
     Line2D([], [], ls='none', marker='P', ms=5, mfc='w', mec='k', mew=0.6, label='Release site'),
     Line2D([], [], color='k', lw=0.7, label='Israel EEZ')]
axA.legend(handles=h, loc='upper left', bbox_to_anchor=(0.01, 0.93), handletextpad=0.5, labelspacing=0.5, borderpad=0.6, fontsize=5.5, handlelength=1.6,
           frameon=True, facecolor='w', edgecolor='none', framealpha=0.9)
cax = axA.inset_axes([0.62, 0.075, 0.3, 0.022]); cb = fig.colorbar(BM, cax=cax, orientation='horizontal')
cb.set_ticks([0, 1000, 2000, 3000]); cb.ax.tick_params(labelsize=5, length=1.5, width=0.4); cb.outline.set_linewidth(0.4); cb.set_label('Depth (m)', fontsize=5.5, labelpad=2); cb.ax.xaxis.set_label_position('top')
save(fig, 'Fig1_study_area_bathymetry_v2')
print(names_ns)
