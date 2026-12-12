"""Catalogue pictures for the Research page (assets/research/works/<name>.webp and <name>-dark.webp).

Every picture is drawn the same way: a 4:3 canvas in the page's own color (no card), the subject filling the same
large box, one size of label type, and no white boxes. Each is drawn twice, for the light and the dark page.
Sources:
  robot retrieval frames  lab robot (language-guided retrieval study)
  neutral sentiment       the four neutral subtypes of the lab's hierarchical neutral supervision study (Fig. 1b)
  ultrasound deferral     the four categories of the lab's DVT compression ultrasound dataset (823 videos)
  ocular deferral         B-scan views and held-out operating point of the lab's selective prelabeling study
  retinal grading         skimage.data.retina (CC0)
  retinal layers          NR206 (He et al. 2023), healthy eye, annotated layer boundaries
  indoor SLAM             TurtleBot4 online Gaussian-splatting map
  patch selection         TCGA-BRCA slide and the patches the lab's model pooled (efficient WSI classification, Fig. 5)
  distribution shift      ViT-B/16 features + logistic regression on degraded digits (sources/shift_eval_digits.py)
  endoscope frames        EndoSLAM (MIT licence); the camera path drawn over them illustrates the task
  pose                    sit-to-stand schematic (rehabilitation), knee angle computed from the drawn poses
Diagrams (brain connectivity network, sit-to-stand, distillation, test-time adaptation) illustrate the work.
Run from the repository root:  python3 _build/figures/make_works.py
"""
import os, sys, json, io
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import make_figures as mf
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch, Polygon
from matplotlib.colors import LinearSegmentedColormap, to_rgb

OUT = os.path.join(ROOT, 'assets', 'research', 'works'); os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(HERE, 'sources')
THEMES = {
    'light': dict(GROUND='#fdfdfb', INK='#1b1a17', GREY='#6a665e', MID='#a7a39b', RULE='#e2dfd8', TRACK='#ebe8e2',
                  NAVY='#1b2a44', GREEN='#3e6a5a', AMBER='#ee9a45', SUFFIX=''),
    'dark':  dict(GROUND='#141312', INK='#ebe7df', GREY='#a19b90', MID='#6f6a62', RULE='#36322d', TRACK='#2a2724',
                  NAVY='#a9b8d3', GREEN='#8fbca8', AMBER='#f0a65a', SUFFIX='-dark'),
}
LAB = 14.5                         # one label size everywhere (pt; about 13.5 px on the page)
CX, CY = 60, 46                    # centre of the subject; subjects fill about 112 x 82 of the 120 x 90 canvas


def use(theme):
    globals().update(THEMES[theme])


def tile():
    fig = plt.figure(figsize=(6, 4.5), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 120); ax.set_ylim(0, 90); ax.axis('off')
    fig.patch.set_facecolor(GROUND); ax.set_facecolor(GROUND)
    return fig, ax


def show(ax, a, x, y, w, h, z=2, interp='lanczos'):
    kw = dict(cmap='gray', vmin=0, vmax=1) if np.ndim(a) == 2 else {}
    ax.imshow(a, extent=(x, x + w, y, y + h), aspect='auto', zorder=z, interpolation=interp, **kw)


def text(ax, x, y, s, color=None, ha='center', va='top', size=LAB, **kw):
    return ax.text(x, y, s, fontsize=size, color=color or GREY, ha=ha, va=va, **kw)


def arrow(ax, p, q, color=None, lw=1.3, ls='-', rad=0.0, head=11):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=head, lw=lw, color=color or MID, linestyle=ls,
                                 connectionstyle=f'arc3,rad={rad}', shrinkA=0, shrinkB=0, zorder=3))


def save(fig, name):
    """The ground is saved transparent, so the page's own colour shows through exactly (lossy WebP shifts a flat
    dark ground by one level, which drew a faint box around each picture on the dark page)."""
    buf = io.BytesIO(); fig.savefig(buf, format='png', dpi=200, facecolor=GROUND); plt.close(fig)
    a = np.asarray(Image.open(buf).convert('RGB'))
    g = np.round(np.array(to_rgb(GROUND)) * 255).astype(np.uint8)
    alpha = np.where((a == g).all(-1), 0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([a, alpha]), 'RGBA').save(os.path.join(OUT, name + SUFFIX + '.webp'), quality=90, alpha_quality=100)
    # a 600-px copy for screens that show the picture at about 400 px (the page picks it with srcset);
    # shrunk opaque, then its ground made transparent the same way, so the mask stays two-valued
    s = np.asarray(Image.fromarray(a).resize((600, 450), Image.LANCZOS))
    m = np.where((s == g).all(-1), 0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([s, m]), 'RGBA').save(os.path.join(OUT, name + SUFFIX + '-600.webp'), quality=90, alpha_quality=100)


