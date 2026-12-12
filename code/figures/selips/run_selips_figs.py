import sys, os, matplotlib
matplotlib.use('Agg')
E = '/data/iberenshtein/oil_figs/figs_ext'; W = '/data/iberenshtein/oil_figs/figs_selips'; D = f'{W}/data'
os.makedirs(f'{W}/out', exist_ok=True)
sys.path.insert(0, '/data/iberenshtein/oil_figs/fig1data'); sys.path.insert(0, E)
import figlib
def save(fig, name):
    fig.savefig(f'{W}/out/{name}.pdf'); fig.savefig(f'{W}/out/{name}.png', dpi=600)
figlib.save = save
JOBS = [
 ('fig4_maps.py', [(f'{E}/data/maps_30000t.npz', f'{D}/maps_selips_30000t.npz'),
                   ("save(fig, 'Fig4_max_concentration')", "save(fig, 'SuppFig6_max_concentration_SELIPS')")]),
 ('fig3_ranks.py', [(f'{E}/data/summary_all_ext.pkl', f'{D}/summary_selips.pkl'),
                    ("d = d[d.set.isin(['original', 'new'])]", ''),
                    ("save(fig, 'Fig3_rank_matrices')", "save(fig, 'SuppFig7_rank_matrices_SELIPS')")]),
 ('fig5_connectivity.py', [(f'{E}/data/summary_all_ext.pkl', f'{D}/summary_selips.pkl'),
                           ("d = d[d.set.isin(['original', 'new'])]", ''),
                           ("save(fig, 'Fig5_connectivity')", "save(fig, 'SuppFig8_connectivity_SELIPS')")]),
]
for f, reps in JOBS:
    s = open(f'{E}/{f}').read()
    for a, b in reps:
        assert a in s, (f, a); s = s.replace(a, b)
    s = s.replace('from figlib import *', 'from figlib import *\nsave = figlib.save')
    print('==', f); exec(compile(s, f, 'exec'), {'__name__': '__main__', 'figlib': figlib})
