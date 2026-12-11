#!/usr/bin/env python3
"""Draws the three overview figures shown on the home page (assets/figures/overview-*.svg).

They illustrate each research direction; they are not results. To redraw after an edit:
    pip install matplotlib numpy
    python3 _build/figures/make_figures.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle, FancyArrowPatch
from matplotlib.colors import LinearSegmentedColormap

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'figures'))
# Figures use the same typeface as the website (EB Garamond, bundled in ./fonts, SIL Open Font License).
FONT_DIR = os.path.join(os.path.dirname(__file__), 'fonts')
for f in sorted(os.listdir(FONT_DIR)):
    if f.endswith('.ttf'):
        font_manager.fontManager.addfont(os.path.join(FONT_DIR, f))
plt.rcParams.update({
    'font.family': ['EB Garamond', 'Garamond', 'Times New Roman', 'serif'],
    'font.weight': 500, 'font.size': 16, 'svg.fonttype': 'path', 'axes.linewidth': 1.0,
    'image.interpolation': 'antialiased',
})

# palette: deep navy-black, white and greys, with a muted deep green where a second hue is needed.
# Names are kept from the earlier palette so the drawing code reads the same.
INK, GREY, MID, LIGHT, RULE = '#111418', '#5f6670', '#a0a6ae', '#f2f3f5', '#dde0e5'
BLUE, BLUE_L = '#1b2a44', '#e7eaf0'          # deep navy
AMBER, AMBER_L, AMBER_D = '#3e6a5a', '#e6eee9', '#2d5245'   # deep green
TEAL, RED = '#7a828c', '#1b2a44'
# Type scale, the same in all three figures: panel titles, labels (what a thing is), notes (grey captions,
# axis names, small descriptors). One typeface, EB Garamond; italic only for quoted language.
T_TITLE, T_LABEL, T_NOTE = 18.5, 16, 13.5
T_SMALL = T_LABEL

W, H = 8.0, 7.0          # inches; drawing units are 160 x 140


def mute(img, keep=0.35):
    """Pulls a photo toward a cool monochrome so it sits with the restrained palette."""
    rgb = img[..., :3].astype(float)
    if rgb.max() > 1.5:
        rgb = rgb / 255
    g = rgb @ np.array([0.299, 0.587, 0.114])
    warm = np.dstack([g * 0.98, g * 0.99, g * 1.02])     # neutral, slightly cool grey
    out = np.clip(keep * rgb + (1 - keep) * warm, 0, 1)
    return np.dstack([out, img[..., 3]]) if img.shape[-1] == 4 else out


def canvas(lift=10):
    """Returns (fig, bottom_axes, top_axes). Both span the figure in 160 x 140 units; the top-row axes are
    shifted up by `lift`, which sets the gap between the two rows without touching either row's layout."""
    fig = plt.figure(figsize=(W, H))
    axb = fig.add_axes([0, 0, 1, 1])
    axb.set_xlim(0, 160); axb.set_ylim(0, 140); axb.axis('off')
    axt = fig.add_axes([0, 0, 1, 1])
    axt.set_xlim(0, 160); axt.set_ylim(-lift, 140 - lift); axt.axis('off'); axt.patch.set_alpha(0)
    return fig, axb, axt


def panel(ax, x, y, title, size=12.0, track=0.42):
    """Panel title in uppercase with even letterspacing (track, in drawing units), like the site's minor headings."""
    r = ax.figure.canvas.get_renderer()
    inv = ax.transData.inverted()
    cx = x
    for ch in title.upper():
        if ch == ' ':
            cx += size * 0.16
            continue
        t = ax.text(cx, y, ch, fontsize=size, fontweight=500, color=INK, va='baseline')
        bb = t.get_window_extent(renderer=r)
        (x0, _), (x1, _) = inv.transform([[bb.x0, 0], [bb.x1, 0]])
        cx += (x1 - x0) + track


def arrow(ax, p, q, color=MID, lw=1.3, ls='-', rad=0.0, head=11, z=1):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=head, lw=lw, color=color,
                                 linestyle=ls, connectionstyle=f'arc3,rad={rad}', shrinkA=0, shrinkB=0, zorder=z))


def save(fig, name):
    path = os.path.join(OUT, name)
    if os.environ.get('FIG_PNG'):                               # optional PNG preview for checking
        fig.savefig(os.path.join(os.environ['FIG_PNG'], name.replace('.svg', '.png')), dpi=int(os.environ.get('FIG_DPI', 110)), facecolor='white')
    fig.savefig(path, format='svg', dpi=220, facecolor='white')
    plt.close(fig)
    import re
    with open(path, encoding='utf-8') as f:
        svg = f.read()
    svg = re.sub(r'<!DOCTYPE[^>]*>\s*', '', svg)          # plain SVG, no DTD
    svg = slim_images(svg)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(svg)


def slim_images(svg):
    """Embedded pictures are written by matplotlib as full PNGs, which makes the figures heavy (up to 1.4 MB).
    Opaque pictures are re-encoded as JPEG; ones with transparency keep PNG but with a 256-colour palette."""
    import re, base64, io
    from PIL import Image
    def one(m):
        im = Image.open(io.BytesIO(base64.b64decode(m.group(1))))
        buf = io.BytesIO()
        if im.mode == 'RGBA' and im.getchannel('A').getextrema()[0] < 255:
            im.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(buf, 'PNG', optimize=True)
            kind = 'png'
        else:
            im.convert('RGB').save(buf, 'JPEG', quality=88, optimize=True, progressive=True)
            kind = 'jpeg'
        new = base64.b64encode(buf.getvalue()).decode()
        return m.group(0) if len(new) >= len(m.group(1)) else f'data:image/{kind};base64,{new}'
    return re.sub(r'data:image/png;base64,([A-Za-z0-9+/=\s]+)', one, svg)


# ───────────────────────── synthetic image content ─────────────────────────
def fundus(n=600, seed=3, overlay=False):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r = np.hypot(xx, yy)
    disc = np.exp(-(((xx + 0.42) ** 2 + (yy + 0.02) ** 2) / 0.010))
    mac = np.exp(-(((xx - 0.16) ** 2 + yy ** 2) / 0.04))
    base = np.clip(1 - 0.6 * r ** 2.2, 0, 1)
    img = np.zeros((n, n, 3))
    img[..., 0] = 0.80 * base + 0.18 * disc - 0.12 * mac
    img[..., 1] = 0.38 * base + 0.48 * disc - 0.10 * mac
    img[..., 2] = 0.17 * base + 0.32 * disc - 0.04 * mac
    img += rng.normal(0, 0.010, img.shape)
    mask = np.zeros((n, n), bool)

    def branch(x, y, ang, length, width, depth):
        if depth == 0:
            return
        for _ in range(int(length * n / 2)):
            ang += rng.normal(0, 0.05)
            x += np.cos(ang) * 2 / n; y += np.sin(ang) * 2 / n
            i, j = int((y + 1) / 2 * n), int((x + 1) / 2 * n)
            if not (0 <= i < n and 0 <= j < n) or np.hypot(x, y) > 0.96:
                return
            w = max(1, int(round(width)))
            mask[max(0, i - w):i + w, max(0, j - w):j + w] = True
        for s in (-1, 1):
            branch(x, y, ang + s * rng.uniform(0.35, 0.65), length * 0.72, width * 0.7, depth - 1)

    for a in (-1.2, -0.6, 0.6, 1.2):
        branch(-0.42, -0.02, a, 0.72, 3.4 * n / 520, 5)
    img[mask] = img[mask] * 0.6 + np.array([0.32, 0.05, 0.04]) * 0.4
    if overlay:
        right = xx > 0.0
        img[right & ~mask] *= 0.5
        img[right & mask] = np.array([0.36, 0.80, 0.76])
    alpha = np.clip((0.975 - r) * 120, 0, 1)
    return np.dstack([np.clip(img, 0, 1), alpha])


