"""
Three-level Sankey (release site -> asset type -> asset) with an aligned cost panel.
Nature / Nature Sustainability style (180 mm wide, Arial 5-7 pt, editable Type 42 fonts,
Okabe-Ito colour-blind-safe palette).

Encoding
  * Ribbon and node heights = exposure days above the asset-specific threshold (one unit throughout).
  * Cost panel: horizontal bars on a log10 axis (US$ million), aligned row-by-row with the assets.
  * Bottom bar: share of total cost by asset type.

Input CSV columns:  site, asset_type, asset, threshold_ppb, exposure_days, cost_musd
(empty cost_musd = not estimated)
    python sankey3.py                         # built-in example (current Fig. 5 values)
    python sankey3.py scenario.csv Fig5 "30,000 t crude oil, summer 2018"
Requires numpy, pandas, matplotlib.
"""
import sys, io
import numpy as np, pandas as pd, matplotlib as mpl, matplotlib.pyplot as plt

EXAMPLE = """site,asset_type,asset,threshold_ppb,exposure_days,cost_musd
E65,Power plants,Ashkelon,1000,5.1,2897
E65,Power plants,Ashdod,1000,4.2,1779
E65,Power plants,Tel Aviv (Reading),1000,1.7,179
E65,Power plants,Hadera,1000,0.7,688
E65,Ports,Ashdod,1000,7.3,53.6
E65,Ports,Ashkelon,1000,4.8,
E65,Ports,HMB,1000,3.3,
E65,Ports,Hadera,1000,2.2,
E65,Desalination plants,Ashdod,500,1.4,0.30
E65,Desalination plants,Sorek 1,500,1.4,0.41
E65,Desalination plants,Sorek 2,500,1.3,0.46
E65,Desalination plants,Palmahim,500,1.3,0.26
E65,Desalination plants,Ashkelon,500,1.1,0.40
E65,Desalination plants,Maagan Michael,500,0.2,
E65,Desalination plants,Hadera,500,0.1,0.03
"""

# ------------------------------------------------------------------ style
MM = 1/25.4
mpl.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'Liberation Sans'],
                     'font.size': 6, 'pdf.fonttype': 42, 'ps.fonttype': 42, 'axes.linewidth': 0.5})
COLORS = {'Power plants': '#CC79A7', 'Ports': '#E69F00', 'Desalination plants': '#0072B2'}   # Okabe-Ito
ORDER = ['Power plants', 'Ports', 'Desalination plants']
INK, MUTED, RULE = '#1A1A1A', '#6B6B6B', '#BDBDBD'
SITE_COLOR = '#3C3C3C'

# ------------------------------------------------------------------ layout (data units; y spans 0..1)
FIG_W, FIG_H = 180, 100          # mm (Nature Sustainability double column)
X_SITE, X_TYPE, X_ASSET = 0.0, 1.05, 2.15
NODE_W = 0.045
X_DAYS = X_ASSET + 1.22          # right edge of the days column
X_DOT = X_DAYS - 0.25            # x of the exposure-size circles
DOT_MAX_MS, DOT_REF = 9.0, 7.5   # marker diameter (pt) at DOT_REF days; circle AREA is proportional to days


def dot_ms(d):
    return max(1.6, DOT_MAX_MS*np.sqrt(max(d, 0)/DOT_REF))   # 1.6 pt floor keeps tiny values visible
COST_X0, COST_X1 = 3.58, 4.64    # cost-bar axis extent
LOG_MIN, LOG_MAX = -2, 4         # 0.01 .. 10,000 US$ M
GAP_TYPE, GAP_ASSET, GAP_GROUP, MIN_SLOT = 0.085, 0.010, 0.045, 0.036
RIBBON_ALPHA = 0.38


# ------------------------------------------------------------------ vector icons (white glyph on coloured disc)
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Circle, Arc

def _bolt(ia):
    ia.add_patch(plt.Polygon([(0.12, 0.62), (-0.30, -0.04), (-0.03, -0.04), (-0.12, -0.62), (0.30, 0.06), (0.03, 0.06)],
                             fc='w', ec='none'))

