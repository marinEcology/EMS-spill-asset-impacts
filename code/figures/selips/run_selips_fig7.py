import sys, matplotlib
matplotlib.use('Agg')
E = '/data/iberenshtein/oil_figs/figs_ext'; W = '/data/iberenshtein/oil_figs/figs_selips'; D = f'{W}/data'
sys.path.insert(0, '/data/iberenshtein/oil_figs/fig1data'); sys.path.insert(0, E)
import figlib
def save(fig, name):
    fig.savefig(f'{W}/out/{name}.pdf'); fig.savefig(f'{W}/out/{name}.png', dpi=600)
figlib.save = save
reps = [(f'{E}/data/summary_all_ext.pkl', f'{D}/summary_selips.pkl'),
        ("d = d[d.set.isin(['original', 'new'])]", ''),
        (".days.sum().unstack() / NSC", ".days.sum().unstack()"),
        (".cost.sum().unstack().drop(columns='MPAs') / NSC", ".cost.sum().unstack().drop(columns='MPAs')"),
        ("'Values: mean exposure days per scenario'", "'Values: cumulative exposure days, 12 release dates (Generic Medium Crude)'"),
        ("'Values: mean potential loss per scenario (US$ M)'", "'Values: cumulative potential loss, US$ M (Generic Medium Crude)'"),
        ("save(fig, 'Fig3_rank_matrices')", "save(fig, 'SuppFig7_rank_matrices_SELIPS')")]
s = open(f'{E}/fig3_ranks.py').read()
for a, b in reps:
    assert a in s, a; s = s.replace(a, b)
s = s.replace('from figlib import *', 'from figlib import *\nsave = figlib.save')
exec(compile(s, 'fig7', 'exec'), {'__name__': '__main__', 'figlib': figlib})
print('E', E.round(1).to_string(), '\nC', Cst.round(1).to_string()) if False else None