def real_fundus(n=600, vessel_half=False):
    """CC0 fundus photograph (Wikimedia, Mikael Haggstrom) shipped with scikit-image.
    With vessel_half=True the right half shows a Frangi vesselness map computed from the photo."""
    from skimage import data, transform, filters, exposure
    img = transform.resize(data.retina(), (n, n), anti_aliasing=True)
    # muted to sit with the rest of the palette, as on the home banner (the raw photograph is saturated red)
    lum = img[..., :3] @ np.array([0.299, 0.587, 0.114])
    img = np.clip(lum[..., None] + 0.42 * (img[..., :3] - lum[..., None]), 0, 1)
    yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r = np.hypot(xx, yy)
    fov = r < 0.93
    if vessel_half:
        g = exposure.equalize_adapthist(img[..., 1])
        v = filters.frangi(1 - g, sigmas=np.linspace(1, 4, 6) * n / 600, black_ridges=False)
        v = v * fov
        v = np.clip(v / np.percentile(v[fov], 99.2), 0, 1) ** 0.7
        right = xx > 0
        img[right] = np.dstack([v, v, v])[right]
    alpha = np.clip((0.985 - r) * 80, 0, 1)
    return np.dstack([np.clip(img, 0, 1), alpha])


def oct_scan(n_w=700, n_h=280, seed=5):  # noqa
    rng = np.random.default_rng(seed)
    x = np.linspace(-1, 1, n_w)
    pit = 30 * np.exp(-(x / 0.2) ** 2)
    tops = [70, 92, 104, 130, 152, 164, 178]
    vals = [0.95, 0.32, 0.72, 0.22, 0.55, 1.0, 0.42]
    img = np.full((n_h, n_w), 0.05)
    lines = []
    for k, (t, v) in enumerate(zip(tops, vals)):
        depth = pit * (1.0 if k < 4 else 0.22)
        top = t + depth + 3 * np.sin(2 * np.pi * (x * 0.55 + k * 0.15))
        lines.append(top)
        for c in range(n_w):
            img[int(top[c]):, c] = v * (1 - 0.12 * k / 7)
    img[205:, :] *= np.linspace(1, 0.2, n_h - 205)[:, None]
    img = img * rng.gamma(5.0, 0.2, img.shape)
    return np.clip(img, 0, 1), lines


def surgical_frame(seed, n=200):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:1:int(n * 0.77) * 1j, 0:1:n * 1j]
    tissue = 0.5 + 0.5 * np.sin(6 * xx + 3 * yy + seed) * np.cos(5 * yy - 2 * xx)
    tissue = tissue + rng.normal(0, 0.05, tissue.shape)
    img = np.zeros(tissue.shape + (3,))
    img[..., 0] = 0.74 + 0.16 * tissue
    img[..., 1] = 0.38 + 0.13 * tissue
    img[..., 2] = 0.37 + 0.10 * tissue
    img *= (1 - 0.5 * ((xx - 0.5) ** 2 + (yy - 0.5) ** 2) * 2.2)[..., None]
    tool = np.abs((0.9 - yy) - 0.8 * (xx - 0.45 - 0.07 * seed)) < 0.06
    img[tool & (xx > 0.38)] = [0.72, 0.74, 0.77]
    return np.clip(img, 0, 1)


