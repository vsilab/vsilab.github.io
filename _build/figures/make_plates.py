"""Pictures for the Research page: every line of work in a direction shown at one size (3:2), on one grid.

Photographs and data come from real sources; diagram panels are cut from the overview figures drawn by
make_figures.py, rendered here at 300 dpi into a temporary folder (the overview SVGs in assets/figures are not touched).

  assets/research/works/*.webp
Run from the repository root:  python3 _build/figures/make_plates.py
"""
import os, json, sys, tempfile
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
OUT = os.path.join(ROOT, 'assets', 'research', 'works'); os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(HERE, 'sources')
W, H = 960, 640                                   # every tile: 3:2, shown at about 410 px wide (2x for sharp screens)
AMBER = np.array([238, 154, 69.])


def save(im, name):
    im.convert('RGB').save(os.path.join(OUT, name + '.webp'), quality=88)


PANEL_SCALE = .595                                 # one scale for every diagram panel, so their type matches


def on_white(im, s=PANEL_SCALE):
    """A diagram panel centred on a white 3:2 tile, at the common scale."""
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    c = Image.new('RGB', (W, H), (255, 255, 255)); c.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    return c


# ── diagram panels from the overview figures (300 dpi; boxes in 800 x 700 units, i.e. pixels / 3)
tmp = tempfile.mkdtemp()
os.environ['FIG_PNG'] = tmp; os.environ['FIG_DPI'] = '300'; os.environ['SHIFT_PANEL'] = 'tsne'
import make_figures as mf
mf.OUT = tmp
mf.fig_multimodal(); mf.fig_medical(); mf.fig_reliable()
panels = {
    'multimodal-inputs':    ('overview-multimodal.png', (0, 62, 465, 342)),
    'deferral':             ('overview-multimodal.png', (512, 62, 800, 322)),
    'retinal-grading':      ('overview-medical.png', (10, 62, 270, 335)),
    'brain-connectivity':   ('overview-medical.png', (540, 62, 790, 362)),
    'endoscope-motion':     ('overview-medical.png', (280, 440, 535, 665)),
    'human-pose':           ('overview-medical.png', (548, 440, 790, 690)),
    'distillation':         ('overview-reliable.png', (18, 98, 395, 330)),
    'test-time-adaptation': ('overview-reliable.png', (15, 425, 400, 630)),
}
for name, (f, (x0, y0, x1, y1)) in panels.items():
    im = Image.open(os.path.join(tmp, f)).convert('RGB').crop((x0 * 3, y0 * 3, x1 * 3, y1 * 3))
    assert im.width * PANEL_SCALE <= W and im.height * PANEL_SCALE <= H, name
    save(on_white(im), name)

