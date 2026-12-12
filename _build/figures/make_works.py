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
                  NAVY='#1b2a44', GREEN='#3e6a5a', SUFFIX=''),
    'dark':  dict(GROUND='#141312', INK='#ebe7df', GREY='#a19b90', MID='#6f6a62', RULE='#36322d', TRACK='#2a2724',
                  NAVY='#a9b8d3', GREEN='#8fbca8', SUFFIX='-dark'),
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
    ax.text(x, y, s, fontsize=size, color=color or GREY, ha=ha, va=va, **kw)


def arrow(ax, p, q, color=None, lw=1.3, ls='-', rad=0.0, head=11):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=head, lw=lw, color=color or MID, linestyle=ls,
                                 connectionstyle=f'arc3,rad={rad}', shrinkA=0, shrinkB=0, zorder=3))


def save(fig, name):
    buf = io.BytesIO(); fig.savefig(buf, format='png', dpi=200, facecolor=GROUND); plt.close(fig)
    Image.open(buf).convert('RGB').save(os.path.join(OUT, name + SUFFIX + '.webp'), quality=90)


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
                fc, ec, tc = GROUND, GREEN if val == '+' else NAVY, GREEN if val == '+' else NAVY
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
    text(ax, (x0 + x1) / 2, y - 11, 'ranked by confidence')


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


