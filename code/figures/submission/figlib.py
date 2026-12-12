"""Shared helpers for the asset-paper figures: Nature style, shapefile reader, TM projections."""
import struct, math, os, numpy as np, matplotlib as mpl

MM = 1/25.4
DATA = '/data/iberenshtein/oil_figs/fig1data'
UP = '/root/.claude/uploads/d02cf8f1-04ee-5b37-a8eb-10a7e6859aed'
OUT = '/data/iberenshtein/oil_figs/final1212/out'
os.makedirs(OUT, exist_ok=True)

def style():
    mpl.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'Liberation Sans'],
        'font.size': 6, 'axes.labelsize': 6, 'axes.titlesize': 6.5, 'xtick.labelsize': 5.5, 'ytick.labelsize': 5.5,
        'legend.fontsize': 5.5, 'legend.frameon': False, 'axes.linewidth': 0.5, 'lines.linewidth': 0.8,
        'xtick.major.width': 0.5, 'ytick.major.width': 0.5, 'xtick.major.size': 2, 'ytick.major.size': 2,
        'axes.spines.top': False, 'axes.spines.right': False, 'pdf.fonttype': 42, 'ps.fonttype': 42,
        'savefig.dpi': 450, 'savefig.bbox': 'tight', 'savefig.pad_inches': 0.02})

# consistent colours across all figures
SITE_ORDER = ['E65', 'E54', 'G', 'Tamar', 'H', 'I']            # south -> north-ish, impact order
SITE_C = {'E65': '#D55E00', 'E54': '#E69F00', 'G': '#CC79A7', 'Tamar': '#0072B2', 'H': '#56B4E9', 'I': '#009E73'}
ASSET_C = {'Power plants': '#CC79A7', 'Ports': '#E69F00', 'Desalination plants': '#0072B2', 'MPAs': '#009E73'}
LAND, LANDEDGE, INK, MUTED = '#E0E0E0', '#9A9A9A', '#1A1A1A', '#6B6B6B'

def panel_label(ax, s, x=-0.02, y=1.02, ha='right'):
    ax.text(x, y, s, transform=ax.transAxes, fontsize=8, fontweight='bold', ha=ha, va='bottom')

def save(fig, name):
    fig.savefig(f'{OUT}/{name}.pdf'); fig.savefig(f'{OUT}/{name}.png', dpi=300)

# ---------------------------------------------------------------- shapefile (.shp + .dbf) reader
def read_shp(path):
    """Return list of shapes; each shape = list of parts (Nx2 arrays). Points -> one 1x2 part."""
    with open(path, 'rb') as f: b = f.read()
    shapes, i = [], 100
    while i < len(b):
        clen = struct.unpack('>i', b[i+4:i+8])[0]*2; rec = b[i+8:i+8+clen]; i += 8 + clen
        t = struct.unpack('<i', rec[:4])[0]
        if t == 0: shapes.append([]); continue
        if t in (1, 11, 21):
            shapes.append([np.array([struct.unpack('<2d', rec[4:20])])]); continue
        nparts, npts = struct.unpack('<2i', rec[36:44])
        parts = list(struct.unpack(f'<{nparts}i', rec[44:44+4*nparts])) + [npts]
        pts = np.frombuffer(rec[44+4*nparts:44+4*nparts+16*npts], dtype='<f8').reshape(-1, 2)
        shapes.append([pts[parts[k]:parts[k+1]] for k in range(nparts)])
    return shapes

def read_dbf(path, enc='utf-8'):
    with open(path, 'rb') as f: b = f.read()
    n, hl, rl = struct.unpack('<IHH', b[4:12]); fields, p = [], 32
    while b[p] != 0x0D:
        name = b[p:p+11].split(b'\x00')[0].decode('latin1'); fields.append((name, b[p+16])); p += 32
    rows = []
    for r in range(n):
        rec = b[hl + r*rl + 1: hl + (r+1)*rl]; o, row = 0, {}
        for name, ln in fields:
            v = rec[o:o+ln]; o += ln
            try: row[name] = v.decode(enc).strip()
            except UnicodeDecodeError: row[name] = v.decode('cp1255', 'replace').strip()
        rows.append(row)
    return rows

# ---------------------------------------------------------------- inverse transverse Mercator (Snyder 1987)
def tm_inverse(E, N, a, f, lon0, lat0, k0, FE, FN):
    e2 = f*(2-f); ep2 = e2/(1-e2)
    def M(phi):
        return a*((1-e2/4-3*e2**2/64-5*e2**3/256)*phi - (3*e2/8+3*e2**2/32+45*e2**3/1024)*np.sin(2*phi)
                  + (15*e2**2/256+45*e2**3/1024)*np.sin(4*phi) - (35*e2**3/3072)*np.sin(6*phi))
    M0 = M(math.radians(lat0)); Mv = M0 + (np.asarray(N, float)-FN)/k0
    mu = Mv/(a*(1-e2/4-3*e2**2/64-5*e2**3/256)); e1 = (1-np.sqrt(1-e2))/(1+np.sqrt(1-e2))
    phi1 = mu + (3*e1/2-27*e1**3/32)*np.sin(2*mu) + (21*e1**2/16-55*e1**4/32)*np.sin(4*mu) \
           + (151*e1**3/96)*np.sin(6*mu) + (1097*e1**4/512)*np.sin(8*mu)
    C1 = ep2*np.cos(phi1)**2; T1 = np.tan(phi1)**2; N1 = a/np.sqrt(1-e2*np.sin(phi1)**2)
    R1 = a*(1-e2)/(1-e2*np.sin(phi1)**2)**1.5; D = (np.asarray(E, float)-FE)/(N1*k0)
    lat = phi1 - (N1*np.tan(phi1)/R1)*(D**2/2-(5+3*T1+10*C1-4*C1**2-9*ep2)*D**4/24
          + (61+90*T1+298*C1+45*T1**2-252*ep2-3*C1**2)*D**6/720)
    lon = math.radians(lon0) + (D-(1+2*T1+C1)*D**3/6+(5-2*C1+28*T1-3*C1**2+8*ep2+24*T1**2)*D**5/120)/np.cos(phi1)
    return np.degrees(lon), np.degrees(lat)

