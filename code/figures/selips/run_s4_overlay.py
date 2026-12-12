import sys, re, matplotlib, numpy as np
matplotlib.use('Agg')
E = '/data/iberenshtein/oil_figs/figs_ext'; W = '/data/iberenshtein/oil_figs/figs_selips'; D = f'{W}/data'
sys.path.insert(0, '/data/iberenshtein/oil_figs/fig1data'); sys.path.insert(0, E)
import figlib
def save(fig, name):
    fig.savefig(f'{W}/out/{name}.pdf'); fig.savefig(f'{W}/out/{name}.png', dpi=600)
figlib.save = save
cz = np.load(f'{D}/cmems_orig_sites.npz')
np.savez(f'{D}/_cmems_oriented.npz', **{k: cz[k] for k in cz.files if k.startswith(('site_', 'cmax_all'))})   # orientation verified (r=0.93 as-is)
s = open(f'{E}/fig4_maps.py').read()
s = re.sub(r'fontsize=(5|5\.5|6|6\.5)\b', 'fontsize=7', s)          # Nature Sustainability: all text 7 pt
HALO = "[pe.Stroke(linewidth=1.9, foreground='k'), pe.Normal()]"
reps = [
 (f'{E}/data/maps_30000t.npz', f'{D}/maps_selips_30000t.npz'),
 ("style()", "style()\nimport matplotlib.patheffects as pe, matplotlib.lines\nplt.rcParams.update({'font.size': 7, 'axes.labelsize': 7, 'xtick.labelsize': 7, 'ytick.labelsize': 7, 'legend.fontsize': 7})"),
 ("NRUN = int(z['n'])", "NRUN = int(z['n'])\ncm = np.load('%s/_cmems_oriented.npz')\nCMALL = np.log10(cm['cmax_all'] + 1)\nCMS = {k: np.log10(cm['site_' + k] + 1) for k in ['E54', 'E65', 'H', 'I', 'G', 'Tamar']}" % D),
 ("im = field(axA, Lall)", "im = field(axA, Lall)\naxA.contour(lon, lat, gaussian_filter(CMALL, 1.5), [THR], colors='w', linewidths=0.8, zorder=2).set_path_effects(%s)" % HALO),
 ("    ax.contour(lon, lat, gaussian_filter(Lall, 1.5), [THR], colors='#333333', linewidths=0.4, linestyles=[(0, (2, 1))], zorder=2)",
  "    ax.contour(lon, lat, gaussian_filter(Lall, 1.5), [THR], colors='#333333', linewidths=0.4, linestyles=[(0, (2, 1))], zorder=2)\n"
  "    ax.contour(lon, lat, gaussian_filter(CMS[k], 1.5), [THR], colors='w', linewidths=0.8, zorder=3).set_path_effects(%s)" % HALO),
]
for x, y in reps:
    assert x in s, x
    s = s.replace(x, y, 1)
# replace the bottom legend with a compact one below the colour bar
a = s.index('fig.legend('); b = s.index("save(fig, 'Fig4_max_concentration')")
s = s[:a] + (
 "hl = [matplotlib.lines.Line2D([], [], color='k', lw=0.6, label='500 ppb, SELIPS'),\n"
 "      matplotlib.lines.Line2D([], [], color='w', lw=0.8, path_effects=%s, label='500 ppb, CMEMS\\n(main text)'),\n"
 "      Patch(fc=FOOT, alpha=0.7, ec='#0B5E66', lw=0.5, label='Site >500 ppb,\\nSELIPS'),\n"
 "      Patch(fc=mpl.colormaps['Greys'](0.4), label='All sites, SELIPS')]\n"
 "fig.legend(handles=hl, loc='upper left', bbox_to_anchor=(0.835, 0.235), ncol=1, fontsize=7, handlelength=1.4, labelspacing=0.6)\n" % HALO) + "save(fig, 'SuppFig4_max_concentration_SELIPS_vs_CMEMS')" + s[b + len("save(fig, 'Fig4_max_concentration')"):]
s = s.replace('from figlib import *', 'from figlib import *\nsave = figlib.save\nfrom matplotlib.patches import Patch')
exec(compile(s, 'figS4', 'exec'), {'__name__': '__main__', 'figlib': figlib, 'matplotlib': matplotlib})