def ultrasound(ax):
    """The four video categories of the lab's DVT compression ultrasound dataset (823 videos)."""
    cl = [('clot', 'Clot'), ('suboptimal', 'Suboptimal'), ('good', 'Good'), ('incompressible', 'Incompressible')]
    s_, g, lab = 24.5, 3.0, 6.6; x0 = 3; ytop = CY + (2 * (s_ + lab) + g) / 2
    for k, (f, nm) in enumerate(cl):
        x = x0 + (k % 2) * (s_ + g); y = ytop - (k // 2) * (s_ + lab + g) - s_
        show(ax, rgb(os.path.join(SRC, f'dvt-{f}.png')), x, y, s_, s_)
        text(ax, x + s_ / 2, y - 1.2, nm)


def bscan(ax):
    """Multi-view ocular B-scan examination (the lab's selective prelabeling study): views of one eye."""
    fr = [rgb(os.path.join(SRC, f'bscan-view-{k}.png')) for k in range(1, 6)]
    s_, g = 16, 2.0; x0 = 3
    pos = [(0, 1), (1, 1), (2, 1), (0.5, 0), (1.5, 0)]
    y0 = CY - s_ - g / 2 + 3
    for f, (i, j) in zip(fr, pos):
        show(ax, f, x0 + i * (s_ + g), y0 + j * (s_ + g), s_, s_)
    text(ax, x0 + 1.5 * s_ + g, y0 - 1.2, 'one eye, several views')


# ───────────── II. Visual representation and 3D understanding ─────────────
def retinal_grading():
    fig, ax = tile()
    d = 64; fy = 23
    show(ax, mf.real_fundus(800), CX - d / 2, fy, d, d)
    names = ['None', 'Mild', 'Moderate', 'Severe', 'PDR']
    shades = ['#e4e6ea', '#c9d0da', '#97a4b8', '#58698a', '#1b2a44'] if SUFFIX == '' else ['#3a3d43', '#56606f', '#7c8aa1', '#a8b6cd', '#d6dfee']
    x0, x1, y = 8, 112, 14.5; sw = (x1 - x0) / 5
    for k, (c, nm) in enumerate(zip(shades, names)):
        ax.add_patch(Rectangle((x0 + k * sw + .3, y), sw - .6, 3.4, fc=c, ec='none'))
        text(ax, x0 + (k + .5) * sw, y - 1.4, nm)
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
    """Brain connectivity (ISBI 2025): the same axial slice twice. Left, brain regions as a graph, joined within their
    functional networks. Right, how a graph transformer reads it: attention from one region (posterior cingulate, default
    mode) to every other region, line weight proportional to the attention weight (illustrative values)."""
    fig, ax = tile()
    mni = plt.imread(os.path.join(SRC, 'mni152-axial.png')); g_ = mni if mni.ndim == 2 else mni[..., 0]
    info = json.load(open(os.path.join(SRC, 'mni152-rois.json'))); H_, W_ = info['shape']
    rois = info['rois']; n = len(rois)
    net_col = {'DefaultMode': NAVY, 'Visual': GREEN, 'Auditory': MID, 'FrontoParietal': INK}
    nets = [r['net'] if r['net'] in net_col else 'Other' for r in rois]
    bh = 74.0; bw = bh * W_ / H_; by0 = CY - bh / 2 + 2.5              # the slice has a clear margin, so the two may overlap
    c1, c2 = 31.0, 89.0
    tone = .55 if SUFFIX == '' else .38
    rgba = np.dstack([g_, g_, g_, np.clip((g_ - .04) * 12, 0, 1) * tone])
    def place(bx0):
        show(ax, rgba, bx0, by0, bw, bh, z=1)
        return np.array([(bx0 + (r['i'] + .5) / W_ * bw, by0 + (r['j'] + .5) / H_ * bh) for r in rois])
    # left: the region graph
    P = place(c1 - bw / 2)
    edges = set()
    for a_ in range(n):
        if nets[a_] == 'Other': continue
        same = sorted([b_ for b_ in range(n) if b_ != a_ and nets[b_] == nets[a_]], key=lambda b_: np.hypot(*(P[a_] - P[b_])))
        for b_ in same[:2]: edges.add((min(a_, b_), max(a_, b_)))
    for a_, b_ in edges:
        ax.plot(*zip(P[a_], P[b_]), color=net_col.get(nets[a_], MID), lw=1.1, alpha=.9, zorder=2)
    for (x, y), nt in zip(P, nets):
        if nt == 'Other': ax.plot([x], [y], 'o', ms=3.4, mfc=GROUND, mec=MID, mew=.8, zorder=4)
        else: ax.plot([x], [y], 'o', ms=4.8, mfc=net_col[nt], mec=GROUND, mew=.9, zorder=4)
    # right: attention from one region to all others
    Q = place(c2 - bw / 2)
    mid = [k for k in range(n) if nets[k] == 'DefaultMode']
    q = min(mid, key=lambda k: abs(rois[k]['i'] + .5 - W_ / 2) * 3 + rois[k]['j'])      # posterior midline, default mode
    rng = np.random.default_rng(7)
    score = np.array([(2.0 if nets[k] == nets[q] else 0.0) - np.hypot(*(Q[k] - Q[q])) / 40 + rng.normal(0, .3)
                      for k in range(n)])
    score = 1.5 * score; score[q] = -np.inf; w = np.exp(score - score[np.isfinite(score)].max()); w /= w.sum(); w_ = w / w.max()
    for k in np.argsort(w):
        if k == q or w_[k] < .2: continue
        ax.plot(*zip(Q[q], Q[k]), color=GREEN, lw=.5 + 2.3 * w_[k], alpha=.25 + .75 * w_[k], zorder=2, solid_capstyle='round')
    for k, (x, y) in enumerate(Q):
        if k == q: continue
        ax.plot([x], [y], 'o', ms=3.4 + 2.6 * w_[k] * (w_[k] >= .2), mfc=GREEN if w_[k] >= .2 else GROUND,
                mec=GREEN if w_[k] >= .2 else MID, mew=.8, alpha=1, zorder=4)
    ax.plot(*Q[q], 'o', ms=7.0, mfc=NAVY, mec=GROUND, mew=1.2, zorder=5)
    ax.plot(*Q[q], 'o', ms=11.5, mfc='none', mec=NAVY, mew=.9, zorder=5)
    ly = by0 + bh * .115
    text(ax, c1, ly, 'region graph')
    text(ax, c2, ly, 'graph-transformer attention')
    save(fig, 'brain-connectivity')


def endoscope():
    """Endoscope motion: the first and the last frame of an endoscopic sequence (EndoSLAM, ex-vivo colon, MIT
    licence) and a camera path between them, estimated against a reference (drawn to illustrate)."""
    fig, ax = tile()
    f0, f1 = rgb(os.path.join(SRC, 'endo-first.jpg')), rgb(os.path.join(SRC, 'endo-last.jpg'))
    w = 42; h = w * .75; y = 90 - 4 - h
    show(ax, f0, 3, y, w, h); show(ax, f1, 117 - w, y, w, h)
    text(ax, 3 + w / 2, y - 1.2, 'first frame'); text(ax, 117 - w / 2, y - 1.2, 'last frame')
    t = np.linspace(0, 1, 400); px = 22 + 76 * t; py = 25 + 7 * np.sin(2 * np.pi * t * 1.05) - 2 * t
    ax.plot(px, py - 2.2 + 2.4 * np.sin(8 * t + .4), color=MID, lw=1.5, ls=(0, (4, 3)))
    ax.plot(px, py, color=NAVY, lw=2.2)
    for k in np.linspace(10, 390, 5).astype(int):
        a = np.arctan2(py[min(k + 4, 399)] - py[k - 4], px[min(k + 4, 399)] - px[k - 4]); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        ax.add_patch(Polygon(np.array([[0, 0], [6.4, 3.4], [6.4, -3.4]]) @ R.T + [px[k], py[k]], closed=True, fc=GROUND, ec=NAVY, lw=1.3, zorder=4))
    ax.plot([3 + w / 2, px[0]], [y - 6.5, py[0] + 4], color=RULE, lw=1.0, ls=(0, (2, 2)))
    ax.plot([117 - w / 2, px[-1]], [y - 6.5, py[-1] + 4], color=RULE, lw=1.0, ls=(0, (2, 2)))
    yy = 8
    ax.plot([30, 38], [yy, yy], color=NAVY, lw=2.2); text(ax, 40, yy, 'Estimated', color=INK, ha='left', va='center')
    ax.plot([66, 74], [yy, yy], color=MID, lw=1.5, ls=(0, (4, 3))); text(ax, 76, yy, 'Reference', color=INK, ha='left', va='center')
    save(fig, 'endoscope-motion')


def pose():
    """Sit-to-stand, as used in rehabilitation: a side-view skeleton from seated to standing, and the knee angle it
    gives over the movement (schematic; computed from the drawn poses, not measured)."""
    fig, ax = tile()
    D = np.deg2rad
    keys = np.array([[0, 10, 0, 12], [.38, 22, 6, 48], [.62, 12, 48, 30], [1, 0, 90, 2]])   # t, shank, thigh, trunk (deg)
    def pose_at(t):
        from scipy.interpolate import PchipInterpolator as Pc
        th, al, be = (float(Pc(keys[:, 0], keys[:, j])(t)) for j in (1, 2, 3))
        A = np.array([0., 0.]); K = A + 4.3 * np.array([np.sin(D(th)), np.cos(D(th))])
        Hh = K + 4.5 * np.array([-np.cos(D(al)), np.sin(D(al))])
        S = Hh + 5.6 * np.array([np.sin(D(be)), np.cos(D(be))])
        He = S + 1.5 * np.array([np.sin(D(be)) + .25, np.cos(D(be))])
        E_ = S + 2.4 * np.array([np.sin(D(be + 150)), np.cos(D(be + 150))])
        W = E_ + 2.0 * np.array([np.sin(D(be + 60)), np.cos(D(be + 60))])
        v1, v2 = Hh - K, A - K
        knee = np.degrees(np.arccos(np.dot(v1, v2) / np.linalg.norm(v1) / np.linalg.norm(v2)))
        return dict(A=A, K=K, H=Hh, S=S, He=He, E=E_, W=W), knee
    snaps = [0, .38, .62, 1]; sc = 1.95; gy = 44
    for k, t in enumerate(snaps):
        J, _ = pose_at(t); off = np.array([20 + k * 27, gy])
        Q = {kk: v * sc + off for kk, v in J.items()}
        if k == 0:                                                   # the chair
            sx = Q['H'][0]; sy = Q['H'][1] - .6
            ax.plot([sx - 3, sx + 7.5], [sy, sy], color=MID, lw=1.6, solid_capstyle='butt', zorder=1)
            ax.plot([sx - 3, sx - 3], [gy, sy + 10], color=MID, lw=1.6, zorder=1)
            ax.plot([sx + 7.5, sx + 7.5], [gy, sy], color=MID, lw=1.6, zorder=1)
        for a, b, c in (('A', 'K', GREEN), ('K', 'H', GREEN), ('H', 'S', INK), ('S', 'E', NAVY), ('E', 'W', NAVY)):
            ax.plot(*zip(Q[a], Q[b]), color=c, lw=2.0, solid_capstyle='round', zorder=3)
        ax.add_patch(plt.Circle(tuple(Q['He']), 1.5, fc=GROUND, ec=INK, lw=1.2, zorder=4))
        for kk in ('A', 'K', 'H', 'S', 'E', 'W'):
            ax.plot(*Q[kk], 'o', ms=3.8, mfc=GROUND, mec=INK, mew=.9, zorder=4)
    ax.plot([6, 114], [gy, gy], color=RULE, lw=1.0, zorder=0)
    # knee angle over the movement
    ts = np.linspace(0, 1, 120); kn = np.array([pose_at(t)[1] for t in ts])
    x0, x1, y0, y1 = 20, 101, 8, 32
    X = lambda t: x0 + t * (x1 - x0); Y = lambda a: y0 + (a - 60) / 120 * (y1 - y0)
    for a_ in (90, 180):
        ax.plot([x0, x1], [Y(a_)] * 2, color=RULE, lw=.9, zorder=1)
        text(ax, x0 - 2, Y(a_), f'{a_}\u00b0', ha='right', va='center')
    ax.plot(X(ts), Y(kn), color=NAVY, lw=2.0, zorder=3)
    for k, t in enumerate(snaps):
        ax.plot([X(t)], [Y(pose_at(t)[1])], 'o', ms=4.6, mfc=GROUND, mec=NAVY, mew=1.2, zorder=4)
    text(ax, x1 + 2, Y(kn[-1]), 'knee', color=NAVY, ha='left', va='center')
    save(fig, 'human-pose')


# ───────────── III. Reliable and efficient AI ─────────────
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
    ax.plot([bx + bs, ix + s_], [by, iy + s_], color=INK, lw=.8, zorder=3)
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
    sz, g = 22, 2.0; tcx, cy = 88, CY - 1
    for k, (dx, dy) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        attn(tcx + dx * (sz + g) / 2, cy + dy * (sz + g) / 2, sz, k + 1)
    scx, ssz = 26, 32
    attn(scx, cy, ssz, 9)
    arrow(ax, (tcx - sz - g / 2 - 3.0, cy), (scx + ssz / 2 + 3.0, cy), color=GREY, ls=(0, (3, 2)), head=11)
    text(ax, (tcx - sz + scx + ssz / 2) / 2, cy + 2.2, 'distill', va='bottom')
    top = cy + sz + g / 2 + 2.8
    text(ax, tcx, top, 'Teacher', color=INK, va='bottom'); text(ax, scx, top, 'Student', color=NAVY, va='bottom')
    bot = cy - sz - g / 2 - 2.2
    text(ax, tcx, bot, 'multi-head'); text(ax, scx, bot, 'single-head')
    save(fig, 'distillation')


def tta():
    fig, ax = tile()
    from skimage import data as skdata, transform as sktf
    scene = mf.mute(sktf.resize(skdata.rocket().astype(float)[40:427, 0:640] / 255, (312, 408), anti_aliasing=True))
    rng = np.random.default_rng(3)
    def fog(im): return im * .45 + .55 * np.array([.84, .85, .87])
    def rain(im):
        im = im * .62 + .38 * np.array([.55, .58, .62]); out = im.copy(); h, w = im.shape[:2]
        for _ in range(520):
            y, x = rng.integers(0, h - 16), rng.integers(0, w - 7)
            for t in range(15): out[y + t, min(w - 1, x + t // 3)] = out[y + t, min(w - 1, x + t // 3)] * .4 + .6
        return out
    fw, fh, g = 34, 26, 2.4; x0 = 3
    for k, (nm, im) in enumerate((('Clear', scene), ('Fog', fog(scene)), ('Rain', rain(scene)))):
        y = CY + fh / 2 + g - k * (fh + g)
        show(ax, np.clip(im, 0, 1), x0, y, fw, fh)
        text(ax, x0 + fw + 2.0, y + fh / 2, nm, ha='left', va='center')
    mx0, mw, mh = 60, 22, 14
    bx = x0 + fw + 15.5; yt, yb = CY + fh + g, CY - fh - g             # a bracket gathers the three conditions
    ax.plot([bx - 1.6, bx, bx, bx - 1.6], [yt, yt, yb, yb], color=MID, lw=1.1)
    arrow(ax, (bx, CY), (mx0 - 1.4, CY), head=11, lw=1.2)
    ax.add_patch(FancyBboxPatch((mx0, CY - mh / 2), mw, mh, boxstyle='round,pad=0,rounding_size=1.6', fc=GROUND, ec=NAVY, lw=1.2, zorder=3))
    text(ax, mx0 + mw / 2, CY, 'Model', color=NAVY, va='center')
    ax.add_patch(FancyArrowPatch((mx0 + mw - 5, CY + mh / 2 + .5), (mx0 + 5, CY + mh / 2 + .5), connectionstyle='arc3,rad=1.1',
                                 arrowstyle='-|>', mutation_scale=11, lw=1.2, color=NAVY, zorder=3))
    text(ax, mx0 + mw / 2, CY + mh / 2 + 11.5, 'adapt', color=NAVY, va='bottom')
    text(ax, mx0 + mw / 2, CY - mh / 2 - 2.0, 'no labels')
    arrow(ax, (mx0 + mw + 1.4, CY), (mx0 + mw + 9.5, CY), head=11, lw=1.2)
    text(ax, mx0 + mw + 11, CY, 'Predict', color=INK, ha='left', va='center')
    save(fig, 'test-time-adaptation')


if __name__ == '__main__':
    for old in os.listdir(OUT):
        os.remove(os.path.join(OUT, old))
    for theme in ('light', 'dark'):
        use(theme)
        retrieval(); neutral()
        deferral('deferral-ultrasound', ultrasound, ranked); deferral('deferral-bscan', bscan, operating)
        retinal_grading(); retinal_layers(); indoor_slam(); brain(); endoscope(); pose()
        wsi_selection(); distribution_shift(); distillation(); tta()
    print('pictures saved to', OUT)