def utm36(xy):
    return np.c_[tm_inverse(xy[:, 0], xy[:, 1], 6378137.0, 1/298.257223563, 33, 0, 0.9996, 500000, 0)]

def itm(xy):
    return np.c_[tm_inverse(xy[:, 0], xy[:, 1], 6378137.0, 1/298.257222101, 35.2045169444, 31.7343936111,
                            1.0000067, 219529.584, 626907.39)]

def load_layer(rel, proj=None):
    p = f'{DATA}/shapesAteret/{rel}'
    shp = read_shp(p + '.shp'); rec = read_dbf(p + '.dbf')
    if proj: shp = [[proj(part) for part in s] for s in shp]
    return shp, rec

def land_polys(bbox=(30.5, 37, 30, 36.5)):
    shp = read_shp(f'{DATA}/shapesAteret/ne_10m_land.shp'); out = []
    for s in shp:
        for part in s:
            if (part[:, 0].max() > bbox[0] and part[:, 0].min() < bbox[1] and
                    part[:, 1].max() > bbox[2] and part[:, 1].min() < bbox[3]):
                out.append(part)
    return out

# ---------------------------------------------------------------- vector icons (white glyph on coloured disc)
from matplotlib.path import Path as _P
from matplotlib.patches import PathPatch as _PP, Circle as _Ci, Arc as _Arc, Ellipse as _El
import matplotlib.pyplot as _plt

def _bolt(ia):
    ia.add_patch(_plt.Polygon([(0.12, 0.62), (-0.30, -0.04), (-0.03, -0.04), (-0.12, -0.62), (0.30, 0.06), (0.03, 0.06)], fc='w', ec='none'))
def _anchor(ia, lw=0.9):
    k = dict(color='w', lw=lw, solid_capstyle='round')
    ia.add_patch(_Ci((0, 0.46), 0.11, fc='none', ec='w', lw=lw))
    ia.plot([0, 0], [0.35, -0.55], **k); ia.plot([-0.26, 0.26], [0.22, 0.22], **k)
    ia.add_patch(_Arc((0, -0.12), 0.84, 0.84, theta1=200, theta2=340, ec='w', lw=lw))
    for sx in (-1, 1):
        x0, y0 = sx*0.395, -0.26
        ia.plot([x0, x0 + sx*0.10], [y0, y0 + 0.07], **k); ia.plot([x0, x0 - sx*0.02], [y0, y0 + 0.13], **k)
def _drop(ia, c='#0072B2'):
    v = [(0, 0.66), (0.14, 0.42), (0.40, 0.14), (0.40, -0.12), (0.40, -0.42), (0.20, -0.58), (0, -0.58),
         (-0.20, -0.58), (-0.40, -0.42), (-0.40, -0.12), (-0.40, 0.14), (-0.14, 0.42), (0, 0.66), (0, 0.66)]
    ia.add_patch(_PP(_P(v, [_P.MOVETO] + [_P.CURVE4]*12 + [_P.CLOSEPOLY]), fc='w', ec='none'))
    ia.plot([-0.22, -0.08, 0.08, 0.22], [-0.20, -0.12, -0.24, -0.16], color=c, lw=0.6)
def _fish(ia):
    ia.add_patch(_El((-0.08, 0.0), 0.95, 0.52, fc='w', ec='none'))
    ia.add_patch(_plt.Polygon([(0.33, 0.0), (0.66, 0.28), (0.66, -0.28)], fc='w', ec='none'))
    ia.add_patch(_Ci((-0.33, 0.06), 0.05, fc='#009E73', ec='none'))
ICONS = {'Power plants': _bolt, 'Ports': _anchor, 'Desalination plants': _drop, 'MPAs': _fish}

def add_icon(fig, x, y, kind, d_mm=4.6, fig_w_mm=180, fig_h_mm=100):
    """Circular icon centred at figure-fraction (x, y)."""
    w, h = d_mm/fig_w_mm, d_mm/fig_h_mm
    ia = fig.add_axes([x - w/2, y - h/2, w, h]); ia.set_xlim(-1, 1); ia.set_ylim(-1, 1); ia.axis('off')
    ia.add_patch(_Ci((0, 0), 0.98, fc=ASSET_C[kind], ec='none')); ICONS[kind](ia)
    return ia

# --- submission revision 12 Dec 2026: minimum font size 6 pt (Nature: 5-7 pt) ---
from matplotlib.font_manager import FontProperties as _FP
_orig_set_size = _FP.set_size
def _set_size_min(self, size):
    _orig_set_size(self, size)
    import os as _os
    _mn=float(_os.environ.get('MINFONT','6'))
    if self._size < _mn: self._size = _mn
_FP.set_size = _set_size_min

import os as _os, matplotlib.pyplot as _plt
_FS=float(_os.environ.get('FIGSCALE','1'))
if _FS!=1:
    _orig_fig=_plt.figure
    def _fig(*a, **k):
        if 'figsize' in k: k['figsize']=(k['figsize'][0]*_FS, k['figsize'][1]*_FS)
        return _orig_fig(*a, **k)
    _plt.figure=_fig
    import matplotlib.figure as _mf