# ───────────────────────── figure 1: multimodal perception and decision ─────────────────────────
def fig_multimodal():
    from skimage import data, transform
    fig, ax, _ = canvas(lift=0)
    panel(ax, 4, 132, 'Multimodal inputs')
    panel(ax, 104, 132, 'Decision with deferral')
    panel(ax, 4, 61.5, 'Language-guided object retrieval')

    tw, th = 40.0, 17.5
    cells = [(6, 104), (50, 104), (50, 78.5), (6, 78.5)]          # image, video, audio (bottom right), text (bottom left)

    def frame(x_, y_, label):
        ax.add_patch(Rectangle((x_, y_), tw, th, fc='none', ec=RULE, lw=0.7, zorder=6))
        ax.text(x_, y_ - 1.2, label, fontsize=T_LABEL, color=INK, va='top')

    # one garden scene in four modalities (photographs by Eungjoo Lee, Musée Rodin garden, Paris)
    garden = plt.imread(os.path.join(os.path.dirname(__file__), 'sources', 'garden-statue.jpg')).astype(float) / 255
    GH, GW = garden.shape[:2]
    def view(cx, cy, w_frac, aspect):                       # crop centred at (cx, cy) in image fractions
        cw = int(GW * w_frac); ch = int(round(cw / aspect))
        x0 = int(cx * GW - cw / 2); y0 = int(cy * GH - ch / 2)
        x0 = max(0, min(GW - cw, x0)); y0 = max(0, min(GH - ch, y0))
        return garden[y0:y0 + ch, x0:x0 + cw]
    # image: the statue among the clipped yews
    ax.imshow(view(0.50, 0.37, 1.0, tw / th), extent=(cells[0][0], cells[0][0] + tw, cells[0][1], cells[0][1] + th), zorder=2)
    frame(*cells[0], 'Image')
    # video: four frames of a slow pan across the garden (roses and yews, the statue, the far yew and the path)
    fw = (tw - 3 * 0.8) / 4
    pans = ((0.10, 0.64), (0.30, 0.47), (0.50, 0.36), (0.82, 0.50))
    for k, (px_, py_) in enumerate(pans):
        fx = cells[1][0] + k * (fw + 0.8)
        fr = view(px_, py_, 0.36, fw / th)
        ax.imshow(fr, extent=(fx, fx + fw, cells[1][1], cells[1][1] + th), aspect='auto', zorder=2)
    ax.add_patch(Rectangle((cells[1][0], cells[1][1]), tw, th, fc='none', ec=RULE, lw=0.7, zorder=6))
    ax.text(cells[1][0], cells[1][1] - 1.2, 'Video', fontsize=T_LABEL, color=INK, va='top')
    # audio: waveform of a garden recording (illustrative, synthesised): pink wind noise with gusts, two birds at
    # different distances singing trills and whistles that overlap, drawn as a filled min/max envelope like an editor.
    sr = 16000; dur_all = 3.0; n_ = int(sr * dur_all); t = np.arange(n_) / sr
    rng_a = np.random.default_rng(23)
    W = np.fft.rfft(rng_a.normal(size=n_)); fr = np.fft.rfftfreq(n_, 1 / sr)
    W[1:] /= np.sqrt(fr[1:]); W[0] = 0
    wind = np.fft.irfft(W, n_); wind /= np.abs(wind).max()
    gust = np.convolve(np.abs(rng_a.normal(size=n_)), np.ones(4000) / 4000, mode='same')
    sig = 0.16 * wind * (0.4 + gust / gust.max())
    def trill(t0, n_notes, f_lo, f_hi, amp, note=0.035, gap=0.018):
        tt0 = t0
        for q in range(n_notes):
            d = note * rng_a.uniform(0.8, 1.25)
            m = (t >= tt0) & (t < tt0 + d); tt_ = t[m] - tt0
            f = f_lo + (f_hi - f_lo) * (1 - tt_ / d) ** 2
            env = np.sin(np.pi * tt_ / d) ** 0.7 * np.exp(-tt_ / (0.6 * d))
            sig[m] += amp * rng_a.uniform(0.6, 1.0) * (1 - 0.35 * q / n_notes) * env * np.sin(2 * np.pi * np.cumsum(f) / sr)
            tt0 += d + gap * rng_a.uniform(0.7, 1.4)
    def whistle(t0, d, f0, f1, amp):
        m = (t >= t0) & (t < t0 + d); tt_ = t[m] - t0
        f = f0 + (f1 - f0) * tt_ / d + 120 * np.sin(2 * np.pi * 18 * tt_)
        env = np.sin(np.pi * tt_ / d) ** 1.2
        sig[m] += amp * env * np.sin(2 * np.pi * np.cumsum(f) / sr)
    trill(0.15, 9, 2600, 4400, 0.9); whistle(0.82, 0.32, 2900, 2300, 0.55)
    trill(1.30, 6, 3100, 5000, 0.35); trill(1.62, 11, 2500, 4300, 0.8)
    whistle(2.32, 0.22, 3300, 2800, 0.3); trill(2.55, 5, 2700, 4600, 0.6)
    nb = 520
    chunks = np.array_split(sig, nb)
    lo = np.array([c.min() for c in chunks]); hi = np.array([c.max() for c in chunks])
    sc = max(abs(lo).max(), hi.max())
    xs = np.linspace(cells[2][0] + 1.0, cells[2][0] + tw - 1.0, nb)
    ymid, half = cells[2][1] + th / 2, th / 2 - 1.4
    ax.add_patch(Rectangle(cells[2], tw, th, fc='white', ec='none', zorder=1))
    ax.fill_between(xs, ymid + half * lo / sc, ymid + half * hi / sc, color=BLUE, lw=0.2, ec=BLUE, zorder=2)
    frame(*cells[2], 'Audio')
    # text: a language query
    x_, y_ = cells[3]
    ax.add_patch(Rectangle((x_, y_), tw, th, fc='white', ec='none', zorder=1))
    r_ = fig.canvas.get_renderer()
    inv = ax.transData.inverted()

    def words(line, y_line, hi):
        cx = x_ + 2.4
        for w_ in line.split(' '):
            tx = ax.text(cx, y_line, w_, fontsize=T_LABEL, color=INK, va='baseline', style='italic', zorder=4)
            bb = tx.get_window_extent(renderer=r_)
            (bx0, by0), (bx1, by1) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
            sp = ax.text(0, 0, 'a a', fontsize=T_LABEL, style='italic'); sb = sp.get_window_extent(renderer=r_)
            sa = ax.text(0, 0, 'aa', fontsize=T_LABEL, style='italic'); sab = sa.get_window_extent(renderer=r_)
            space = inv.transform([[sb.x1 - sab.x1 + sab.x0, 0]])[0][0] - inv.transform([[sb.x0, 0]])[0][0]
            sp.remove(); sa.remove()
            cx = bx1 + space
    words('Is the statue', y_ + th - 6.4, set())
    words('in a garden?', y_ + th - 12.6, set())
    frame(x_, y_, 'Text')

    # ── selective deferral (ultrasound work): a model accepts reliable predictions and defers the rest
    #    to expert review. Images: compression ultrasound frames (DVT) and multi-view ocular B-scans, from the papers.
    src = os.path.join(os.path.dirname(__file__), 'sources')
    # DVT compression ultrasound clip: three frames, stacked
    d_, off_ = 18.6, 1.7
    for k in range(3):
        g_ = plt.imread(os.path.join(src, f'dvt-{3 - k}.png'))
        g_ = g_ if g_.ndim == 2 else g_[..., 0]
        fx, fy = 104.6 + k * off_, 104.4 + k * off_
        ax.imshow(g_, cmap='gray', extent=(fx, fx + d_, fy, fy + d_), zorder=2 + k)
        ax.add_patch(Rectangle((fx, fy), d_, d_, fc='none', ec='white', lw=0.6, zorder=2 + k))
    # ocular B-scan examination: four views of one eye
    b_, gap_ = 10.6, 0.6
    bx0, by0 = 134.6, 104.4
    for k in range(4):
        g_ = plt.imread(os.path.join(src, f'bscan-{k + 1}.png'))
        g_ = g_ if g_.ndim == 2 else g_[..., 0]
        fx = bx0 + (k % 2) * (b_ + gap_); fy = by0 + (1 - k // 2) * (b_ + gap_)
        ax.imshow(g_, cmap='gray', extent=(fx, fx + b_, fy, fy + b_), zorder=2)
    cL = 104.6 + 2 * off_ + d_ / 2                         # centre of the front frame, which the eye reads
    cR = bx0 + b_ + gap_ / 2
    ax.text(cL, 103.6, 'Compression US', fontsize=T_NOTE, color=INK, ha='center', va='top')
    ax.text(cR, 103.6, 'Ocular B-scan', fontsize=T_NOTE, color=INK, ha='center', va='top')
    bx_l, bx_r = 104.6, bx0 + 2 * b_ + gap_                # full width of the two inputs

    # selective prediction as a quiet gauge (no boxes or arrows): each case gets a model confidence; cases below
    # the reliability threshold are deferred to expert review, the rest are accepted as pre-labels. Conceptual.
    gx0, gx1, gy = bx_l, bx_r, 89.0
    thr = gx0 + 0.42 * (gx1 - gx0)
    ax.plot([gx0, thr], [gy, gy], color=MID, lw=0.9, solid_capstyle='butt')
    ax.plot([thr, gx1], [gy, gy], color=AMBER, lw=1.6, solid_capstyle='butt')
    ax.plot([thr, thr], [gy - 1.8, gy + 3.6], color=INK, lw=0.7)          # the threshold, shown by the tick and the change of line
    xs_ = np.concatenate([np.linspace(gx0 + 3.0, thr - 3.0, 3), np.linspace(thr + 3.2, gx1 - 2.0, 5)])
    for x_ in xs_:
        acc = x_ > thr
        ax.plot([x_], [gy + 2.2], 'o', ms=3.0, mfc=AMBER if acc else 'white', mec=AMBER if acc else MID, mew=0.8, zorder=4)
    ax.text(gx0, gy - 2.6, 'Defer', fontsize=T_LABEL, color=INK, ha='left', va='top')
    ax.text(gx0, gy - 7.6, 'expert review', fontsize=T_NOTE, color=GREY, ha='left', va='top')
    ax.text(gx1, gy - 2.6, 'Accept', fontsize=T_LABEL, color=AMBER_D, ha='right', va='top')
    ax.text(gx1, gy - 7.6, 'pre-label', fontsize=T_NOTE, color=GREY, ha='right', va='top')

    # ── language-guided object retrieval: real-robot sequence (Koh et al., Fig. 1)
    ax.text(4, 54.5, '“Pick up the target inside the covered container.”', fontsize=T_LABEL, color=INK,
            style='italic', va='center')
    steps = (('Observe', 'target occluded'), ('Remove cover', 'container exposed'),
             ('Re-observe', 'new visual evidence'), ('Grasp target', 'target lifted'))
    gap = 2.4
    pw = (156 - 4 - 3 * gap) / 4
    ph = pw * 178 / 243
    py0 = 22.0
    for k, (lab_, sub_) in enumerate(steps):
        x_ = 4 + k * (pw + gap)
        photo = mute(plt.imread(os.path.join(os.path.dirname(__file__), 'sources', f'retrieval-{k + 1}.png')), keep=0.55)
        ax.imshow(photo, extent=(x_, x_ + pw, py0, py0 + ph), zorder=2, interpolation='antialiased')
        ax.add_patch(Rectangle((x_, py0), pw, ph, fc='none', ec=RULE, lw=0.6, zorder=3))
        ax.text(x_ + pw / 2, py0 - 1.4, f"{('I', 'II', 'III', 'IV')[k]}. {lab_}", fontsize=T_LABEL, color=INK, ha='center', va='top')
        ax.text(x_ + pw / 2, py0 - 7.0, sub_, fontsize=T_NOTE, color=GREY, ha='center', va='top')
        if k < 3:
            arrow(ax, (x_ + pw + 0.25, py0 + ph / 2), (x_ + pw + gap - 0.25, py0 + ph / 2), color=MID, head=8, lw=1.0, z=5)
    save(fig, 'overview-multimodal.svg')


# ───────────────────────── figure 2: medical image and video ─────────────────────────
def fig_medical():
    fig, axb, ax = canvas()
    panel(ax, 4, 123, 'Retinal grading')
    panel(ax, 58, 123, 'Retinal layers')
    panel(ax, 110, 123, 'Brain connectivity')
    panel(axb, 4, 57, 'Robot 3D mapping')
    panel(axb, 57, 57, 'Endoscope motion')
    panel(axb, 110, 57, 'Human pose')
    # fundus photograph and the five-level diabetic retinopathy severity scale it is graded on (no grade is claimed)
    ax.imshow(real_fundus(600), extent=(10.5, 44.5, 79, 113), zorder=2)
    arrow(ax, (27.5, 78.0), (27.5, 74.6), head=8, lw=1.0)
    sx0, sx1, sy = 3.5, 51.5, 70.4
    shades = ['#eef0f3', '#d2d8e1', '#a3afc0', '#5d6f8c', BLUE]
    names = ['None', 'Mild', 'Mod.', 'Severe', 'PDR']
    sw_ = (sx1 - sx0) / 5
    for k, (c, nm) in enumerate(zip(shades, names)):
        ax.add_patch(Rectangle((sx0 + k * sw_ + 0.2, sy), sw_ - 0.4, 3.0, fc=c, ec='none', zorder=2))
        ax.text(sx0 + (k + 0.5) * sw_, sy - 1.0, nm, fontsize=T_NOTE, color=GREY, ha='center', va='top')
    # retinal layers in OCT: a real B-scan (NR206, healthy eye) with its annotated layers over the right half
    src_ = os.path.join(os.path.dirname(__file__), 'sources')
    scan = plt.imread(os.path.join(src_, 'nr206-normal129.png'))
    scan = scan if scan.ndim == 2 else scan[..., 0]
    labs = (plt.imread(os.path.join(src_, 'nr206-normal129-labels.png'))[..., :3] * 255).round().astype(int)
    r0, r1, c0, c1 = 80, 267, 175, 420
    scan, labs = scan[r0:r1, c0:c1], labs[r0:r1, c0:c1]
    ox0, ox1, oy0, oy1 = 58, 100, 76, 108
    ax.imshow(scan, cmap='gray', extent=(ox0, ox1, oy0, oy1), aspect='auto', zorder=2, vmin=0, vmax=scan.max())
    order = [(255, 0, 0), (128, 128, 0), (255, 255, 0), (0, 128, 0), (0, 255, 0), (0, 255, 255), (0, 0, 255), (255, 0, 255)]
    band_cols = ['#1b2a44', '#3e6a5a', '#a0a6ae', '#33486b', '#5f6670', '#2d5245', '#7a828c', '#111418']
    from matplotlib.colors import to_rgb
    ov = np.zeros(labs.shape[:2] + (4,))
    for c, col in zip(order, band_cols):
        m = np.all(labs == c, axis=2); ov[m, :3] = to_rgb(col); ov[m, 3] = 0.6
    ov[:, : ov.shape[1] // 2, 3] = 0
    ax.imshow(ov, extent=(ox0, ox1, oy0, oy1), aspect='auto', zorder=3, interpolation='nearest')
    ax.plot([79, 79], [oy0 + 0.5, oy1 - 0.5], color='white', lw=1.0, ls=(0, (2.5, 2)), zorder=5)
    ax.text(68.5, 68.5, 'OCT', fontsize=T_NOTE, color=GREY, ha='center', va='top')
    ax.text(89.5, 68.5, 'Layers', fontsize=T_NOTE, color=GREY, ha='center', va='top')
    # brain connectivity: MNI152 template slice with network regions, and the region-by-region matrix
    import json
    src = os.path.join(os.path.dirname(__file__), 'sources')
    mni = plt.imread(os.path.join(src, 'mni152-axial.png'))
    info = json.load(open(os.path.join(src, 'mni152-rois.json')))
    H_, W_ = info['shape']
    bh = 37.0; bw_ = bh * W_ / H_
    bx0, by0 = 106.0, 73.5
    g_ = mni if mni.ndim == 2 else mni[..., 0]
    rgba = np.dstack([g_, g_, g_, np.clip((g_ - 0.04) * 12, 0, 1) * 0.55])   # template drawn faintly under the graph
    ax.imshow(rgba, extent=(bx0, bx0 + bw_, by0, by0 + bh), zorder=1)
    net_col = {'DefaultMode': BLUE, 'Visual': AMBER, 'Auditory': TEAL, 'FrontoParietal': INK}
    order = ['DefaultMode', 'FrontoParietal', 'Auditory', 'Visual', 'Other']
    rois = info['rois']
    P_ = np.array([(bx0 + (r['i'] + 0.5) / W_ * bw_, by0 + (r['j'] + 0.5) / H_ * bh) for r in rois])
    nets = [r['net'] if r['net'] in net_col else 'Other' for r in rois]
    rng = np.random.default_rng(11)
    n = len(rois)
    # edges (illustrative): each region links to its nearest regions in the same network, plus a few links across networks
    edges = set()
    for a_ in range(n):
        same = [b_ for b_ in range(n) if b_ != a_ and nets[b_] == nets[a_]]
        same.sort(key=lambda b_: np.hypot(*(P_[a_] - P_[b_])))
        for b_ in same[:2]:
            edges.add((min(a_, b_), max(a_, b_)))
    for a_, b_ in edges:
        ax.plot(*zip(P_[a_], P_[b_]), color=net_col.get(nets[a_], MID), lw=1.0, alpha=0.8, zorder=2)
    cross = [(a_, b_) for a_ in range(n) for b_ in range(a_ + 1, n) if nets[a_] != nets[b_] and np.hypot(*(P_[a_] - P_[b_])) < 9]
    for k_ in rng.choice(len(cross), size=min(5, len(cross)), replace=False):
        a_, b_ = cross[k_]
        ax.plot(*zip(P_[a_], P_[b_]), color=MID, lw=0.7, ls=(0, (2, 1.5)), zorder=2)
    for (px_, py_), nt in zip(P_, nets):
        ax.plot([px_], [py_], 'o', ms=3.8, mfc=net_col.get(nt, MID), mec='white', mew=0.6, zorder=4)
    # the same graph as a region-by-region matrix, drawn small
    lab = np.array(sorted(range(n), key=lambda q: order.index(nets[q])))
    g = np.array([order.index(nets[q]) for q in lab])
    C = np.where(g[:, None] == g[None, :], 0.6, 0.05) + rng.normal(0, 0.14, (n, n))
    C = (C + C.T) / 2; np.fill_diagonal(C, 1)
    div = LinearSegmentedColormap.from_list('d', [AMBER, '#dbe7e1', '#ffffff', '#d3d9e3', BLUE])
    # place the matrix level with the centre of the visible brain and start the arrow at the brain's right edge
    vis = np.where((g_ > 0.06).any(axis=0))[0]
    rows_ = np.where((g_ > 0.06).any(axis=1))[0]
    brain_r = bx0 + (vis.max() + 1) / g_.shape[1] * bw_
    brain_cy = by0 + bh - (rows_.min() + rows_.max() + 1) / 2 / g_.shape[0] * bh
    ms_ = 15.0
    mx0 = min(brain_r + 5.5, 158.0 - ms_)
    my0 = brain_cy - ms_ / 2
    ax.imshow(np.clip(C, -1, 1), cmap=div, vmin=-1, vmax=1, extent=(mx0, mx0 + ms_, my0, my0 + ms_), interpolation='nearest', zorder=2)
    ax.add_patch(Rectangle((mx0, my0), ms_, ms_, fc='none', ec=RULE, lw=0.5, zorder=3))
    arrow(ax, (brain_r + 1.2, brain_cy), (mx0 - 1.0, brain_cy), head=8, lw=1.0)
    ax.text(bx0 + bw_ / 2, 68.5, 'Region graph', fontsize=T_NOTE, color=GREY, ha='center', va='top')
    ax.text(mx0 + ms_ / 2, 68.5, 'Connectivity\nmatrix', fontsize=T_NOTE, color=GREY, ha='center', va='top', linespacing=1.1)

    ax = axb
    # human pose: keypoint skeletons across video frames (right)
    def skeleton(phase):
        sw = np.sin(phase)
        hip = np.array([0.0, 0.0]); neck = np.array([0.4, 6.2]); head = neck + [0.5, 2.0]
        sh_l, sh_r = neck + [-1.0, -0.3], neck + [1.0, -0.3]
        hp_l, hp_r = hip + [-0.8, 0], hip + [0.8, 0]
        el_l, el_r = sh_l + [-1.2 * sw, -2.6], sh_r + [1.2 * sw, -2.6]
        wr_l, wr_r = el_l + [-0.6 * sw + 0.6, -2.2], el_r + [0.6 * sw + 0.6, -2.2]
        kn_l, kn_r = hp_l + [1.6 * sw, -3.4], hp_r + [-1.6 * sw, -3.4]
        an_l, an_r = kn_l + [0.6 * sw - 0.3, -3.6], kn_r + [-0.6 * sw - 0.3, -3.6]
        return dict(head=head, neck=neck, sh_l=sh_l, sh_r=sh_r, el_l=el_l, el_r=el_r, wr_l=wr_l, wr_r=wr_r,
                    hip=hip, hp_l=hp_l, hp_r=hp_r, kn_l=kn_l, kn_r=kn_r, an_l=an_l, an_r=an_r)
    bones = [('head', 'neck', INK), ('neck', 'hip', INK), ('neck', 'sh_l', AMBER), ('sh_l', 'el_l', AMBER), ('el_l', 'wr_l', AMBER),
             ('neck', 'sh_r', BLUE), ('sh_r', 'el_r', BLUE), ('el_r', 'wr_r', BLUE), ('hip', 'hp_l', AMBER), ('hp_l', 'kn_l', AMBER),
             ('kn_l', 'an_l', AMBER), ('hip', 'hp_r', BLUE), ('hp_r', 'kn_r', BLUE), ('kn_r', 'an_r', BLUE)]
    for k, ph in enumerate(np.linspace(-1.0, 1.0, 3)):
        fx = 112 + k * 15.0
        ax.add_patch(Rectangle((fx, 14), 13, 31, fc=LIGHT, ec=RULE, lw=0.8, zorder=1))
        P = {kk: vv * 1.3 for kk, vv in skeleton(ph).items()}
        off = np.array([fx + 6.0, 28.0])
        for a_, b_, c_ in bones:
            p1, p2 = P[a_] + off, P[b_] + off
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=c_, lw=1.6, solid_capstyle='round', zorder=3)
        for v in P.values():
            ax.plot(*(v + off), 'o', ms=3.2, mfc='white', mec=INK, mew=0.9, zorder=4)
        ax.text(fx + 6.5, 11, f't{k + 1}', fontsize=T_NOTE, color=GREY, ha='center', va='top')

    # endoscope trajectory (middle)
    t = np.linspace(0, 1, 300)
    px = 59 + 44 * t
    py = 30 + 7 * np.sin(2 * np.pi * t * 1.1) + 3 * t
    ax.plot(px, py - 1.4 + 1.6 * np.sin(8 * t + 0.4), color=MID, lw=1.2, ls=(0, (3.5, 2.5)))
    ax.plot(px, py, color=BLUE, lw=1.8)
    for k in np.linspace(14, 286, 4).astype(int):
        cx, cy = px[k], py[k]
        a = np.arctan2(py[min(k + 4, 299)] - py[k - 4], px[min(k + 4, 299)] - px[k - 4])
        R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        tri = np.array([[0, 0], [4.2, 2.2], [4.2, -2.2]]) @ R.T + [cx, cy]
        ax.add_patch(Polygon(tri, closed=True, fc='white', ec=BLUE, lw=1.1, zorder=4))
    ax.plot([59, 64], [11, 11], color=BLUE, lw=1.8); ax.text(65.2, 11, 'Estimated', fontsize=T_NOTE, color=INK, va='center')
    ax.plot([83, 88], [11, 11], color=MID, lw=1.2, ls=(0, (3.5, 2.5))); ax.text(89.2, 11, 'Reference', fontsize=T_NOTE, color=INK, va='center')

    # robot 3D mapping (left): a frame from the robot camera and the full 3D Gaussian map built from the
    # robot's video (TurtleBot4, Gaussian Splatting SLAM vs. offline SfM)
    src = os.path.join(os.path.dirname(__file__), 'sources')
    for k, (fn, lab) in enumerate((('robot-frame.jpg', 'robot camera'), ('robot-gsmap.jpg', '3D Gaussian map'))):
        im_ = plt.imread(os.path.join(src, fn)).astype(float) / 255
        w_ = 44.0; h_ = 19.0; x_ = 6.0; y_ = 32.0 - k * 21.5
        r_ = im_.shape[1] / im_.shape[0]
        hh = int(round(im_.shape[1] / (w_ / h_)))
        top = max(0, (im_.shape[0] - hh) // 2)
        ax.imshow(im_[top:top + hh], extent=(x_, x_ + w_, y_, y_ + h_), aspect='auto', zorder=2)
        ax.add_patch(Rectangle((x_, y_), w_, h_, fc='none', ec=RULE, lw=0.5, zorder=3))
        ax.text(x_ + 1.2, y_ + 1.0, lab, fontsize=T_NOTE, color='white', ha='left', va='bottom', zorder=4)
    save(fig, 'overview-medical.svg')


# ───────────────────────── figure 3: reliable and efficient AI ─────────────────────────
def fig_reliable():
    fig, axb, ax = canvas()
    # bottom row: test-time adaptation on the left, distribution shift on the right. Each half has its own axes in
    # the same units, shifted so its drawing code keeps 0-based x positions.
    def half(x0):
        a = fig.add_axes([0, 0, 1, 1]); a.set_xlim(x0, x0 + 160); a.set_ylim(0, 140); a.axis('off'); a.patch.set_alpha(0)
        return a
    axs = half(-79.0)          # distribution shift, right half
    axr = half(0.0)            # test-time adaptation, left half
    panel(ax, 4, 123, 'Compact models for real time')
    panel(axr, 4, 59, 'Test-time adaptation')
    panel(axs, 4, 59, 'Distribution shift')

    # ── compact models for real time (top): two routes the lab uses, drawn as concepts (no measured values)
    #    distillation: multi-head teacher to single-head student (Lightweight TransUNet)
    #    token pruning: keep informative image tokens (adaptive token sampling, used on OCT, WSI, and other images)
    amap = LinearSegmentedColormap.from_list('a', ['#ffffff', BLUE_L, BLUE])
    def attn(cx, cy, size, seed):
        r = np.random.default_rng(seed)
        q = np.linspace(0, 1, 8)
        A = np.exp(-((q[:, None] - q[None, :] - r.uniform(-0.3, 0.3)) / r.uniform(0.12, 0.3)) ** 2) + 0.15 * r.random((8, 8))
        ax.imshow(A / A.max(), cmap=amap, vmin=0, vmax=1, extent=(cx - size / 2, cx + size / 2, cy - size / 2, cy + size / 2),
                  interpolation='nearest', zorder=3)
        ax.add_patch(Rectangle((cx - size / 2, cy - size / 2), size, size, fc='none', ec=RULE, lw=0.5, zorder=4))
    head_y, cap_y, cy0 = 112.0, 68.5, 91.0
    def sub(xc, title, caption):
        ax.text(xc, head_y, title, fontsize=T_LABEL, color=INK, ha='center', va='baseline')
        ax.text(xc, cap_y, caption, fontsize=T_NOTE, color=GREY, ha='center', va='top')
    ax.plot([80.0, 80.0], [67.0, 115.0], color=RULE, lw=0.7)          # hairline between the two routes

    # distillation under a real-time budget: the multi-head teacher sits past the budget on the cost axis,
    # the single-head student it trains sits inside it
    ay, ax0, ax1 = 72.5, 6.0, 76.0
    arrow(ax, (ax0, ay), (ax1, ay), color=INK, lw=1.0, head=9)
    ax.text((ax0 + ax1) / 2, cap_y + 0.4, 'Inference cost per frame', fontsize=T_NOTE, color=GREY, ha='center', va='top')
    bxl = 41.0
    ax.plot([bxl, bxl], [ay + 0.9, 104.5], color=TEAL, lw=1.1, ls=(0, (3, 2)), zorder=1)   # stops just above the axis
    ax.text(bxl, 105.4, 'real-time budget', fontsize=T_NOTE, color=TEAL, ha='center', va='bottom')
    sz = 7.6; tcx = 61.0; dcy = 89.0
    for k, (dx, dy) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        attn(tcx + dx * (sz / 2 + 0.5), dcy + dy * (sz / 2 + 0.5), sz, k + 1)
    scx, ssz = 21.0, 11.5
    attn(scx, dcy, ssz, 9)
    arrow(ax, (tcx - sz - 2.0, dcy), (scx + ssz / 2 + 1.6, dcy), color=GREY, ls=(0, (3, 2)), head=9)
    ax.text(33.8, dcy + 1.0, 'distill', fontsize=T_NOTE, color=GREY, ha='center', va='bottom')
    ax.text(tcx, dcy - sz - 1.9, 'multi-head', fontsize=T_NOTE, color=GREY, ha='center', va='top')
    ax.text(scx, dcy - sz - 1.9, 'single-head', fontsize=T_NOTE, color=BLUE, ha='center', va='top')
    ax.text(tcx, dcy + sz + 1.8, 'Teacher', fontsize=T_LABEL, color=INK, ha='center', va='bottom')
    ax.text(scx, dcy + sz + 1.8, 'Student', fontsize=T_LABEL, color=BLUE, ha='center', va='bottom')
    ax.text(41.0, head_y, 'Distillation', fontsize=T_LABEL, color=INK, ha='center', va='baseline')

    # token pruning on a general image: the image is split into patch tokens; uninformative ones are dropped
    from skimage import data as skd
    # photograph by Eungjoo Lee (Winged Victory of Samothrace, Louvre); the plain wall makes the pruned tokens easy to see
    photo = plt.imread(os.path.join(os.path.dirname(__file__), 'sources', 'token-photo.jpg')).astype(float) / 255
    photo = np.clip(photo * 1.04, 0, 1)                                     # original colours, slightly lifted
    gx, gy = 7, 7
    ph_, pw_ = photo.shape[0] // gy, photo.shape[1] // gx
    photo = photo[:ph_ * gy, :pw_ * gx]
    g = photo @ np.array([0.299, 0.587, 0.114])
    from scipy.ndimage import gaussian_filter
    detail = np.abs(g - gaussian_filter(g, 6))                               # local detail: high on the statue, low on the wall
    score = np.array([[detail[b * ph_:(b + 1) * ph_, a * pw_:(a + 1) * pw_].mean() for a in range(gx)] for b in range(gy)])
    keep = score >= np.quantile(score, 0.55)
    ix0, iw = 88.0, 27.0
    ih = iw * photo.shape[0] / photo.shape[1]
    iy0 = cy0 - ih / 2
    shown = photo.copy()
    for b in range(gy):
        for a in range(gx):
            if not keep[b, a]:
                blk = shown[b * ph_:(b + 1) * ph_, a * pw_:(a + 1) * pw_]
                shown[b * ph_:(b + 1) * ph_, a * pw_:(a + 1) * pw_] = blk * 0.35 + 0.65 * np.array([0.975, 0.977, 0.98])
    ax.imshow(shown, extent=(ix0, ix0 + iw, iy0, iy0 + ih), zorder=2)
    tw_, th_ = iw / gx, ih / gy
    for a in range(gx + 1):
        ax.plot([ix0 + a * tw_] * 2, [iy0, iy0 + ih], color='white', lw=0.45, alpha=0.85, zorder=3)
    for b in range(gy + 1):
        ax.plot([ix0, ix0 + iw], [iy0 + b * th_] * 2, color='white', lw=0.45, alpha=0.85, zorder=3)
    ax.text(ix0 + iw / 2, cy0 - 14.6, 'image tokens', fontsize=T_NOTE, color=GREY, ha='center', va='top')
    # the kept tokens, lined up as the shorter sequence the model processes
    kept = [(b, a) for b in range(gy) for a in range(gx) if keep[b, a]]
    cols = 6
    kw = 3.1; gap = 0.5
    rows = int(np.ceil(len(kept) / cols))
    kx0 = ix0 + iw + 6.5
    ky_top = cy0 + (rows * (kw * th_ / tw_ + gap) - gap) / 2
    arrow(ax, (ix0 + iw + 1.4, cy0), (kx0 - 1.4, cy0), head=9, lw=1.0)
    for n_, (b, a) in enumerate(kept):
        r_, c_ = divmod(n_, cols)
        kh = kw * th_ / tw_
        x_ = kx0 + c_ * (kw + gap); y_ = ky_top - (r_ + 1) * kh - r_ * gap
        ax.imshow(photo[b * ph_:(b + 1) * ph_, a * pw_:(a + 1) * pw_], extent=(x_, x_ + kw, y_, y_ + kh), zorder=3)
    ax.text(kx0 + (cols * (kw + gap) - gap) / 2, cy0 - 14.6, 'kept tokens', fontsize=T_NOTE, color=BLUE, ha='center', va='top')
    sub(119.0, 'Token pruning', 'fewer image tokens')

    if os.environ.get('SHIFT_PANEL', 'tsne') == 'conf':
        # ── distribution shift: accuracy and confidence of the same classifier as the images degrade (severity 0-5).
        #    ViT-B/16 features + logistic regression fit on clean digits; computed by sources/shift_eval_digits.py.
        ax = axs
        import json as _json
        R = _json.load(open(os.path.join(os.path.dirname(__file__), 'sources', 'shift-eval-digits.json')))
        T = _json.load(open(os.path.join(os.path.dirname(__file__), 'sources', 'tsne-digits-shift.json')))
        sev = np.array(R['sev']); acc = np.array(R['acc']); conf = np.array([R['rc'][str(k)]['conf'] for k in sev])
        x0, x1, y0, y1 = 12, 58, 22, 50
        X = lambda v: x0 + v / 5 * (x1 - x0); Y = lambda v: y0 + (v - .2) / .8 * (y1 - y0)
        for g in (.2, .6, 1.0):
            ax.plot([x0, x1], [Y(g), Y(g)], color=RULE, lw=.8, zorder=1)
            ax.text(x0 - 1.6, Y(g), f'{int(g*100)}%', fontsize=T_NOTE, color=GREY, ha='right', va='center')
        ax.plot([x0, x1], [Y(1/3), Y(1/3)], color=MID, lw=.8, ls=(0, (2, 2)), zorder=1)
        ax.text(x1 + 1.5, Y(1/3) - 2.6, 'chance', fontsize=T_NOTE, color=GREY, ha='left', va='center')
        ax.plot(X(sev), Y(conf), color=AMBER, lw=1.6, zorder=3); ax.scatter(X(sev), Y(conf), s=14, color=AMBER, zorder=4)
        ax.plot(X(sev), Y(acc), color=BLUE, lw=1.6, zorder=3); ax.scatter(X(sev), Y(acc), s=14, color=BLUE, zorder=4)
        ax.text(X(5) + 1.5, Y(conf[-1]), 'confidence', fontsize=T_NOTE, color=AMBER_D, ha='left', va='center')
        ax.text(X(5) + 1.5, Y(acc[-1]) + 1.6, 'accuracy', fontsize=T_NOTE, color=BLUE, ha='left', va='center')
        from scipy.ndimage import gaussian_filter as _gf
        base = 1 - np.array(T['ex_src']['3'])
        rr = np.random.default_rng(5)
        for k in range(6):
            b = [0, .4, .7, .9, 1.1, 1.4][k]; a = [1, .85, .7, .55, .45, .35][k]; nz = [0, .04, .08, .12, .16, .2][k]
            im = (_gf(base, b) if b else base) * a + rr.normal(0, nz, base.shape); im = np.clip(1 - im, 0, 1)
            w = 3.8; ax.imshow(im, cmap='gray', vmin=0, vmax=1, extent=(X(k) - w / 2, X(k) + w / 2, 12.5, 12.5 + w), zorder=3, interpolation='nearest')
        ax.text((x0 + x1) / 2, 8.6, 'image degradation \u2192', fontsize=T_NOTE, color=GREY, ha='center', va='center')
    elif os.environ.get('SHIFT_PANEL', 'tsne') == 'rc':
        ax = axs
        import json as _json
        R = _json.load(open(os.path.join(os.path.dirname(__file__), 'sources', 'shift-eval-digits.json')))
        x0, x1, y0, y1 = 12, 70, 18, 50
        X = lambda v: x0 + v * (x1 - x0); Y = lambda v: y0 + v / .7 * (y1 - y0)
        ax.plot([x0, x1], [y0, y0], color=INK, lw=.9); ax.plot([x0, x0], [y0, y1], color=INK, lw=.9)
        for k, col, nm in (('0', BLUE, 'clean'), ('3', TEAL, 'degraded'), ('5', AMBER, 'severe')):
            cv = np.array(R['rc'][k]['cov']); rk = np.array(R['rc'][k]['risk'])
            ax.plot(X(cv), Y(rk), color=col, lw=1.6); ax.text(X(1) + 1.5, Y(rk[-1]), nm, fontsize=T_NOTE, color=col, va='center')
        ax.text((x0 + x1) / 2, 12, 'coverage (share of cases accepted)', fontsize=T_NOTE, color=GREY, ha='center')
        ax.text(x0 - 2, (y0 + y1) / 2, 'error', fontsize=T_NOTE, color=GREY, ha='right', va='center')
    elif os.environ.get('SHIFT_PANEL', 'tsne') == 'tsne':
        # ── distribution shift (bottom right): a real t-SNE of ViT-B/16 class-token features, handwritten digits 0, 3, 7
        #    (scikit-learn). Left, clean images: the three digits form separate clusters. Right, other images of the same
        #    digits, blurred, noisier and lower in contrast: the same model's features mix them. Below each, the accuracy
        #    of a nearest-centroid classifier fit on clean features. Computed by sources/tsne_digits_shift.py.
        ax = axs
        import json as _json
        T = _json.load(open(os.path.join(os.path.dirname(__file__), 'sources', 'tsne-digits-shift.json')))
        E = np.array(T['xy']); cl = np.array(T['cls']); dm = np.array(T['dom'])
        ccol = {0: BLUE, 3: AMBER, 7: TEAL}
        def thumb(img, x, y, w=3.9, col=INK):
            ax.imshow(np.array(img), cmap='gray', vmin=0, vmax=1, extent=(x, x + w, y, y + w), zorder=4, interpolation='nearest')
            ax.add_patch(Rectangle((x, y), w, w, fc='none', ec=col, lw=.8, zorder=5))
        for d, x0, name, acc, ex in ((0, 6, 'Clean', '96%', 'ex_src'), (1, 45, 'Degraded', '38%', 'ex_tgt')):
            bw, bh, by0 = 33, 27, 20.5
            ax.add_patch(Rectangle((x0, by0), bw, bh, fc=LIGHT, ec='none', zorder=1))
            P = E[dm == d]; lo, hi = P.min(0), P.max(0); pad = 3.2
            sx = (bw - 2 * pad) / (hi[0] - lo[0]); sy = (bh - 2 * pad) / (hi[1] - lo[1])
            for c in (0, 3, 7):
                Q = P[cl[dm == d] == c]
                kw = dict(s=12, color=ccol[c], lw=0) if d == 0 else dict(s=12, facecolors=ccol[c], edgecolors='white', lw=.4)
                ax.scatter(x0 + pad + (Q[:, 0] - lo[0]) * sx, by0 + pad + (Q[:, 1] - lo[1]) * sy, zorder=3, **kw)
            ax.text(x0, by0 + bh + 3.3, name, fontsize=T_LABEL, color=INK, ha='left', va='center')
            for j, c in enumerate((0, 3, 7)):
                thumb(T[ex][str(c)], x0 + bw - 3 * 3.9 - 2 * 1.0 + j * 4.9, by0 + bh + 1.3, col=ccol[c])
            ax.text(x0 + bw / 2, by0 - 3.6, f'accuracy {acc}', fontsize=T_NOTE, color=INK if d else GREY, ha='center', va='center')
        ax.text(41.5, 10.4, 'ViT-B/16 features, t-SNE', fontsize=T_NOTE, color=GREY, ha='center', va='center')
    else:
        # ── distribution shift (bottom right): covariate shift in a learned feature space. Two classes, a boundary
        #    fitted on the source domain, and the same classes after the shift; target points that land on the wrong
        #    side of the source boundary are the errors the shift causes. Illustrative points (seeded), not measured.
        ax = axs
        rs = np.random.default_rng(11)
        X = lambda v: 10 + (v + 3.2) / 7.2 * 66          # feature axis 1 -> panel x
        Y = lambda v: 20 + (v + 2.4) / 5.2 * 34          # feature axis 2 -> panel y
        def cloud(cx, cy, n, sx=.42, sy=.42):
            return np.c_[rs.normal(cx, sx, n), rs.normal(cy, sy, n)]
        srcA, srcB = cloud(-1.3, .9, 16), cloud(.2, -.9, 16)
        th = np.deg2rad(30); R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        shift = np.array([1.55, .55])
        tgtA, tgtB = cloud(-1.3, .9, 16) @ R.T + shift, cloud(.2, -.9, 16) @ R.T + shift
        # linear boundary fitted on source (perpendicular bisector of the class means)
        mA, mB = srcA.mean(0), srcB.mean(0); w = mA - mB; c = (mA + mB) / 2
        side = lambda P: (P - c) @ w                       # > 0: predicted class A
        u = np.array([-w[1], w[0]]) / np.hypot(*w)
        t = np.linspace(-3.0, 3.0, 2); L = c + np.outer(t, u)
        ax.plot(X(L[:, 0]), Y(L[:, 1]), color=INK, lw=1.2, zorder=2)
        for P, col in ((srcA, BLUE), (srcB, AMBER)):
            ax.scatter(X(P[:, 0]), Y(P[:, 1]), s=13, color=col, lw=0, zorder=3)
        for P, col, isA in ((tgtA, BLUE, True), (tgtB, AMBER, False)):
            wrong = (side(P) > 0) != isA
            ax.scatter(X(P[~wrong, 0]), Y(P[~wrong, 1]), s=15, facecolors='white', edgecolors=col, lw=1.1, zorder=3)
            ax.scatter(X(P[wrong, 0]), Y(P[wrong, 1]), s=15, facecolors='white', edgecolors=col, lw=1.1, zorder=3)
            ax.scatter(X(P[wrong, 0]), Y(P[wrong, 1]), s=58, facecolors='none', edgecolors=INK, lw=.8, zorder=4)
        arrow(ax, (X(-1.0), Y(1.95)), (X(.35), Y(2.3)), color=GREY, head=8, rad=-.25)
        ax.text(X(-.35), Y(2.55), 'shift', fontsize=T_NOTE, color=GREY, ha='center', va='bottom')
        tip = L[np.argmax(L[:, 1])]; ax.text(X(tip[0]) + 1.6, Y(tip[1]) + 3.2, 'source\nboundary', fontsize=T_NOTE, color=INK, ha='left', va='top', linespacing=1.05)
        # key and the assumption that defines covariate shift
        ky = 10.5
        ax.scatter([10], [ky], s=13, color=INK, lw=0); ax.text(12.2, ky, 'source', fontsize=T_NOTE, color=GREY, va='center')
        ax.scatter([31], [ky], s=15, facecolors='white', edgecolors=INK, lw=1.1); ax.text(33.2, ky, 'target', fontsize=T_NOTE, color=GREY, va='center')
        ax.scatter([52], [ky], s=58, facecolors='none', edgecolors=INK, lw=.8); ax.text(54.6, ky, 'error', fontsize=T_NOTE, color=GREY, va='center')

    # ── test-time adaptation (bottom left)
    ax = axr
    # one outdoor scene (public-domain photo shipped with scikit-image) under three weather conditions
    from skimage import data as skdata, transform as sktf
    scene = mute(sktf.resize(skdata.rocket().astype(float)[40:427, 0:640] / 255, (156, 204), anti_aliasing=True))
    rng_w = np.random.default_rng(3)
    def fog(im):
        return im * 0.45 + 0.55 * np.array([0.84, 0.85, 0.87])
    def rain(im):
        im = im * 0.62 + 0.38 * np.array([0.55, 0.58, 0.62])
        out = im.copy(); h, w = im.shape[:2]
        for _ in range(170):
            y, x = rng_w.integers(0, h - 9), rng_w.integers(0, w - 4)
            for t_ in range(8):
                out[y + t_, min(w - 1, x + t_ // 3)] = out[y + t_, min(w - 1, x + t_ // 3)] * 0.4 + 0.6
        return out
    looks = [('Clear', scene), ('Fog', fog(scene)), ('Rain', rain(scene))]
    fw_, fh_, gap_ = 10.4, 8.0, 0.9
    for k, (nm, img) in enumerate(looks):
        fx = 4.5 + k * (fw_ + gap_)
        ax.imshow(np.clip(img, 0, 1), extent=(fx, fx + fw_, 28.0, 28.0 + fh_), zorder=2, aspect='auto')
        ax.add_patch(Rectangle((fx, 28.0), fw_, fh_, fc='none', ec=RULE, lw=0.6, zorder=3))
        ax.text(fx + fw_ / 2, 26.8, nm, fontsize=T_NOTE, color=GREY, ha='center', va='top')
    ax.text(4.5 + 1.5 * fw_ + gap_, 19.6, 'Unlabeled test data', fontsize=T_NOTE, color=GREY, ha='center', va='top')
    arrow(ax, (37.6, 32.0), (40.6, 32.0), head=8, lw=1.1)
    ax.add_patch(FancyBboxPatch((41, 26), 17, 12, boxstyle='round,pad=0,rounding_size=1.4', fc=BLUE_L, ec=BLUE, lw=1.1))
    ax.text(49.5, 32, 'Model', fontsize=T_LABEL, color=BLUE, ha='center', va='center')
    ax.add_patch(FancyArrowPatch((54.5, 38.6), (44.5, 38.6), connectionstyle='arc3,rad=1.25', arrowstyle='-|>',
                                 mutation_scale=9, lw=1.1, color=BLUE))
    ax.text(49.5, 47.2, 'adapt', fontsize=T_LABEL, color=BLUE, ha='center', va='bottom')
    arrow(ax, (58.6, 32.0), (63.0, 32.0), head=9, lw=1.1)
    ax.text(63.8, 32.0, 'Predict', fontsize=T_LABEL, color=INK, ha='left', va='center')
    ax.text(49.5, 22.6, 'no labels', fontsize=T_NOTE, color=GREY, ha='center', va='top')

    save(fig, 'overview-reliable.svg')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    fig_multimodal(); fig_medical(); fig_reliable()
    print('saved to', OUT)