# ── robot retrieval: the four steps as one strip (full width of the grid)
fr = [Image.open(os.path.join(SRC, f'retrieval-{k}.png')).convert('RGB') for k in range(1, 5)]
fh = 356; fr = [f.resize((round(f.width * fh / f.height), fh), Image.LANCZOS) for f in fr]
gap = 16; strip = Image.new('RGB', (sum(f.width for f in fr) + gap * 3, fh), (255, 255, 255)); x = 0
for f in fr: strip.paste(f, (x, 0)); x += f.width + gap
save(strip, 'retrieval')
fw = 470; fr2 = [Image.open(os.path.join(SRC, f'retrieval-{k}.png')).convert('RGB') for k in range(1, 5)]
fr2 = [f.resize((fw, round(f.height * fw / f.width)), Image.LANCZOS) for f in fr2]; fh2 = max(f.height for f in fr2)
sq = Image.new('RGB', (fw * 2 + gap - 2, fh2 * 2 + gap - 2), (255, 255, 255))      # the same four steps, 2 x 2, for phones
for k, f in enumerate(fr2): sq.paste(f, ((k % 2) * (fw + gap - 2), (k // 2) * (fh2 + gap - 2)))
save(sq, 'retrieval-2x2')

# ── OCT: the scan around the fovea, annotated layer boundaries in amber (NR206, healthy eye)
scan = np.array(Image.open(os.path.join(SRC, 'nr206-normal129.png')).convert('L')).astype(float)
lab = np.array(Image.open(os.path.join(SRC, 'nr206-normal129-labels.png')).convert('RGB')).astype(int)
r0, r1, c0 = 40, 340, 165; c1 = c0 + (r1 - r0) * 3 // 2
scan, lab = scan[r0:r1, c0:c1], lab[r0:r1, c0:c1]
k = H // scan.shape[0]
big = np.array(Image.fromarray(scan.astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(float)
key = lab[..., 0] * 65536 + lab[..., 1] * 256 + lab[..., 2]
keyb = np.array(Image.fromarray(key.astype(np.int32)).resize((W, H), Image.NEAREST))
edge = np.zeros(keyb.shape, bool); edge[1:] |= keyb[1:] != keyb[:-1]; edge[:-1] |= edge[1:].copy()
rgb = np.dstack([big] * 3); rgb[edge] = rgb[edge] * .15 + AMBER * .85
save(Image.fromarray(rgb.clip(0, 255).astype(np.uint8)), 'retinal-layers')

# ── indoor SLAM map (TurtleBot4, online Gaussian splatting), centre cut to 3:2
sl = Image.open(os.path.join(ROOT, 'assets', 'home', 'scene-slam.webp')).convert('RGB')
cw = sl.height * 3 // 2; sx = (sl.width - cw) // 2
save(sl.crop((sx, 0, sx + cw, sl.height)).resize((W, H), Image.LANCZOS), 'indoor-slam')

# ── token pruning: the photograph as patch tokens, and what a ViT-B/16 kept (EViT-style run in _build/pruning)
import yaml
R = yaml.safe_load(open(os.path.join(ROOT, '_data', 'research.yml')))
tk = [d for d in R['directions'] if (d.get('banner') or {}).get('tokens')][0]['banner']['tokens']
st = np.array(tk['stage']).reshape(16, 12)
ph_w, ph_h = (W - 20) // 2, H
src = Image.open(os.path.join(ROOT, 'assets', 'home', 'tokens-victory.webp')).convert('RGB').resize((ph_w, ph_h), Image.LANCZOS)
def grid(a):
    for r in range(1, 16): a[round(r * ph_h / 16)] = a[round(r * ph_h / 16)] * .55 + 255 * .45
    for c in range(1, 12): a[:, round(c * ph_w / 12)] = a[:, round(c * ph_w / 12)] * .55 + 255 * .45
    return a
full = grid(np.array(src).astype(float))
kept = np.array(src).astype(float)
for r in range(16):
    for c in range(12):
        if st[r, c] > 0:
            ys, ye = round(r * ph_h / 16), round((r + 1) * ph_h / 16); xs, xe = round(c * ph_w / 12), round((c + 1) * ph_w / 12)
            kept[ys:ye, xs:xe] = kept[ys:ye, xs:xe] * .38 + 12 * .62
kept = grid(kept)
tile = Image.new('RGB', (W, H), (255, 255, 255))
tile.paste(Image.fromarray(full.clip(0, 255).astype(np.uint8)), (0, 0))
tile.paste(Image.fromarray(kept.clip(0, 255).astype(np.uint8)), (W - ph_w, 0))
save(tile, 'token-pruning')

# ── distribution shift: accuracy and confidence as the images degrade (real run, sources/shift_eval_digits.py)
import matplotlib.pyplot as plt
E = json.load(open(os.path.join(SRC, 'shift-eval-digits.json')))
sev = np.array(E['sev']); acc = np.array(E['acc']); conf = np.array([E['rc'][str(s)]['conf'] for s in sev])
fig, ax = plt.subplots(figsize=(6, 4))
fig.subplots_adjust(left=.14, right=.78, top=.90, bottom=.21)
for g in (.4, .6, .8, 1.0): ax.axhline(g, color=mf.RULE, lw=.7, zorder=0)
ax.axhline(1 / 3, color=mf.MID, lw=.8, ls=(0, (2, 2)), zorder=0)
ax.plot(sev, conf, color=mf.AMBER, lw=1.8, marker='o', ms=4, zorder=3)
ax.plot(sev, acc, color=mf.BLUE, lw=1.8, marker='o', ms=4, zorder=3)
ax.text(5.2, conf[-1], 'confidence', color=mf.AMBER_D, fontsize=mf.T_NOTE * 1.12, va='center', clip_on=False)
ax.text(5.2, acc[-1] + .035, 'accuracy', color=mf.BLUE, fontsize=mf.T_NOTE * 1.12, va='center', clip_on=False)
ax.text(5.2, 1 / 3 - .045, 'chance', color=mf.GREY, fontsize=mf.T_NOTE * 1.12, va='center', clip_on=False)
ax.set_xlim(-.2, 5.2); ax.set_ylim(.28, 1.03)
ax.set_yticks([.4, .6, .8, 1.0]); ax.set_yticklabels(['40%', '60%', '80%', '100%'])
ax.set_xticks(range(6)); ax.set_xticklabels(['clean', '1', '2', '3', '4', '5'])
ax.set_xlabel('image degradation', fontsize=mf.T_NOTE * 1.12, color=mf.GREY, labelpad=7)
ax.tick_params(length=0, labelsize=mf.T_NOTE * 1.12, colors=mf.GREY, pad=6)
for s_ in ax.spines.values(): s_.set_visible(False)
p = os.path.join(tmp, 'chart.png'); fig.savefig(p, dpi=W / 6, facecolor='white'); plt.close(fig)
save(Image.open(p).resize((W, H), Image.LANCZOS), 'distribution-shift')
print('works saved to', OUT)
