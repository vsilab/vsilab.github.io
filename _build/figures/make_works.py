"""Catalogue tiles for the Research page (assets/research/works/*.webp).

Every tile is drawn the same way: one 4:3 canvas, one ground colour, the subject centred in the same box,
and one size of label type. Photographs and numbers come from real sources:
  robot retrieval frames  lab robot (language-guided retrieval study)
  emotion                 FER+ (ONNX Model Zoo, emotion-ferplus-8) run on skimage.data.astronaut (NASA, public domain)
  ultrasound deferral     compression ultrasound frames from the lab's DVT selective-prediction study
  ocular deferral         B-scan views from the lab's selective prelabeling study (800 examinations)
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
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch, Polygon, Circle
from matplotlib.colors import LinearSegmentedColormap

OUT = os.path.join(ROOT, 'assets', 'research', 'works'); os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(HERE, 'sources')
INK, GREY, MID, RULE, LIGHT = mf.INK, mf.GREY, mf.MID, mf.RULE, '#e6e5e0'
NAVY, GREEN = mf.BLUE, mf.AMBER
ORANGE = '#ee9a45'
GROUND = '#f1f0ec'                 # one ground for every tile
LAB = 14                           # one label size for every tile (pt; about 13 px on the page)
NUM = 26                           # numerals in the distribution-shift tile
CX, CY = 60, 46                    # centre of the subject box; the box is about 92 x 56 units of 120 x 90


def tile():
    fig = plt.figure(figsize=(6, 4.5), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 120); ax.set_ylim(0, 90); ax.axis('off')
    fig.patch.set_facecolor(GROUND); ax.set_facecolor(GROUND)
    return fig, ax


def show(ax, a, x, y, w, h, z=2, interp='lanczos'):
    kw = dict(cmap='gray', vmin=0, vmax=1) if np.ndim(a) == 2 else {}
    ax.imshow(a, extent=(x, x + w, y, y + h), aspect='auto', zorder=z, interpolation=interp, **kw)


def text(ax, x, y, s, color=GREY, ha='center', va='top', size=LAB, **kw):
    ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, **kw)


def arrow(ax, p, q, color=MID, lw=1.3, ls='-', rad=0.0, head=11):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=head, lw=lw, color=color, linestyle=ls,
                                 connectionstyle=f'arc3,rad={rad}', shrinkA=0, shrinkB=0, zorder=3))


def save(fig, name):
    buf = io.BytesIO(); fig.savefig(buf, format='png', dpi=200, facecolor=GROUND); plt.close(fig)
    Image.open(buf).convert('RGB').save(os.path.join(OUT, name + '.webp'), quality=90)


def rgb(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(float) / 255


# ───────────── I. Multimodal perception and decision ─────────────
def retrieval():
    fig, ax = tile()
    fr = [rgb(os.path.join(SRC, f'retrieval-{k}.png')) for k in range(1, 5)]
    g, h = 1.6, (56 - 1.6) / 2; w = h * 243 / 178
    x0, y0 = CX - (2 * w + g) / 2, CY - (2 * h + g) / 2
    for k, f in enumerate(fr):
        show(ax, f, x0 + (k % 2) * (w + g), y0 + (1 - k // 2) * (h + g), w, h)
    save(fig, 'retrieval')


def emotion():
    fig, ax = tile()
    d = json.load(open(os.path.join(SRC, 'fer-astronaut.json')))
    from skimage import data
    face = np.asarray(Image.fromarray(data.astronaut()).crop((148, 38, 302, 192))).astype(float) / 255
    s = 50; fx, fy = 13, CY - s / 2
    show(ax, mf.mute(face, keep=.55), fx, fy, s, s)
    p = dict(zip(d['classes'], d['p']))
    rows = [('Happiness', p['happiness']), ('Neutral', p['neutral']), ('Surprise', p['surprise']), ('Sadness', p['sadness'])]
    bx0, bx1 = 72, 108; top = fy + s - 1
    for k, (nm, v) in enumerate(rows):
        y = top - k * 13.2
        text(ax, bx0, y, nm, color=INK, ha='left')
        text(ax, bx1, y, f'{v * 100:.0f}%' if v >= .005 else '<1%', color=INK if v >= .5 else GREY, ha='right')
        ax.add_patch(Rectangle((bx0, y - 7.6), bx1 - bx0, 1.0, fc=LIGHT, ec='none', zorder=2))
        ax.add_patch(Rectangle((bx0, y - 7.6), (bx1 - bx0) * v, 1.0, fc=GREEN, ec='none', zorder=3))
    save(fig, 'emotion')


def deferral(name, draw_images):
    """Shared layout: the examination, the model, and the two routes its prediction can take."""
    fig, ax = tile()
    right_edge = draw_images(ax)                                  # images occupy x 11 .. right_edge, centred on CY
    mx0, mw, mh = 52, 15, 9
    arrow(ax, (right_edge + 1.4, CY), (mx0 - 1.0, CY), head=10, lw=1.1)
    ax.add_patch(FancyBboxPatch((mx0, CY - mh / 2), mw, mh, boxstyle='round,pad=0,rounding_size=1.2', fc='white', ec=INK, lw=1.0, zorder=3))
    text(ax, mx0 + mw / 2, CY, 'Model', color=INK, va='center')
    bx, bw, bh = 76, 33, 15
    for k, (y, title, sub, col) in enumerate(((CY + 4, 'Pre-label', 'if confident', GREEN), (CY - 4 - bh, 'Expert review', 'if uncertain', INK))):
        ax.add_patch(Rectangle((bx, y), bw, bh, fc='white', ec=RULE, lw=1.0, zorder=2))
        ax.add_patch(Rectangle((bx, y), 1.0, bh, fc=col, ec='none', zorder=3))
        text(ax, bx + 4, y + bh - 3.2, title, color=col, ha='left')
        text(ax, bx + 4, y + bh - 8.6, sub, ha='left')
        ax.plot([mx0 + mw, mx0 + mw + 4, mx0 + mw + 4, bx], [CY, CY, y + bh / 2, y + bh / 2], color=MID, lw=1.1, zorder=1)
    save(fig, name)


def ultrasound(ax):
    fr = [rgb(os.path.join(SRC, f'dvt-{k}.png'))[:, 45:340] for k in (3, 2, 1)]
    h = 40; w = h * fr[0].shape[1] / fr[0].shape[0]; x0 = 11; y0 = CY - h / 2 - 2
    for k, f in enumerate(fr):                                     # a clip: frames stacked back to front
        off = (2 - k) * 2.2
        show(ax, f, x0 + off, y0 + off, w, h, z=2 + k)
        ax.add_patch(Rectangle((x0 + off, y0 + off), w, h, fc='none', ec=GROUND, lw=1.2, zorder=2 + k))
    return x0 + w + 4.4


def bscan(ax):
    fr = [rgb(os.path.join(SRC, f'bscan-{k}.png')) for k in range(1, 5)]
    g, s = 1.4, 17.5; x0 = 12; y0 = CY - s - g / 2
    for k, f in enumerate(fr):
        show(ax, f, x0 + (k % 2) * (s + g), y0 + (1 - k // 2) * (s + g), s, s)
    return x0 + 2 * s + g


# ───────────── II. Image, video and 3D scene understanding ─────────────
def retinal_grading():
    fig, ax = tile()
    d = 46; fy = 30
    show(ax, mf.real_fundus(700), CX - d / 2, fy, d, d)
    arrow(ax, (CX, fy - 0.6), (CX, 25.2), head=8, lw=1.0)
    names = ['None', 'Mild', 'Mod.', 'Severe', 'PDR']
    shades = ['#e4e6ea', '#c9d0da', '#97a4b8', '#58698a', NAVY]
    x0, x1, y = 26, 94, 21.2; sw = (x1 - x0) / 5
    for k, (c, nm) in enumerate(zip(shades, names)):
        ax.add_patch(Rectangle((x0 + k * sw + .25, y), sw - .5, 3.2, fc=c, ec='none'))
        text(ax, x0 + (k + .5) * sw, y - 1.4, nm)
    save(fig, 'retinal-grading')


def retinal_layers():
    fig, ax = tile()
    scan = np.asarray(Image.open(os.path.join(SRC, 'nr206-normal129.png')).convert('L')).astype(float)
    lab = np.asarray(Image.open(os.path.join(SRC, 'nr206-normal129-labels.png')).convert('RGB')).astype(int)
    r0, r1, c0 = 70, 300, 145; c1 = c0 + (r1 - r0) * 2
    scan, lab = scan[r0:r1, c0:c1], lab[r0:r1, c0:c1]
    k = 4
    big = np.asarray(Image.fromarray(scan.astype(np.uint8)).resize((scan.shape[1] * k, scan.shape[0] * k), Image.BICUBIC)).astype(float)
    key = lab[..., 0] * 65536 + lab[..., 1] * 256 + lab[..., 2]
    keyb = np.repeat(np.repeat(key, k, 0), k, 1)
    edge = np.zeros(keyb.shape, bool); edge[1:] |= keyb[1:] != keyb[:-1]
    from scipy.ndimage import binary_dilation
    edge = binary_dilation(edge, iterations=2)                       # lines about 1.5 px on the page
    im = np.dstack([big] * 3) / 255
    im[edge] = im[edge] * .05 + np.array([238, 154, 69]) / 255 * .95
    w = 92; h = w / 2
    show(ax, im, CX - w / 2, CY - h / 2, w, h)
    save(fig, 'retinal-layers')


def indoor_slam():
    fig, ax = tile()
    im = rgb(os.path.join(ROOT, 'assets', 'home', 'scene-slam.webp'))
    w = 92; h = w * im.shape[0] / im.shape[1]
    show(ax, im, CX - w / 2, CY - h / 2, w, h)
    save(fig, 'indoor-slam')


def brain():
    fig, ax = tile()
    mni = plt.imread(os.path.join(SRC, 'mni152-axial.png')); g_ = mni if mni.ndim == 2 else mni[..., 0]
    info = json.load(open(os.path.join(SRC, 'mni152-rois.json'))); H_, W_ = info['shape']
    bh = 54.0; bw = bh * W_ / H_; ms = 20.0; gap = 12.0
    bx0 = CX - (bw + gap + ms) / 2; by0 = CY - bh / 2
    show(ax, np.dstack([g_, g_, g_, np.clip((g_ - .04) * 12, 0, 1) * .5]), bx0, by0, bw, bh, z=1)
    net_col = {'DefaultMode': NAVY, 'Visual': GREEN, 'Auditory': '#7a828c', 'FrontoParietal': INK}
    rois = info['rois']; n = len(rois)
    P = np.array([(bx0 + (r['i'] + .5) / W_ * bw, by0 + bh - (r['j'] + .5) / H_ * bh) for r in rois])
    P[:, 1] = by0 + (np.array([r['j'] for r in rois]) + .5) / H_ * bh
    nets = [r['net'] if r['net'] in net_col else 'Other' for r in rois]
    edges = set()
    for a in range(n):
        same = sorted([b for b in range(n) if b != a and nets[b] == nets[a]], key=lambda b: np.hypot(*(P[a] - P[b])))
        for b in same[:2]: edges.add((min(a, b), max(a, b)))
    for a, b in edges:
        ax.plot(*zip(P[a], P[b]), color=net_col.get(nets[a], MID), lw=1.2, alpha=.85, zorder=2)
    for (x, y), nt in zip(P, nets):
        ax.plot([x], [y], 'o', ms=5.2, mfc=net_col.get(nt, MID), mec='white', mew=.8, zorder=4)
    order = ['DefaultMode', 'FrontoParietal', 'Auditory', 'Visual', 'Other']
    rng = np.random.default_rng(11)
    lab = np.array(sorted(range(n), key=lambda q: order.index(nets[q]))); gg = np.array([order.index(nets[q]) for q in lab])
    C = np.where(gg[:, None] == gg[None, :], .6, .05) + rng.normal(0, .14, (n, n)); C = (C + C.T) / 2; np.fill_diagonal(C, 1)
    div = LinearSegmentedColormap.from_list('d', [GREEN, '#dbe7e1', '#ffffff', '#d3d9e3', NAVY])
    mx0 = bx0 + bw + gap
    ax.imshow(np.clip(C, -1, 1), cmap=div, vmin=-1, vmax=1, extent=(mx0, mx0 + ms, CY - ms / 2, CY + ms / 2), interpolation='nearest', zorder=3)
    arrow(ax, (bx0 + bw + 2.0, CY), (mx0 - 2.0, CY), head=9, lw=1.0)
    save(fig, 'brain-connectivity')


def endoscope():
    fig, ax = tile()
    t = np.linspace(0, 1, 400); px = 16 + 88 * t; py = CY + 4 + 11 * np.sin(2 * np.pi * t * 1.1) + 4 * t
    ax.plot(px, py - 2.2 + 2.4 * np.sin(8 * t + .4), color=MID, lw=1.4, ls=(0, (4, 3)))
    ax.plot(px, py, color=NAVY, lw=2.0)
    for k in np.linspace(18, 382, 4).astype(int):
        a = np.arctan2(py[k + 4] - py[k - 4], px[k + 4] - px[k - 4]); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        ax.add_patch(Polygon(np.array([[0, 0], [6.4, 3.4], [6.4, -3.4]]) @ R.T + [px[k], py[k]], closed=True, fc='white', ec=NAVY, lw=1.2, zorder=4))
    y = 20
    ax.plot([33, 41], [y, y], color=NAVY, lw=2.0); text(ax, 43, y, 'Estimated', color=INK, ha='left', va='center')
    ax.plot([66, 74], [y, y], color=MID, lw=1.4, ls=(0, (4, 3))); text(ax, 76, y, 'Reference', color=INK, ha='left', va='center')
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
    fw, fh, g = 21, 50, 4; x0 = CX - (3 * fw + 2 * g) / 2; y0 = CY - fh / 2 + 3
    for k, ph in enumerate(np.linspace(-1, 1, 3)):
        fx = x0 + k * (fw + g)
        ax.add_patch(Rectangle((fx, y0), fw, fh, fc='white', ec='none', zorder=1))
        P = {kk: v * 2.6 for kk, v in skeleton(ph).items()}; off = np.array([fx + fw / 2 - .6, y0 + fh * .47])
        for a, b, c in bones:
            p, q = P[a] + off, P[b] + off; ax.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=2.0, solid_capstyle='round', zorder=3)
        for v in P.values(): ax.plot(*(v + off), 'o', ms=4.4, mfc='white', mec=INK, mew=1.0, zorder=4)
        text(ax, fx + fw / 2, y0 - 1.6, f't{k + 1}')
    save(fig, 'human-pose')


# ───────────── III. Reliable and efficient AI ─────────────
def wsi_selection():
    """A TCGA-BRCA slide (126,401 x 86,891 px) and the patches the lab's model pooled from it (Fig. 5, Example 2, high
    ambiguity); patch colour is the routing score, red to yellow on a square-root scale."""
    fig, ax = tile()
    raw, pooled = rgb(os.path.join(SRC, 'wsi-raw.jpg')), rgb(os.path.join(SRC, 'wsi-pooled.jpg'))
    ground = np.array([int(GROUND[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    def on_ground(im):                                               # the slide's glass takes the tile's ground colour
        m = np.clip((im.min(axis=2) - .88) / .06, 0, 1)[..., None]
        return im * (1 - m) + ground * m
    raw, pooled = on_ground(raw), on_ground(pooled)
    g = 3; w = (102 - g) / 2; h = w * raw.shape[0] / raw.shape[1]; x0 = CX - 51; y0 = CY - h / 2 + 5
    for k, (im, nm) in enumerate(((raw, '126,401 \u00d7 86,891 px'), (pooled, 'Selected patches'))):
        x = x0 + k * (w + g); show(ax, im, x, y0, w, h)
        text(ax, x + w / 2, y0 - 1.6, nm, color=INK if k else GREY)
    from matplotlib.colors import LinearSegmentedColormap as L
    gx0, gx1, gy = CX + 2, CX + 30, y0 - 12.6
    ax.imshow(np.linspace(0, 1, 256)[None, :], cmap=L.from_list('r', ['#e8261d', '#ff9a00', '#fff200']), aspect='auto',
              extent=(gx0, gx1, gy - .9, gy + .9), zorder=2)
    text(ax, gx0 - 1.6, gy, 'routing score', ha='right', va='center')
    save(fig, 'wsi-selection')


def distribution_shift():
    fig, ax = tile()
    E = json.load(open(os.path.join(SRC, 'shift-eval-digits.json')))
    T = json.load(open(os.path.join(SRC, 'tsne-digits-shift.json')))
    acc = E['acc']; conf = [E['rc'][str(s)]['conf'] for s in E['sev']]
    from scipy.ndimage import gaussian_filter
    base = 1 - np.array(T['ex_src']['3'])
    deg = np.clip(1 - (gaussian_filter(base, 1.4) * .35 + np.random.default_rng(5).normal(0, .2, base.shape)), 0, 1)
    cols = [(64, 1 - base, 'Clean', 0), (96, deg, 'Degraded', 5)]
    s = 20; ty = 58
    for cx, im, nm, k in cols:
        show(ax, im, cx - s / 2, ty, s, s, interp='nearest')
        text(ax, cx, ty - 1.6, nm, color=INK)
        text(ax, cx, 41, f'{acc[k] * 100:.0f}%', color=NAVY if k else INK, size=NUM, va='center')
        text(ax, cx, 25, f'{conf[k] * 100:.0f}%', color=GREEN if k else INK, size=NUM, va='center')
    text(ax, 16, 41, 'Accuracy', color=INK, ha='left', va='center')
    text(ax, 16, 25, 'Confidence', color=INK, ha='left', va='center')
    ax.plot([16, 108], [33, 33], color=RULE, lw=1.0)
    save(fig, 'distribution-shift')


def distillation():
    fig, ax = tile()
    amap = LinearSegmentedColormap.from_list('a', ['#ffffff', '#e7eaf0', NAVY])
    def attn(cx, cy, size, seed):
        r = np.random.default_rng(seed); q = np.linspace(0, 1, 8)
        A = np.exp(-((q[:, None] - q[None, :] - r.uniform(-.3, .3)) / r.uniform(.12, .3)) ** 2) + .15 * r.random((8, 8))
        ax.imshow(A / A.max(), cmap=amap, vmin=0, vmax=1, extent=(cx - size / 2, cx + size / 2, cy - size / 2, cy + size / 2), interpolation='nearest', zorder=3)
        ax.add_patch(Rectangle((cx - size / 2, cy - size / 2), size, size, fc='none', ec=RULE, lw=.8, zorder=4))
    sz, g = 14, 1.8; tcx, cy = 84, CY - 1
    for k, (dx, dy) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        attn(tcx + dx * (sz + g) / 2, cy + dy * (sz + g) / 2, sz, k + 1)
    scx, ssz = 34, 20
    attn(scx, cy, ssz, 9)
    arrow(ax, (tcx - sz - g / 2 - 2.6, cy), (scx + ssz / 2 + 2.6, cy), color=GREY, ls=(0, (3, 2)), head=10)
    text(ax, (tcx - sz + scx + ssz / 2) / 2, cy + 2.0, 'distill', va='bottom')
    top = cy + sz + g / 2 + 2.6
    text(ax, tcx, top, 'Teacher', color=INK, va='bottom'); text(ax, scx, top, 'Student', color=NAVY, va='bottom')
    bot = cy - sz - g / 2 - 2.0
    text(ax, tcx, bot, 'multi-head'); text(ax, scx, bot, 'single-head')
    save(fig, 'distillation')


def tta():
    fig, ax = tile()
    from skimage import data as skdata, transform as sktf
    scene = mf.mute(sktf.resize(skdata.rocket().astype(float)[40:427, 0:640] / 255, (234, 306), anti_aliasing=True))
    rng = np.random.default_rng(3)
    def fog(im): return im * .45 + .55 * np.array([.84, .85, .87])
    def rain(im):
        im = im * .62 + .38 * np.array([.55, .58, .62]); out = im.copy(); h, w = im.shape[:2]
        for _ in range(380):
            y, x = rng.integers(0, h - 13), rng.integers(0, w - 6)
            for t in range(12): out[y + t, min(w - 1, x + t // 3)] = out[y + t, min(w - 1, x + t // 3)] * .4 + .6
        return out
    fw, fh, g = 23, 17.6, 2.2; x0 = 12; ys = [CY + fh / 2 + g + fh * 0 - fh / 2 + fh / 2 - fh / 2]
    y_top = CY + 1.5 * fh + g - fh
    for k, (nm, im) in enumerate((('Clear', scene), ('Fog', fog(scene)), ('Rain', rain(scene)))):
        y = CY + fh / 2 + g - k * (fh + g)
        show(ax, np.clip(im, 0, 1), x0, y, fw, fh)
        text(ax, x0 + 1.4, y + 1.2, nm, color='white', ha='left', va='bottom')
    mx0, mw, mh = 50, 20, 12
    arrow(ax, (x0 + fw + 2.2, CY), (mx0 - 1.2, CY), head=10, lw=1.1)
    ax.add_patch(FancyBboxPatch((mx0, CY - mh / 2), mw, mh, boxstyle='round,pad=0,rounding_size=1.4', fc='white', ec=NAVY, lw=1.1, zorder=3))
    text(ax, mx0 + mw / 2, CY, 'Model', color=NAVY, va='center')
    ax.add_patch(FancyArrowPatch((mx0 + mw - 4.5, CY + mh / 2 + .4), (mx0 + 4.5, CY + mh / 2 + .4), connectionstyle='arc3,rad=1.1',
                                 arrowstyle='-|>', mutation_scale=10, lw=1.1, color=NAVY, zorder=3))
    text(ax, mx0 + mw / 2, CY + mh / 2 + 9.6, 'adapt', color=NAVY, va='bottom')
    text(ax, mx0 + mw / 2, CY - mh / 2 - 1.8, 'no labels')
    arrow(ax, (mx0 + mw + 1.2, CY), (mx0 + mw + 8.0, CY), head=10, lw=1.1)
    text(ax, mx0 + mw + 9.4, CY, 'Predict', color=INK, ha='left', va='center')
    save(fig, 'test-time-adaptation')


if __name__ == '__main__':
    for old in os.listdir(OUT):
        os.remove(os.path.join(OUT, old))
    retrieval(); emotion()
    deferral('deferral-ultrasound', ultrasound); deferral('deferral-bscan', bscan)
    retinal_grading(); retinal_layers(); indoor_slam(); brain(); endoscope(); pose()
    wsi_selection(); distribution_shift(); distillation(); tta()
    print('tiles saved to', OUT)