def _anchor(ia, lw=0.9):
    k = dict(color='w', lw=lw, solid_capstyle='round')
    ia.add_patch(Circle((0, 0.46), 0.11, fc='none', ec='w', lw=lw))
    ia.plot([0, 0], [0.35, -0.55], **k); ia.plot([-0.26, 0.26], [0.22, 0.22], **k)
    ia.add_patch(Arc((0, -0.12), 0.84, 0.84, theta1=200, theta2=340, ec='w', lw=lw))
    for sx in (-1, 1):
        x0, y0 = sx*0.395, -0.26
        ia.plot([x0, x0 + sx*0.10], [y0, y0 + 0.07], **k); ia.plot([x0, x0 - sx*0.02], [y0, y0 + 0.13], **k)

def _drop(ia):
    v = [(0, 0.66), (0.14, 0.42), (0.40, 0.14), (0.40, -0.12), (0.40, -0.42), (0.20, -0.58), (0, -0.58),
         (-0.20, -0.58), (-0.40, -0.42), (-0.40, -0.12), (-0.40, 0.14), (-0.14, 0.42), (0, 0.66), (0, 0.66)]
    c = [Path.MOVETO] + [Path.CURVE4]*12 + [Path.CLOSEPOLY]
    ia.add_patch(PathPatch(Path(v, c), fc='w', ec='none'))
    ia.plot([-0.22, -0.08, 0.08, 0.22], [-0.20, -0.12, -0.24, -0.16], color='#0072B2', lw=0.6)   # wave inside drop

ICONS = {'Power plants': _bolt, 'Ports': _anchor, 'Desalination plants': _drop}

def add_icon(fig, ax, x, y, kind, color, d_mm=4.6):
    """Place a circular icon of diameter d_mm centred at data point (x, y)."""
    fx, fy = fig.transFigure.inverted().transform(ax.transData.transform((x, y)))
    fw, fh = fig.get_size_inches()*25.4
    w, h = d_mm/fw, d_mm/fh
    ia = fig.add_axes([fx - w/2, fy - h/2, w, h]); ia.set_xlim(-1, 1); ia.set_ylim(-1, 1); ia.axis('off')
    ia.add_patch(Circle((0, 0), 0.98, fc=color, ec='none'))
    if kind in ICONS: ICONS[kind](ia)


def ribbon(ax, x0, a0, b0, x1, a1, b1, color, alpha=RIBBON_ALPHA, n=80):
    t = np.linspace(0, 1, n); s = 3*t**2 - 2*t**3          # smoothstep
    xs = x0 + (x1 - x0)*t
    ax.fill_between(xs, a0 + (a1 - a0)*s, b0 + (b1 - b0)*s, color=color, alpha=alpha, lw=0, zorder=1)


def cost_x(c):
    return COST_X0 + (np.log10(c) - LOG_MIN)/(LOG_MAX - LOG_MIN)*(COST_X1 - COST_X0)


def fmt_cost(c):
    return f'{c:,.0f}' if c >= 100 else (f'{c:,.1f}' if c >= 10 else f'{c:.2f}')


