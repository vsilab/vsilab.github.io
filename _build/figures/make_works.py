"""Catalogue pictures for the Research page (assets/research/works/<name>.webp and <name>-dark.webp).

Every picture is drawn the same way: a 4:3 canvas in the page's own colour (no card), the subject filling the same
large box, one size of label type, and no white boxes. Each is drawn twice, for the light and the dark page.
Sources:
  robot retrieval frames  lab robot (language-guided retrieval study)
  neutral sentiment       the lab's hierarchical neutral supervision study (CH-SIMS clips, Fig. 1 of the paper)
  ultrasound deferral     the four categories of the lab's DVT compression ultrasound dataset (823 videos)
  ocular deferral         B-scan views and held-out operating point of the lab's selective prelabeling study
  retinal grading         skimage.data.retina (CC0)
  retinal layers          NR206 (He et al. 2023), healthy eye, annotated layer boundaries
  indoor SLAM             TurtleBot4 online Gaussian-splatting map
  patch selection         TCGA-BRCA slide and the patches the lab's model pooled (efficient WSI classification, Fig. 5)
  distribution shift      ViT-B/16 features + logistic regression on degraded digits (sources/shift_eval_digits.py)
Diagrams (brain connectivity, endoscope motion, pose, distillation, test-time adaptation) illustrate the work.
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
    """Hierarchical neutral supervision: four holistic-neutral CH-SIMS clips whose text, audio, and vision
    polarities differ; the subtype is derived from human unimodal annotations."""
    fig, ax = tile()
    cells = [('absence', 'Absence', '0', '0', '0'), ('localized', 'Localized affect', '0', '0', '\u2212'),
             ('cancellation', 'Cancellation', '\u2212', '+', '0'), ('suppression', 'Suppression', '+', '+', '+')]
    w, g = 50.5, 3.0; h = w / 1.6; rowh = h + 10.0
    x0 = CX - (2 * w + g) / 2; ytop = 87.0
    for k, (f, nm, t, a_, v) in enumerate(cells):
        x = x0 + (k % 2) * (w + g); y = ytop - (k // 2) * (rowh + 1.5) - h
        show(ax, rgb(os.path.join(SRC, f'neutral-{f}.jpg')), x, y, w, h)
        text(ax, x, y - 1.4, nm, color=INK, ha='left')
        sx = x + w
        for j, (m, val) in enumerate(reversed((('T', t), ('A', a_), ('V', v)))):
            col = GREEN if val == '+' else NAVY if val == '\u2212' else GREY
            ax.text(sx - j * 7.2, y - 1.4, f'{m}{val}', fontsize=LAB, color=col, ha='right', va='top')
    save(fig, 'neutral-sentiment')


def deferral(name, draw_images, share=None):
    """Shared layout: the examination, the model, and the two routes its prediction can take."""
    fig, ax = tile()
    right_edge = draw_images(ax)
    mx0, mw, mh = right_edge + 6, 17, 10
    arrow(ax, (right_edge + 1.2, CY), (mx0 - 1.0, CY), head=10, lw=1.1)
    ax.add_patch(FancyBboxPatch((mx0, CY - mh / 2), mw, mh, boxstyle='round,pad=0,rounding_size=1.4', fc=GROUND, ec=INK, lw=1.0, zorder=3))
    text(ax, mx0 + mw / 2, CY, 'Model', color=INK, va='center')
    bx = mx0 + mw + 9; bh = 16
    routes = ((CY + 6, 'Pre-label', 'if confident', GREEN), (CY - 6 - bh, 'Review', 'if uncertain', INK))
    if share:
        routes = ((CY + 6, f'Pre-label  {share[0]}', 'if confident', GREEN), (CY - 6 - bh, f'Review  {share[1]}', 'if uncertain', INK))
    for y, title, sub, col in routes:
        ax.add_patch(Rectangle((bx, y), 1.1, bh, fc=col, ec='none', zorder=3))
        text(ax, bx + 4, y + bh - 1.4, title, color=col, ha='left')
        text(ax, bx + 4, y + bh - 8.6, sub, ha='left')
        ax.plot([mx0 + mw, mx0 + mw + 4.5, mx0 + mw + 4.5, bx - 1.5], [CY, CY, y + bh / 2, y + bh / 2], color=MID, lw=1.1, zorder=1)
    save(fig, name)


def ultrasound(ax):
    """The four video categories of the lab's DVT compression ultrasound dataset (823 videos)."""
    cl = [('clot', 'Clot'), ('suboptimal', 'Suboptimal'), ('good', 'Good'), ('incompressible', 'Incompressible')]
    s_, g = 27, 2.4; x0 = 2; ytop = CY + (2 * (s_ + 6.4) + g) / 2
    for k, (f, nm) in enumerate(cl):
        x = x0 + (k % 2) * (s_ + g); y = ytop - (k // 2) * (s_ + 6.4 + g) - s_
        show(ax, rgb(os.path.join(SRC, f'dvt-{f}.png')), x, y, s_, s_)
        text(ax, x + s_ / 2, y - 1.0, nm, size=LAB - 1.5)
    return x0 + 2 * s_ + g


def bscan(ax):
    """Multi-view ocular B-scan examination (the lab's selective prelabeling study): views of one eye."""
    fr = [rgb(os.path.join(SRC, f'bscan-view-{k}.png')) for k in range(1, 6)]
    s_, g = 17.4, 1.6; x0 = 3
    pos = [(0, 1), (1, 1), (2, 1), (0.5, 0), (1.5, 0)]
    y0 = CY - s_ - g / 2
    for f, (i, j) in zip(fr, pos):
        show(ax, f, x0 + i * (s_ + g), y0 + j * (s_ + g), s_, s_)
    return x0 + 3 * s_ + 2 * g


# ───────────── II. Image, video and 3D scene understanding ─────────────
def retinal_grading():
    fig, ax = tile()
    d = 64; fy = 23
    show(ax, mf.real_fundus(800), CX - d / 2, fy, d, d)
    names = ['None', 'Mild', 'Moderate', 'Severe', 'PDR']
    shades = ['#e4e6ea', '#c9d0da', '#97a4b8', '#58698a', '#1b2a44']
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
    fig, ax = tile()
    mni = plt.imread(os.path.join(SRC, 'mni152-axial.png')); g_ = mni if mni.ndim == 2 else mni[..., 0]
    info = json.load(open(os.path.join(SRC, 'mni152-rois.json'))); H_, W_ = info['shape']
    bh = 80.0; bw = bh * W_ / H_; ms = 30.0; gap = 14.0
    bx0 = CX - (bw + gap + ms) / 2; by0 = CY - bh / 2
    tone = .55 if SUFFIX == '' else .38
    show(ax, np.dstack([g_, g_, g_, np.clip((g_ - .04) * 12, 0, 1) * tone]), bx0, by0, bw, bh, z=1)
    net_col = {'DefaultMode': NAVY, 'Visual': GREEN, 'Auditory': MID, 'FrontoParietal': INK}
    rois = info['rois']; n = len(rois)
    P = np.array([(bx0 + (r['i'] + .5) / W_ * bw, by0 + (r['j'] + .5) / H_ * bh) for r in rois])
    nets = [r['net'] if r['net'] in net_col else 'Other' for r in rois]
    edges = set()
    for a in range(n):
        same = sorted([b for b in range(n) if b != a and nets[b] == nets[a]], key=lambda b: np.hypot(*(P[a] - P[b])))
        for b in same[:2]: edges.add((min(a, b), max(a, b)))
    for a, b in edges:
        ax.plot(*zip(P[a], P[b]), color=net_col.get(nets[a], MID), lw=1.4, alpha=.9, zorder=2)
    for (x, y), nt in zip(P, nets):
        ax.plot([x], [y], 'o', ms=6.2, mfc=net_col.get(nt, MID), mec=GROUND, mew=1.0, zorder=4)
    order = ['DefaultMode', 'FrontoParietal', 'Auditory', 'Visual', 'Other']
    rng = np.random.default_rng(11)
    lab = np.array(sorted(range(n), key=lambda q: order.index(nets[q]))); gg = np.array([order.index(nets[q]) for q in lab])
    C = np.where(gg[:, None] == gg[None, :], .6, .05) + rng.normal(0, .14, (n, n)); C = (C + C.T) / 2; np.fill_diagonal(C, 1)
    div = LinearSegmentedColormap.from_list('d', [GREEN, GROUND, NAVY])
    mx0 = bx0 + bw + gap
    ax.imshow(np.clip(C, -1, 1), cmap=div, vmin=-1, vmax=1, extent=(mx0, mx0 + ms, CY - ms / 2, CY + ms / 2), interpolation='nearest', zorder=3)
    arrow(ax, (bx0 + bw + 2.5, CY), (mx0 - 2.5, CY), head=10, lw=1.1)
    save(fig, 'brain-connectivity')


def endoscope():
    fig, ax = tile()
    t = np.linspace(0, 1, 400); px = 6 + 108 * t; py = CY + 6 + 16 * np.sin(2 * np.pi * t * 1.1) + 5 * t
    ax.plot(px, py - 3.0 + 3.2 * np.sin(8 * t + .4), color=MID, lw=1.6, ls=(0, (4, 3)))
    ax.plot(px, py, color=NAVY, lw=2.4)
    for k in np.linspace(18, 382, 4).astype(int):
        a = np.arctan2(py[k + 4] - py[k - 4], px[k + 4] - px[k - 4]); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        ax.add_patch(Polygon(np.array([[0, 0], [8.4, 4.4], [8.4, -4.4]]) @ R.T + [px[k], py[k]], closed=True, fc=GROUND, ec=NAVY, lw=1.4, zorder=4))
    y = 9
    ax.plot([30, 39], [y, y], color=NAVY, lw=2.4); text(ax, 41, y, 'Estimated', color=INK, ha='left', va='center')
    ax.plot([66, 75], [y, y], color=MID, lw=1.6, ls=(0, (4, 3))); text(ax, 77, y, 'Reference', color=INK, ha='left', va='center')
    save(fig, 'endoscope-motion')


def pose():
    fig, ax = tile()
    def skeleton(ph):
        sw = np.sin(ph); hip = np.array([0., 0.]); neck = np.array([.4, 6.2]); head = neck + [.5, 2.0]
        sl, sr = neck + [-1.0, -.3], neck + [1.0, -.3]; hl, hr = hip + [-.8, 0], hip + [.8, 0]
        el, er = sl + [-1.2 * sw, -2.6], sr + [1.2 * sw, -2.6]; wl, wr = el + [-.6 * sw + .6, -2.2], er + [.6 * sw + .6, -2.2]
        kl, kr = hl + [1.6 * sw, -3.4], hr + [-1.6 * sw, -3.4]; al, ar = kl + [.6 * sw - .3, -3.6], kr + [-.6 * sw - .3, -3.6]
        return dict(head=head, neck=neck, sl=sl, sr=sr, el=el, er=er, wl=wl, wr=wr, hip=hip, hl=hl, hr=hr, kl=kl, kr=kr, al=al, ar=ar)
    bones = [('head', 'neck', INK), ('neck', 'hip', INK), ('neck', 'sl', GREEN), ('sl', 'el', GREEN), ('el', 'wl', GREEN),
             ('neck', 'sr', NAVY), ('sr', 'er', NAVY), ('er', 'wr', NAVY), ('hip', 'hl', GREEN), ('hl', 'kl', GREEN), ('kl', 'al', GREEN),
             ('hip', 'hr', NAVY), ('hr', 'kr', NAVY), ('kr', 'ar', NAVY)]
    sc = 4.1; step = 36
    for k, ph in enumerate(np.linspace(-1, 1, 3)):
        cx = CX + (k - 1) * step
        P = {kk: v * sc for kk, v in skeleton(ph).items()}; off = np.array([cx - .5, CY + 8])
        for a, b, c in bones:
            p, q = P[a] + off, P[b] + off; ax.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=2.4, solid_capstyle='round', zorder=3)
        for v in P.values(): ax.plot(*(v + off), 'o', ms=5.4, mfc=GROUND, mec=INK, mew=1.1, zorder=4)
        ax.plot([cx - 12, cx + 12], [CY - 25.5, CY - 25.5], color=RULE, lw=1.0)
        text(ax, cx, CY - 28, f't{k + 1}')
    save(fig, 'human-pose')


