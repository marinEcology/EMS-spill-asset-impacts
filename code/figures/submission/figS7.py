import sys; sys.path.insert(0, '/data/iberenshtein/oil_figs/fig1data'); sys.path.insert(0, '/data/iberenshtein/oil_figs/final1212')
"""SuppFig S7 (9 Dec 2026 pm): sensitivity of total potential loss to the disruption fraction f(C) (linear, log-linear, binary)
and to the hydrodynamic model (CMEMS vs SELIPS); 30,000 t, 72 scenarios per oil type. Data: Omri's columns H/I/J."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from figlib import *
import figlib; figlib.OUT = '/data/iberenshtein/oil_figs/final1212/out'
style()
T = pd.read_csv('/data/iberenshtein/oil_figs/final1212/out/Sensitivity_loss_functions_CMEMS_vs_SELIPS.csv')
FC = [('linear', 'Linear'), ('loglinear', 'Log-linear'), ('binary', 'Binary')]
TY = [('Power Plants_busd', 'Power plants', '#0072B2'), ('Ports_busd', 'Ports', '#E69F00'), ('Desalination Plants_busd', 'Desalination plants', '#009E73')]
W, H = 180, 70
fig, axs = plt.subplots(1, 2, figsize=(W*MM, H*MM)); fig.subplots_adjust(left=0.08, right=0.98, bottom=0.2, top=0.86, wspace=0.28)
for ax, (oil, title), lab in zip(axs, [('crude', 'Generic medium crude'), ('condensate', 'Sable Island condensate')], 'ab'):
    xs, labels = [], []
    for i, (k, kl) in enumerate(FC):
        for j, (m, hatch) in enumerate([('CMEMS', None), ('SELIPS', '////')]):
            r = T[(T.model == m) & (T.oil == oil) & (T.f_C == k)].iloc[0]; x = i*2.6 + j; bot = 0
            for col, tl, c in TY:
                ax.bar(x, r[col], 0.85, bottom=bot, color=c, hatch=hatch, edgecolor='w', lw=0.3, label=tl if (i, j) == (0, 0) else None); bot += r[col]
            ax.text(x, bot, f'{bot:.1f}', ha='center', va='bottom', fontsize=5)
            xs.append(x); labels.append(m)
        ax.text(i*2.6 + 0.5, -0.17, kl, transform=ax.get_xaxis_transform(), ha='center', va='top', fontsize=6, fontweight='bold')
    ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=5)
    ax.set_ylabel('Total potential loss (US$ billion)'); ax.set_title(title, fontsize=6.5, fontweight='bold', loc='left')
    ax.text(-0.12, 1.1, lab, transform=ax.transAxes, fontsize=8, fontweight='bold', va='top')
axs[0].legend(loc='upper left', fontsize=5, frameon=False)
save(fig, 'SuppFig_S7_loss_function')