def sankey3(df, out='Fig5_sankey', scenario='', fig=None, rect=(0.0, 0.0, 1.0, 1.0)):
    """Draw into a new figure, or into `fig` at `rect` (figure fractions) when composing a multi-panel figure."""
    own = fig is None
    site = df['site'].iloc[0]
    types = [t for t in ORDER if t in set(df['asset_type'])] + sorted(set(df['asset_type']) - set(ORDER))
    D = df['exposure_days'].sum()
    s2 = (1 - GAP_TYPE*(len(types) - 1))/D                      # scale for site/type columns

    h_avail = 1 - GAP_ASSET*(len(df) - len(types)) - GAP_GROUP*(len(types) - 1)
    s3 = h_avail/D
    for _ in range(60):                                          # make room for minimum label slots
        used = np.maximum(df['exposure_days'].values*s3, MIN_SLOT).sum()
        if used <= h_avail: break
        s3 *= h_avail/used

    if own: fig = plt.figure(figsize=(FIG_W*MM, FIG_H*MM))
    ax = fig.add_axes(rect)
    ax.set_xlim(-0.55, 4.75); ax.set_ylim(-0.17, 1.13); ax.axis('off')

    # headers + hairline
    for x, txt, ha in [(X_SITE, 'Release site', 'center'), (X_TYPE - NODE_W/2, 'Asset type', 'left'),
                       (X_ASSET - NODE_W/2, 'Asset', 'left'), (X_DAYS, 'Exposure (d)', 'right'),
                       (COST_X0, 'Potential closure cost (US$ million)', 'left')]:
        ax.text(x, 1.105, txt, ha=ha, va='bottom', fontsize=6, color=MUTED, fontweight='bold')
    ax.plot([-0.5, 4.7], [1.092, 1.092], color=RULE, lw=0.4)

    # site node
    h_site = D*s2; top_site = 0.5 + h_site/2
    ax.add_patch(plt.Rectangle((X_SITE - NODE_W/2, top_site - h_site), NODE_W, h_site, fc=SITE_COLOR, ec='none', zorder=3))
    ax.text(X_SITE - NODE_W, 0.53, site, ha='right', va='bottom', fontsize=9, fontweight='bold', color=INK)
    if False: ax.text(X_SITE - NODE_W, 0.51, f'{D:.1f} exposure\ndays in total', ha='right', va='top', fontsize=5.5,
            color=MUTED, linespacing=1.25)
    if scenario:
        ax.text(X_SITE - NODE_W, 0.40, scenario.replace(', ', '\n'), ha='right', va='top', fontsize=5.5,
                color=MUTED, linespacing=1.25)

    # cost axis (bottom) with light reference lines
    yb = -0.035
    for k in range(LOG_MIN, LOG_MAX + 1):
        xk = cost_x(10.0**k)
        ax.plot([xk, xk], [yb, 1.03], color='#EDEDED', lw=0.4, zorder=0)
        ax.plot([xk, xk], [yb, yb - 0.012], color=INK, lw=0.5)
        if (k - LOG_MIN) % 2 == 0:   # label every other decade so labels never collide
            ax.text(xk, yb - 0.022, f'{10.0**k:,.{max(0, -k)}f}', ha='center', va='top', fontsize=5.5, color=INK)
    ax.plot([COST_X0, COST_X1], [yb, yb], color=INK, lw=0.5)

    y_type, y_src, y_asset = 1.0, top_site, 1.0
    totals = {}
    for t in types:
        sub = df[df['asset_type'] == t].sort_values('exposure_days', ascending=False)
        col = COLORS.get(t, '#999999'); thr = int(sub['threshold_ppb'].iloc[0])
        d = sub['exposure_days'].sum(); h = d*s2
        totals[t] = sub['cost_musd'].sum(skipna=True)
        ribbon(ax, X_SITE + NODE_W/2, y_src, y_src - h, X_TYPE - NODE_W/2, y_type, y_type - h, col)
        ax.add_patch(plt.Rectangle((X_TYPE - NODE_W/2, y_type - h), NODE_W, h, fc=col, ec='none', zorder=3))
        add_icon(fig, ax, X_TYPE - NODE_W/2 + 0.055, y_type + 0.032, t, col)
        ax.text(X_TYPE - NODE_W/2 + 0.15, y_type + 0.032, t.replace('Desalination plants', 'Desalination\nplants'), ha='left', va='center', fontsize=6.5, fontweight='bold', color=INK, zorder=5, bbox=dict(boxstyle='square,pad=0.15', fc='w', ec='none'))
        ax.text(X_TYPE + NODE_W/2 + 0.03, y_type - 0.012, f'{d:.1f} d\n>{thr:,} ppb', ha='left', va='top',
                fontsize=5.5, color=INK, linespacing=1.3, zorder=4)
        y_out = y_type
        for _, r in sub.iterrows():
            ha = r['exposure_days']*s2; h3 = r['exposure_days']*s3
            slot = max(h3, MIN_SLOT); top = y_asset - (slot - h3)/2; yc = top - h3/2
            ribbon(ax, X_TYPE + NODE_W/2, y_out, y_out - ha, X_ASSET - NODE_W/2, top, top - h3, col)
            ax.add_patch(plt.Rectangle((X_ASSET - NODE_W/2, top - h3), NODE_W, h3, fc=col, ec='none', zorder=3))
            ax.text(X_ASSET + NODE_W/2 + 0.035, yc, r['asset'], ha='left', va='center', fontsize=6, color=INK)
            ax.text(X_DAYS, yc, f"{r['exposure_days']:.1f}", ha='right', va='center', fontsize=6, color=INK)
            ax.plot(X_DOT, yc, 'o', ms=dot_ms(r['exposure_days']), mfc=col, mec='w', mew=0.3, zorder=4)
            ax.plot([X_DAYS + 0.04, COST_X0 - 0.02], [yc, yc], color='#E0E0E0', lw=0.4, ls=(0, (1, 1.5)), zorder=0)
            c = r['cost_musd']; bh = min(0.022, 0.8*slot)
            if pd.isna(c):
                ax.text(COST_X0 + 0.02, yc, 'n.e.', ha='left', va='center', fontsize=5.5, color=MUTED, style='italic')
            else:
                ax.add_patch(plt.Rectangle((COST_X0, yc - bh/2), cost_x(c) - COST_X0, bh, fc=col, ec='none', zorder=3))
                ax.text(cost_x(c) + 0.03, yc, fmt_cost(c), ha='left', va='center', fontsize=5.5, color=INK, zorder=4)
            y_out -= ha; y_asset -= slot + GAP_ASSET
        y_asset += GAP_ASSET - GAP_GROUP
        y_src -= h; y_type -= h + GAP_TYPE

    # size legend for exposure circles
    yl = -0.075
    ax.text(X_DAYS, yl + 0.045, 'Exposure (d)', ha='right', va='center', fontsize=5, color=MUTED)
    for i, dref in enumerate([1, 3, 7]):
        xl = X_ASSET + 0.38 + i*0.22
        ax.plot(xl, yl, 'o', ms=dot_ms(dref), mfc='#9E9E9E', mec='w', mew=0.3)
        ax.text(xl + 0.06, yl, f'{dref}', ha='left', va='center', fontsize=5, color=MUTED)

    # total + share-of-cost bar (bottom right)
    total = sum(totals.values())
    yT = -0.12
    ax.text(COST_X0, yT, 'Total', ha='left', va='center', fontsize=6.5, fontweight='bold', color=INK)
    ax.text(COST_X1 + 0.15, yT, f'US${total:,.0f} M', ha='right', va='center', fontsize=7, fontweight='bold', color=INK)
    x = COST_X0 + 0.28; w_all = COST_X1 - 0.62 - x
    for t in types:
        w = w_all*totals[t]/total
        ax.add_patch(plt.Rectangle((x, yT - 0.011), max(w, 0.004), 0.022, fc=COLORS.get(t), ec='none'))
        x += w
    shares = ' · '.join(f"{t.split()[0].lower()} {100*totals[t]/total:.{2 if totals[t]/total < 0.01 else 1}f}%"
                             for t in types)
    if False: ax.text(COST_X0 + 0.28, yT - 0.022, shares, ha='left', va='top', fontsize=5, color=MUTED)

    if own:
        fig.savefig(out + '.pdf', bbox_inches='tight', pad_inches=0.03)
        fig.savefig(out + '.png', dpi=300, bbox_inches='tight', pad_inches=0.03)
    return fig


if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else io.StringIO(EXAMPLE)
    out = sys.argv[2] if len(sys.argv) > 2 else 'Fig5_sankey'
    scen = sys.argv[3] if len(sys.argv) > 3 else '30,000 t crude oil, summer 2018'
    df = pd.read_csv(src)
    df['cost_musd'] = pd.to_numeric(df['cost_musd'], errors='coerce')
    sankey3(df, out, scen)