# ───────────── III. Reliable and efficient AI ─────────────
def wsi_selection():
    """A TCGA-BRCA slide (126,401 x 86,891 px) and the patches the lab's model pooled from it (Fig. 5, Example 2, high
    ambiguity); patch colour is the routing score, red to yellow on a square-root scale."""
    fig, ax = tile()
    raw, pooled = rgb(os.path.join(SRC, 'wsi-raw.jpg')), rgb(os.path.join(SRC, 'wsi-pooled.jpg'))
    gr = ground_rgb()
    def on_ground(im):                                               # the slide's glass takes the page colour
        m = np.clip((im.min(axis=2) - .86) / .07, 0, 1)[..., None]
        return im * (1 - m) + gr * m
    raw, pooled = on_ground(raw), on_ground(pooled)
    g = 2; w = (118 - g) / 2; h = w * raw.shape[0] / raw.shape[1]; x0 = CX - 59; y0 = CY - h / 2 + 7
    for k, (im, nm) in enumerate(((raw, '126,401 × 86,891 px'), (pooled, 'Selected patches'))):
        x = x0 + k * (w + g); show(ax, im, x, y0, w, h)
        text(ax, x + w / 2, y0 - 1.2, nm, color=INK if k else GREY)
    gx0, gx1, gy = CX + 4, CX + 34, y0 - 13.4
    ax.imshow(np.linspace(0, 1, 256)[None, :], cmap=LinearSegmentedColormap.from_list('r', ['#e8261d', '#ff9a00', '#fff200']),
              aspect='auto', extent=(gx0, gx1, gy - 1.0, gy + 1.0), zorder=2)
    text(ax, gx0 - 2, gy, 'routing score', ha='right', va='center')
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
        text(ax, x0 + 1.6, y + 1.4, nm, color='white', ha='left', va='bottom')
    mx0, mw, mh = 51, 24, 14
    arrow(ax, (x0 + fw + 2.2, CY), (mx0 - 1.4, CY), head=11, lw=1.2)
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
        deferral('deferral-ultrasound', ultrasound); deferral('deferral-bscan', bscan, share=('81%', '19%'))
        retinal_grading(); retinal_layers(); indoor_slam(); brain(); endoscope(); pose()
        wsi_selection(); distribution_shift(); distillation(); tta()
    print('pictures saved to', OUT)
