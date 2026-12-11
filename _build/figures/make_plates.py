"""Plates for the Research page: one restrained picture per direction, made from real data.

  oct-layers.webp       NR206 B-scan (healthy eye) with its annotated layer boundaries drawn in amber
  pruned-statue.webp    the statue photograph with the patches a ViT-B/16 dropped (EViT-style run) dimmed
  shift-confidence.svg  accuracy and confidence of a classifier on ViT-B/16 features as digit images degrade
Run from the repository root:  python3 _build/figures/make_plates.py
"""
import os, json, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import make_figures as mf
import matplotlib.pyplot as plt
OUT = os.path.join(ROOT, 'assets', 'research'); os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(HERE, 'sources')

# OCT with annotated boundaries
scan = np.array(Image.open(os.path.join(SRC, 'nr206-normal129.png')).convert('L'))[76:267]
lab = np.array(Image.open(os.path.join(SRC, 'nr206-normal129-labels.png')).convert('RGB'))[76:267]
k = 2
big = np.array(Image.fromarray(scan).resize((scan.shape[1] * k, scan.shape[0] * k), Image.BICUBIC)).astype(float)
labk = np.repeat(np.repeat(lab, k, 0), k, 1)
labk = labk.astype(int); key = labk[..., 0] * 65536 + labk[..., 1] * 256 + labk[..., 2]
edge = np.zeros(key.shape, bool); edge[1:] |= key[1:] != key[:-1]
rgb = np.dstack([big] * 3)
amber = np.array([238, 154, 69.])
rgb[edge] = rgb[edge] * .1 + amber * .9
Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, 'oct-layers.webp'), quality=88)

# statue with pruned patches dimmed (stages from the real run in _build/pruning)
import yaml
R = yaml.safe_load(open(os.path.join(ROOT, '_data', 'research.yml')))
tk = [d for d in R['directions'] if (d.get('banner') or {}).get('tokens')][0]['banner']['tokens']
st = np.array(tk['stage']).reshape(16, 12)
im = Image.open(os.path.join(ROOT, 'assets', 'home', 'tokens-victory.webp')).convert('RGB')
im = np.array(im.resize((720, 960), Image.LANCZOS)).astype(float)
ph, pw = 960 // 16, 720 // 12
for r in range(16):
    for c in range(12):
        if st[r, c] > 0:
            im[r*ph:(r+1)*ph, c*pw:(c+1)*pw] = im[r*ph:(r+1)*ph, c*pw:(c+1)*pw] * .38 + 12 * .62
for r in range(1, 16): im[r*ph, :] = im[r*ph, :] * .6 + 255 * .4
for c in range(1, 12): im[:, c*pw] = im[:, c*pw] * .6 + 255 * .4
Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, 'pruned-statue.webp'), quality=86)

# accuracy and confidence under degradation
E = json.load(open(os.path.join(SRC, 'shift-eval-digits.json')))
sev = np.array(E['sev']); acc = np.array(E['acc']); conf = np.array([E['rc'][str(s)]['conf'] for s in sev])
fig, ax = plt.subplots(figsize=(5.6, 4.0))
fig.subplots_adjust(left=.14, right=.80, top=.93, bottom=.22)
for g in (.4, .6, .8, 1.0): ax.axhline(g, color=mf.RULE, lw=.7, zorder=0)
ax.axhline(1 / 3, color=mf.MID, lw=.8, ls=(0, (2, 2)), zorder=0)
ax.plot(sev, conf, color=mf.AMBER, lw=1.6, marker='o', ms=3.6, zorder=3)
ax.plot(sev, acc, color=mf.BLUE, lw=1.6, marker='o', ms=3.6, zorder=3)
ax.text(5.18, conf[-1], 'confidence', color=mf.AMBER_D, fontsize=mf.T_NOTE, va='center', clip_on=False)
ax.text(5.18, acc[-1] + .03, 'accuracy', color=mf.BLUE, fontsize=mf.T_NOTE, va='center', clip_on=False)
ax.text(5.18, 1 / 3 - .05, 'chance', color=mf.GREY, fontsize=mf.T_NOTE, va='center', clip_on=False)
ax.set_xlim(-.2, 5.2); ax.set_ylim(.28, 1.03)
ax.set_yticks([.4, .6, .8, 1.0]); ax.set_yticklabels(['40%', '60%', '80%', '100%'])
ax.set_xticks(range(6)); ax.set_xticklabels(['clean', '1', '2', '3', '4', '5'])
ax.set_xlabel('image degradation', fontsize=mf.T_NOTE, color=mf.GREY, labelpad=6)
ax.tick_params(length=0, labelsize=mf.T_NOTE, colors=mf.GREY, pad=5)
for s_ in ax.spines.values(): s_.set_visible(False)
ax.set_facecolor('none'); fig.patch.set_alpha(0)
mf.OUT = OUT; mf.save(fig, 'shift-confidence.svg')
print('plates saved to', OUT)