def rgb(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(float) / 255


def ground_rgb():
    return np.array(to_rgb(GROUND))


# ───────────── I. Multimodal perception and decision ─────────────
def retrieval():
    fig, ax = tile()
    fr = [rgb(os.path.join(SRC, f'retrieval-{k}.png')) for k in range(1, 5)]
    g = 1.8; h = (84 - g) / 2; w = h * 243 / 178
    x0, y0 = CX - (2 * w + g) / 2, CY - (2 * h + g) / 2
    for k, f in enumerate(fr):
        show(ax, f, x0 + (k % 2) * (w + g), y0 + (1 - k // 2) * (h + g), w, h)
    save(fig, 'retrieval')


def neutral():
    """Hierarchical neutral supervision: four kinds of holistic-neutral clip, told apart by the human
    polarities of their text, audio, and vision cues (as in Fig. 1b of the paper). Every row is neutral overall."""
    fig, ax = tile()
    rows = [('Absence', 'all neutral', '0', '0', '0'), ('Localized affect', 'one polarity and neutral', '+', '0', '0'),
            ('Cancellation', 'opposing polarities', '+', '\u2212', '0'), ('Suppression', 'one polarity, no neutral', '+', '+', '+')]
    cols = [('Text', 62), ('Audio', 77), ('Vision', 92), ('Overall', 110)]
    top, step, r = 70, 17.5, 4.6
    for nm, x in cols:
        text(ax, x, top + 9.5, nm, color=INK if nm != 'Overall' else GREY, va='center')
    ax.plot([101, 101], [top - 3 * step - 7, top + 6], color=RULE, lw=1.0)
    for k, (nm, ds, *v) in enumerate(rows):
        y = top - k * step
        text(ax, 4, y + 2.9, nm, color=INK, ha='left', va='center')
        text(ax, 4, y - 3.1, ds, ha='left', va='center')
        for (cn, x), val in zip(cols, v + ['0']):
            if val == '0':
                fc, ec, tc = TRACK, TRACK, GREY
            else:
                fc, ec, tc = GROUND, GREEN if val == '+' else AMBER, GREEN if val == '+' else AMBER   # positive green, negative orange
            ax.add_patch(plt.Circle((x, y), r, fc=fc, ec=ec, lw=1.3, zorder=3))
            ax.text(x, y - .3, val, fontsize=LAB, color=tc, ha='center', va='center', zorder=4)
    save(fig, 'neutral-sentiment')


def deferral(name, draw_images, outcome):
    """Shared layout: the examination on the left, a hairline, and what selective prediction does with it on the right."""
    fig, ax = tile()
    draw_images(ax)                                                 # images in x 3 .. 55, centred on CY
    ax.plot([61, 61], [CY - 27, CY + 27], color=RULE, lw=1.0)
    outcome(ax, 67)
    save(fig, name)


def ranked(ax, x0):
    """Selective prediction on ultrasound video (Fig. 1): predictions ranked by selection score; the most
    reliable are accepted, the rest deferred for review. Shapes are predicted classes; a cross marks an error."""
    x1 = 117; n = 8; step = (x1 - x0) / n
    kinds = ['o', 's', 'o', 'o', 's', 'o', 's', 'o']; err = [False, False, False, True, False, False, True, False]
    cut = 5; y = CY - 1
    for k in range(n):
        x = x0 + step * (k + .5); acc = k < cut
        col = (GREEN if kinds[k] == 'o' else NAVY) if acc else MID
        ax.plot([x], [y], kinds[k], ms=11 if kinds[k] == 'o' else 10, mfc=GROUND if not acc else col, mec=col, mew=1.4, zorder=3)
        if err[k]:
            ax.plot([x], [y + 8], 'x', ms=7.5, mec=INK if acc else MID, mew=1.4, zorder=3)
    xc = x0 + step * cut
    ax.plot([x0, xc - 1.2], [y + 15] * 2, color=GREEN, lw=1.4); ax.plot([xc + 1.2, x1], [y + 15] * 2, color=MID, lw=1.4)
    text(ax, (x0 + xc) / 2, y + 17, 'Accept', color=GREEN, va='bottom')
    text(ax, (xc + x1) / 2, y + 17, 'Review', color=INK, va='bottom')
    ax.plot([xc, xc], [y - 7, y + 12], color=INK, lw=1.0, zorder=2)
    text(ax, (x0 + x1) / 2, y - 11, 'ranked by selection score')
    text(ax, (x0 + x1) / 2, y - 16.5, '\u00d7 error')


def operating(ax, x0):
    """Held-out operating points of the selective prelabeling rule: share of examinations pre-labeled
    (coverage) and accepted errors, for the conservative and the balanced rule."""
    x1 = 117; w = x1 - x0
    rows = [('Conservative', .583, '1 error in 70'), ('Balanced', .808, '5 errors in 97')]
    for k, (nm, cov, er) in enumerate(rows):
        y = CY + 16 - k * 28
        text(ax, x0, y + 1, nm, color=INK, ha='left', va='bottom')
        text(ax, x1, y + 1, f'{cov * 100:.0f}%', color=GREEN, ha='right', va='bottom')
        ax.add_patch(Rectangle((x0, y - 2.4), w, 2.4, fc=TRACK, ec='none', zorder=2))
        ax.add_patch(Rectangle((x0, y - 2.4), w * cov, 2.4, fc=GREEN, ec='none', zorder=3))
        text(ax, x0, y - 4.6, f'pre-labeled \u00b7 {er}', ha='left')


def scan_square(a, dark=40 / 255):
    """An ultrasound frame cut to its scan: drop the dark padding columns and rows (and 1-px edge lines) the export
    left around it, then take the centred square, so every frame meets its neighbours with a clean edge."""
    g = a.mean(axis=2) if a.ndim == 3 else a
    cols = np.where(g.mean(0) >= dark)[0]; rows = np.where(g.mean(1) >= dark)[0]
    a = a[rows[0] + 1:rows[-1], cols[0] + 1:cols[-1]]
    h, w = a.shape[:2]; m = min(h, w)
    return a[(h - m) // 2:(h - m) // 2 + m, (w - m) // 2:(w - m) // 2 + m]


def ultrasound(ax):
    """The four video categories of the lab's DVT compression ultrasound dataset (823 videos)."""
    cl = [('clot', 'Clot'), ('suboptimal', 'Suboptimal'), ('good', 'Good'), ('incompressible', 'Incompressible')]
    s_, g, lab = 24.5, 3.0, 6.6; x0 = 3; ytop = CY + (2 * (s_ + lab) + g) / 2
    for k, (f, nm) in enumerate(cl):
        x = x0 + (k % 2) * (s_ + g); y = ytop - (k // 2) * (s_ + lab + g) - s_
        show(ax, scan_square(rgb(os.path.join(SRC, f'dvt-{f}.png'))), x, y, s_, s_)
        text(ax, x + s_ / 2, y - 1.2, nm)


def bscan(ax):
    """Multi-view ocular B-scan examination (the lab's selective prelabeling study): views of one eye."""
    fr = [rgb(os.path.join(SRC, f'bscan-view-{k}.png'))[2:-2, 2:-2] for k in range(1, 6)]   # without the crops' frame line
    s_, g = 16, 2.0; x0 = 3
    pos = [(0, 1), (1, 1), (2, 1), (0.5, 0), (1.5, 0)]
    y0 = CY - s_ - g / 2 + 3
    for f, (i, j) in zip(fr, pos):
        show(ax, f, x0 + i * (s_ + g), y0 + j * (s_ + g), s_, s_)
    text(ax, x0 + 1.5 * s_ + g, y0 - 1.2, 'one eye, several views')


# ───────────── II. Visual representation and 3D understanding ─────────────
def retinal_grading():
    """Diabetic retinopathy grading: the five ICDR grades; the photograph (CC0, Haggstrom) is of a normal eye, so its
    grade, None, is marked."""
    fig, ax = tile()
    d = 64; fy = 23
    show(ax, mf.real_fundus(800), CX - d / 2, fy, d, d)
    names = ['None', 'Mild', 'Moderate', 'Severe', 'PDR']
    shades = ['#e4e6ea', '#c9d0da', '#97a4b8', '#58698a', '#1b2a44'] if SUFFIX == '' else ['#3a3d43', '#56606f', '#7c8aa1', '#a8b6cd', '#d6dfee']
    x0, x1, y = 8, 112, 14.5; sw = (x1 - x0) / 5
    for k, (c, nm) in enumerate(zip(shades, names)):
        ax.add_patch(Rectangle((x0 + k * sw + .3, y), sw - .6, 3.4, fc=c, ec='none'))
        text(ax, x0 + (k + .5) * sw, y - 1.4, nm, color=INK if k == 0 else None)
    # this photograph is of a normal eye: its grade is None, marked on the scale
    ax.plot([x0 + .5 * sw], [y + 5.4], marker='v', ms=6.5, mfc=INK, mec='none')
    save(fig, 'retinal-grading')


def retinal_layers():
    fig, ax = tile()
    scan = np.asarray(Image.open(os.path.join(SRC, 'nr206-normal129.png')).convert('L')).astype(float)
    lab = np.asarray(Image.open(os.path.join(SRC, 'nr206-normal129-labels.png')).convert('RGB')).astype(int)
    r0, r1, c0 = 60, 330, 120; c1 = c0 + (r1 - r0) * 2
    scan, lab = scan[r0:r1, c0:c1], lab[r0:r1, c0:c1]
    k = 4
    big = np.asarray(Image.fromarray(scan.astype(np.uint8)).resize((scan.shape[1] * k, scan.shape[0] * k), Image.BICUBIC)).astype(float)
    key = lab[..., 0] * 65536 + lab[..., 1] * 256 + lab[..., 2]
    keyb = np.repeat(np.repeat(key, k, 0), k, 1)
    edge = np.zeros(keyb.shape, bool); edge[1:] |= keyb[1:] != keyb[:-1]
    from scipy.ndimage import binary_dilation
    edge = binary_dilation(edge, iterations=2)
    im = np.dstack([big] * 3) / 255
    im[edge] = im[edge] * .05 + np.array([238, 154, 69]) / 255 * .95
    w = 116; h = w / 2
    show(ax, im, CX - w / 2, CY - h / 2, w, h)
    save(fig, 'retinal-layers')


def indoor_slam():
    fig, ax = tile()
    im = rgb(os.path.join(ROOT, 'assets', 'home', 'scene-slam.webp'))
    w = 116; h = w * im.shape[0] / im.shape[1]
    show(ax, im, CX - w / 2, CY - h / 2, w, h)
    save(fig, 'indoor-slam')


def brain():
    """Brain connectivity: brain regions as a graph on an axial slice (left); a graph transformer, in which each region
    is updated from its neighbours in the graph and attends to every other region (right, top; schematic); and the
    subject embedding it learns on ABIDE, control and autism (right, bottom; t-SNE positions read from Fig. 3 of the
    lab's structure-guided transformer study)."""
    fig, ax = tile()
    mni = plt.imread(os.path.join(SRC, 'mni152-axial.png')); g_ = mni if mni.ndim == 2 else mni[..., 0]
    info = json.load(open(os.path.join(SRC, 'mni152-rois.json'))); H_, W_ = info['shape']
    rois = info['rois']; n = len(rois)
    net_col = {'DefaultMode': NAVY, 'Visual': GREEN, 'Auditory': MID, 'FrontoParietal': INK}
    nets = [r['net'] if r['net'] in net_col else 'Other' for r in rois]
    bh = 64.0; bw = bh * W_ / H_; c1 = 26.0; by0 = 48.5 - bh / 2
    tone = .55 if SUFFIX == '' else .38
    show(ax, np.dstack([g_, g_, g_, np.clip((g_ - .04) * 12, 0, 1) * tone]), c1 - bw / 2, by0, bw, bh, z=1)
    P = np.array([(c1 - bw / 2 + (r['i'] + .5) / W_ * bw, by0 + (r['j'] + .5) / H_ * bh) for r in rois])
    edges = set()
    for a_ in range(n):
        if nets[a_] == 'Other': continue
        same = sorted([b_ for b_ in range(n) if b_ != a_ and nets[b_] == nets[a_]], key=lambda b_: np.hypot(*(P[a_] - P[b_])))
        for b_ in same[:2]: edges.add((min(a_, b_), max(a_, b_)))
    for a_, b_ in edges:
        ax.plot(*zip(P[a_], P[b_]), color=net_col.get(nets[a_], MID), lw=1.1, alpha=.9, zorder=2)
    for (x, y), nt in zip(P, nets):
        if nt == 'Other': ax.plot([x], [y], 'o', ms=3.2, mfc=GROUND, mec=MID, mew=.8, zorder=4)
        else: ax.plot([x], [y], 'o', ms=4.6, mfc=net_col[nt], mec=GROUND, mew=.9, zorder=4)
    LY = 12.0                                                         # one baseline for the lower labels
    text(ax, c1, LY, 'brain regions as a graph')
    # graph-transformer attention: grey edges are the graph; the shade of each region is the attention it receives from
    # one region (ringed), strongest within two hops of it in the graph (schematic)
    gx0, gx1, gy0, gy1 = 58.0, 114.0, 59.0, 83.0
    Q = np.array([[.02, .45], [.2, .95], [.22, .08], [.46, .52], [.66, 1.0], [.7, .05], [.86, .62], [1.0, .2]])
    Q = np.c_[gx0 + Q[:, 0] * (gx1 - gx0), gy0 + Q[:, 1] * (gy1 - gy0)]
    E = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5), (4, 6), (5, 6), (6, 7), (5, 7)]
    for a_, b_ in E: ax.plot(*zip(Q[a_], Q[b_]), color=MID, lw=1.0, zorder=2)
    q = 3; att = {1: .95, 2: .8, 4: .85, 5: .7, 0: .42, 6: .38, 7: .14}
    g0, g1 = np.array(to_rgb(GROUND)), np.array(to_rgb(GREEN))
    for k_, (x, y) in enumerate(Q):
        if k_ == q:
            ax.plot([x], [y], 'o', ms=7.0, mfc=NAVY, mec=NAVY, zorder=5)
            ax.plot([x], [y], 'o', ms=12.0, mfc='none', mec=NAVY, mew=.9, zorder=5)
        else:
            ax.plot([x], [y], 'o', ms=8.0, mfc=g0 + att[k_] * (g1 - g0), mec=GREEN, mew=.9, zorder=5)
    text(ax, (gx0 + gx1) / 2, gy0 - 3.4, 'graph-transformer attention')
    # the subject embedding it learns: t-SNE positions from the study, drawn at equal aspect
    T = json.load(open(os.path.join(SRC, 'sgt-tsne.json')))
    allp = np.array(T['control'] + T['autism']); lo, hi = allp.min(0), allp.max(0)
    sh_ = 29.5; sc = sh_ / (hi[1] - lo[1]); sw = (hi[0] - lo[0]) * sc     # top kept clear of the attention caption
    sx0 = (gx0 + gx1) / 2 - sw / 2; sy0 = LY + 5.6
    for key, col in (('control', NAVY if SUFFIX == '' else INK), ('autism', GREEN)):
        A = np.array(T[key])
        ax.plot(sx0 + (A[:, 0] - lo[0]) * sc, sy0 + (A[:, 1] - lo[1]) * sc, 'o', ms=2.3, mfc=col, mec='none', alpha=.9, zorder=3)
    text(ax, sx0 - 1.5, sy0 + sh_ * .9, 'control', color=NAVY if SUFFIX == '' else INK, ha='right', va='center')
    text(ax, sx0 + sw + 1.5, sy0 + sh_ * .08, 'autism', color=GREEN, ha='left', va='center')
    text(ax, (gx0 + gx1) / 2, LY, 'subject embedding (t-SNE)')
    save(fig, 'brain-connectivity')


def endoscope():
    """Endoscope motion (RVO-MIS, MIDL 2026): a frame of SCARED sequence 1 (Fig. 3 of the paper) and the camera
    trajectory over its 197 frames seen from above (x-z plane, equal scale), ground truth and RVO-MIS,
    origin-aligned (positions read from Fig. 6 and lightly smoothed)."""
    fig, ax = tile()
    D = json.load(open(os.path.join(SRC, 'rvomis-seq1.json')))
    fw = 50.0; fh = fw * 0.8; fx0 = 2.0; fy0 = CY - fh / 2 + 6
    show(ax, rgb(os.path.join(SRC, 'scared-seq1.jpg')), fx0, fy0, fw, fh)
    text(ax, fx0 + fw / 2, fy0 - 2.0, 'laparoscopic video (SCARED)')
    ink2 = NAVY if SUFFIX == '' else INK
    Z = {m: np.array(D[m]['z']) for m in ('gt', 'rvo')}; Xm = {m: np.array(D[m]['x']) for m in ('gt', 'rvo')}
    zmin = min(v.min() for v in Z.values()); zmax = max(v.max() for v in Z.values())
    xmin = min(v.min() for v in Xm.values()); xmax = max(v.max() for v in Xm.values())
    px0, px1 = 64.0, 116.0; sc = (px1 - px0) / (zmax - zmin)
    ph = (xmax - xmin) * sc; py0 = fy0 + (fh - ph) / 2 + 3
    U = lambda z: px0 + (z - zmin) * sc; V = lambda x: py0 + (x - xmin) * sc
    ax.plot(U(Z['gt']), V(Xm['gt']), color=ink2, lw=1.2, ls=(0, (3.2, 2.2)), zorder=3)
    ax.plot(U(Z['rvo']), V(Xm['rvo']), color=GREEN, lw=1.9, zorder=4, solid_joinstyle='round', solid_capstyle='round')
    ax.plot([U(0)], [V(0)], 'o', ms=4.2, mfc=GROUND, mec=ink2, mew=1.1, zorder=5)
    text(ax, U(0), V(0) + 2.4, 'start', va='bottom')
    yb = py0 - 5.0
    text(ax, px0, yb, 'z, forward \u2192', ha='left', va='center')
    text(ax, (px0 + px1) / 2, fy0 - 2.0, 'camera trajectory, top view')
    ky = fy0 - 10.5; sw, sg, ig = 4.2, 1.4, 3.0                       # swatch, swatch-to-word, item gap
    items = (('ground truth', ink2, (0, (3.2, 2.2)), 1.2, GREY), ('RVO-MIS', GREEN, '-', 1.9, INK))
    r_ = fig.canvas.get_renderer(); inv = ax.transData.inverted(); ws = []
    for nm, *_ , tc in items:                                         # measure each word in data units
        t_ = text(ax, 0, ky, nm, ha='left', va='center'); bb = t_.get_window_extent(r_)
        ws.append(inv.transform((bb.x1, 0))[0] - inv.transform((bb.x0, 0))[0]); t_.remove()
    total = sum(sw + sg + w_ for w_ in ws) + ig
    x_ = (px0 + px1) / 2 - total / 2
    for (nm, col, ls, lw, tc), w_ in zip(items, ws):
        ax.plot([x_, x_ + sw], [ky, ky], color=col, ls=ls, lw=lw)
        text(ax, x_ + sw + sg, ky, nm, color=tc, ha='left', va='center'); x_ += sw + sg + w_ + ig
    save(fig, 'endoscope-motion')


def rehab():
    """Rehabilitation exercise (lab study, C-MHAD sit-to-stand): illustrative frames of one repetition (Fig. 1;
    faces blurred by the authors, softened here) with the pose estimated on each frame (YOLOv8-pose keypoints, drawn
    here), and what the VLM path does: a temporal head on frozen Qwen3-VL features marks each completed stand; it counts
    75% of 120-s recordings exactly (leave-one-subject-out, 60 recordings)."""
    from PIL import ImageFilter, ImageDraw
    fig, ax = tile()
    K = json.load(open(os.path.join(SRC, 'rehab-sts-pose.json')))
    cx0, cy0, cw, ch = 266, 40, 180, 356
    w, gap = 21.6, 1.2; x0 = (120 - 5 * w - 4 * gap) / 2; h = w * ch / cw; ytop = 78.5
    AMB = AMBER
    limbs = [(5, 6), (5, 7), (7, 9), (6, 8), (8, 10), (5, 11), (6, 12), (11, 12), (11, 13), (13, 15), (12, 14), (14, 16)]
    for k in range(5):
        im = Image.open(os.path.join(SRC, f'rehab-sts-{k + 1}.jpg')).convert('L')
        kp = np.array(K[k]['xy']); cf = np.array(K[k]['conf'])
        shy = (kp[5, 1] + kp[6, 1]) / 2; shx = (kp[5, 0] + kp[6, 0]) / 2
        hb = (int(shx - 48), max(0, int(shy - 84)), int(shx + 48), int(shy + 4))       # the head, already pixelated
        soft = im.filter(ImageFilter.GaussianBlur(10))
        mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).ellipse(hb, fill=255)
        im = Image.composite(soft, im, mask.filter(ImageFilter.GaussianBlur(8)))
        a_ = np.asarray(im.crop((cx0, cy0, cx0 + cw, cy0 + ch))).astype(float) / 255
        a_ = .18 + .72 * a_                                                            # quieter, so the pose reads
        xx = x0 + k * (w + gap); show(ax, np.dstack([a_] * 3), xx, ytop - h, w, h)
        X = lambda p_, xx=xx: (xx + (p_[0] - cx0) / cw * w, ytop - (p_[1] - cy0) / ch * h)
        for i_, j_ in limbs:
            if min(cf[i_], cf[j_]) < .5: continue
            ax.plot(*zip(X(kp[i_]), X(kp[j_])), color=AMB, lw=1.3, solid_capstyle='round', zorder=4)
        for i_ in range(5, 17):
            if cf[i_] >= .5: ax.plot(*X(kp[i_]), 'o', ms=2.6, mfc=AMB, mec='none', zorder=5)
    # under each frame, the repetition count so far: it becomes 1 once the stand is complete
    yc = ytop - h - 4.8
    for k, c in enumerate((0, 0, 0, 0, 1)):
        text(ax, x0 + k * (w + gap) + w / 2, yc, str(c), color=GREEN if c else GREY, va='center')
    yl = yc - 10.0
    ax.plot([x0, x0 + 5.0], [yl, yl], color=AMB, lw=1.6, solid_capstyle='round')
    ax.plot([x0, x0 + 5.0], [yl, yl], 'o', ms=2.6, mfc=AMB, mec='none')
    text(ax, x0 + 8.0, yl, 'skeleton: pose estimation', ha='left', va='center')
    text(ax, x0 + 2.5, yl - 7.0, '1', color=GREEN, va='center')
    text(ax, x0 + 8.0, yl - 7.0, 'count: vision-language model (Qwen3-VL)', ha='left', va='center')
    save(fig, 'rehab-counting')


def wsi_selection():
    """A TCGA-BRCA slide (126,401 x 86,891 px) with the patches the lab's model pooled from it (Fig. 5, Example 2, high
    ambiguity; red to yellow = increasing routing score), and one region magnified four times."""
    fig, ax = tile()
    im = rgb(os.path.join(SRC, 'wsi-pooled-hi.jpg'))
    gr = ground_rgb()
    if SUFFIX == '':                                                # on the light page the glass takes the page colour
        m = np.clip((im.min(axis=2) - .86) / .07, 0, 1)[..., None]; im = im * (1 - m) + gr * m
    H_, W_ = im.shape[:2]
    w = 100; h = w * H_ / W_; x0 = 2; y0 = CY - h / 2 + 2
    show(ax, im, x0, y0, w, h)
    cx, cy, half = 1460, 600, 210                                    # source region, in image pixels
    sub = im[cy - half:cy + half, cx - half:cx + half]
    bx, by = x0 + (cx - half) / W_ * w, y0 + h - (cy + half) / H_ * h; bs = 2 * half / W_ * w
    ax.add_patch(Rectangle((bx, by), bs, bs, fc='none', ec=INK, lw=1.0, zorder=4))
    s_ = 34; ix, iy = 117 - s_, 4
    ax.plot([bx + bs, ix], [by, iy + s_], color=INK, lw=.8, zorder=3)      # region's lower-right corner to the inset's upper-left
    ax.add_patch(Rectangle((ix - .6, iy - .6), s_ + 1.2, s_ + 1.2, fc=GROUND, ec='none', zorder=4))
    show(ax, sub, ix, iy, s_, s_, z=5)
    ax.add_patch(Rectangle((ix, iy), s_, s_, fc='none', ec=INK, lw=1.0, zorder=6))
    text(ax, ix - 1.6, iy + 1.0, '\u00d74', ha='right', va='bottom')
    save(fig, 'wsi-selection')


def distribution_shift():
    """Accuracy and confidence of the same classifier as the digit images degrade (severity 0-5): accuracy falls to
    chance while confidence stays high. Real run, sources/shift_eval_digits.py."""
    fig, ax = tile()
    E = json.load(open(os.path.join(SRC, 'shift-eval-digits.json')))
    T = json.load(open(os.path.join(SRC, 'tsne-digits-shift.json')))
    sev = np.array(E['sev']); acc = np.array(E['acc']); conf = np.array([E['rc'][str(s)]['conf'] for s in sev])
    x0, x1, y0, y1 = 18, 90, 28, 84
    X = lambda v: x0 + v / 5 * (x1 - x0); Y = lambda v: y0 + (v - .2) / .8 * (y1 - y0)
    for gv in (.2, .6, 1.0):
        ax.plot([x0 - 2, x1 + 2], [Y(gv)] * 2, color=RULE, lw=1.0, zorder=1)
        text(ax, x0 - 4, Y(gv), f'{int(gv * 100)}%', ha='right', va='center')
    ax.plot([x0 - 2, x1 + 2], [Y(1 / 3)] * 2, color=MID, lw=1.0, ls=(0, (2, 2.5)), zorder=1)
    ax.plot(X(sev), Y(conf), color=GREEN, lw=2.2, zorder=3); ax.plot(X(sev), Y(conf), 'o', ms=5, color=GREEN, zorder=4)
    ax.plot(X(sev), Y(acc), color=NAVY, lw=2.2, zorder=3); ax.plot(X(sev), Y(acc), 'o', ms=5, color=NAVY, zorder=4)
    text(ax, x1 + 4, Y(conf[-1]), 'confidence', color=GREEN, ha='left', va='center')
    text(ax, x1 + 4, Y(acc[-1]) + 2.6, 'accuracy', color=NAVY, ha='left', va='center')
    text(ax, x1 + 4, Y(1 / 3) - 3.2, 'chance', ha='left', va='center')
    from scipy.ndimage import gaussian_filter
    base = 1 - np.array(T['ex_src']['3']); rr = np.random.default_rng(5); gr = ground_rgb(); ink = np.array(to_rgb(INK))
    for k in range(6):
        b = [0, .4, .7, .9, 1.1, 1.4][k]; a = [1, .85, .7, .55, .45, .35][k]; nz = [0, .04, .08, .12, .16, .2][k]
        dark = np.clip((gaussian_filter(base, b) if b else base) * a + rr.normal(0, nz, base.shape), 0, 1)   # ink amount
        im = gr * (1 - dark[..., None]) + ink * dark[..., None]
        s = 8.2; show(ax, im, X(k) - s / 2, 11.5, s, s, interp='nearest')
    text(ax, (x0 + x1) / 2, 9.4, 'image degradation →')
    save(fig, 'distribution-shift')


def distillation():
    fig, ax = tile()
    amap = LinearSegmentedColormap.from_list('a', [GROUND, NAVY])
    def attn(cx, cy, size, seed):
        r = np.random.default_rng(seed); q = np.linspace(0, 1, 8)
        A = np.exp(-((q[:, None] - q[None, :] - r.uniform(-.3, .3)) / r.uniform(.12, .3)) ** 2) + .15 * r.random((8, 8))
        ax.imshow(A / A.max(), cmap=amap, vmin=0, vmax=1, extent=(cx - size / 2, cx + size / 2, cy - size / 2, cy + size / 2), interpolation='nearest', zorder=3)
        ax.add_patch(Rectangle((cx - size / 2, cy - size / 2), size, size, fc='none', ec=RULE, lw=1.0, zorder=4))
    sz, g = 20, 2.0; tcx, cy = 92, CY - 1
    for k, (dx, dy) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        attn(tcx + dx * (sz + g) / 2, cy + dy * (sz + g) / 2, sz, k + 1)
    scx, ssz = 26, 2 * sz + g                                 # one head drawn as large as the four
    attn(scx, cy, ssz, 9)
    arrow(ax, (tcx - sz - g / 2 - 3.0, cy), (scx + ssz / 2 + 3.0, cy), color=GREY, ls=(0, (3, 2)), head=11)
    text(ax, (tcx - sz + scx + ssz / 2) / 2, cy + 2.2, 'distill', va='bottom')
    top = cy + sz + g / 2 + 2.8
    text(ax, tcx, top, 'Teacher', color=INK, va='bottom'); text(ax, scx, top, 'Student', color=NAVY, va='bottom')
    bot = cy - sz - g / 2 - 2.2
    text(ax, tcx, bot, 'multi-head'); text(ax, scx, bot, 'single-head')
    save(fig, 'distillation')


def tta():
    """Test-time adaptation (FedTTA, SPIE DCS 2026): fog, snow and frost, made with the ImageNet-C corruption code
    (imagecorruptions; fog and snow at severity 3, frost at 1, for display) on an outdoor photograph from scikit-image; below, accuracy on CIFAR-10-C
    fog (severity 5) after 50 communication rounds with 3 clients: FedAvg, and FedTTA before and after its label-free
    adaptation (metrics from github.com/vsi-lab/federated-tta), one line each, bars on a marked 80-90% scale."""
    fig, ax = tile()
    fw, g = 35.6, 2.6; fh = fw * 300 / 496; x0 = (120 - 3 * fw - 2 * g) / 2; ytop = 84.5
    for k, nm in enumerate(('fog', 'snow', 'frost')):
        xx = x0 + k * (fw + g)
        show(ax, rgb(os.path.join(SRC, f'tta-{nm}.jpg')), xx, ytop - fh, fw, fh)
        text(ax, xx + fw / 2, ytop - fh - 1.6, nm)
    D = json.load(open(os.path.join(SRC, 'fedtta-fog.json')))
    rows = [('FedAvg', D['fedavg'][-1], MID), ('FedTTA, before adapting', D['fedtta_before'][-1], MID),
            ('FedTTA, adapted', D['fedtta_after'][-1], GREEN)]
    # one line per method; the bars run on a scale from 80% to 90% (marked below them), not from zero
    x1 = 120 - x0; lo, hi = 80, 90; b0, b1 = 54, 100; bh = 1.9
    B = lambda v: b0 + (v - lo) / (hi - lo) * (b1 - b0)
    text(ax, x0, 42.5, 'accuracy on CIFAR-10-C fog', ha='left', va='bottom')
    for k, (nm, acc, col) in enumerate(rows):
        y = 34 - k * 8.0
        text(ax, x0, y, nm, color=INK if col == GREEN else GREY, ha='left', va='center')
        text(ax, x1, y, f'{acc:.1f}%', color=GREEN if col == GREEN else INK, ha='right', va='center')
        ax.add_patch(Rectangle((b0, y - bh / 2), b1 - b0, bh, fc=TRACK, ec='none', zorder=2))
        ax.add_patch(Rectangle((b0, y - bh / 2), B(acc) - b0, bh, fc=col, ec='none', zorder=3))
    ya = 34 - 2 * 8.0 - 4.2
    for v in (lo, 85, hi):
        ax.plot([B(v)] * 2, [ya + .2, ya + 1.4], color=MID, lw=1.0, zorder=2)
        text(ax, B(v), ya - .6, f'{v}%')
    save(fig, 'test-time-adaptation')


if __name__ == '__main__':
    for old in os.listdir(OUT):
        os.remove(os.path.join(OUT, old))
    for theme in ('light', 'dark'):
        use(theme)
        retrieval(); neutral()
        deferral('deferral-ultrasound', ultrasound, ranked); deferral('deferral-bscan', bscan, operating)
        retinal_grading(); retinal_layers(); indoor_slam(); brain(); endoscope(); rehab()
        wsi_selection(); distribution_shift(); distillation(); tta()
    print('pictures saved to', OUT)
