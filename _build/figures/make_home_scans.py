#!/usr/bin/env python3
"""Home slide II: the fundus photograph and the connectome.
  med-fundus      IDRiD_46 (CC BY 4.0, doi 10.21227/H25W98), an eye with diabetic retinopathy
  med-connectome  one person's T1-weighted MRI (C. Rorden, niivue-images, CC BY-NC 4.0) with region coordinates carried over
                  from MNI space by registration; the edges are illustrative, as in brain-connectivity
Run from the repository root:  python3 _build/figures/make_home_scans.py"""
import json, os
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources'); H = 'assets/home/'

ph = np.asarray(Image.open(os.path.join(S, 'idrid46.jpg')).resize((760, 760), Image.LANCZOS))
yy, xx = np.mgrid[-1:1:760j, -1:1:760j]
a = (np.clip((.995 - np.hypot(xx, yy)) * 190, 0, 1) * 255).astype(np.uint8)
Image.fromarray(np.dstack([ph, a]), 'RGBA').save(H + 'med-fundus.webp', quality=88)

mri = plt.imread(os.path.join(S, 't1-axial.png')); info = json.load(open(os.path.join(S, 't1-rois.json'))); h, w = info['shape']
fig = plt.figure(figsize=(w / 200, h / 200), dpi=400); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off'); fig.patch.set_alpha(0)
ax.imshow(np.dstack([mri[..., :3] * .72, mri[..., 3]]), extent=(0, w, 0, h), interpolation='lanczos'); ax.set_xlim(0, w); ax.set_ylim(0, h)
C = {'DefaultMode': '#b9c8ec', 'Visual': '#8fd0b4', 'Auditory': '#f0c08a', 'FrontoParietal': '#ffffff'}
rois = [r for r in info['rois'] if r['net'] in C]
for net, c in C.items():
    P = np.array([(r['i'] + .5, r['j'] + .5) for r in rois if r['net'] == net]); E = set()
    for k in range(len(P)):
        for q in np.argsort(np.hypot(*(P - P[k]).T))[1:3]: E.add((min(k, q), max(k, q)))
    for k, q in E:
        ax.plot(*zip(P[k], P[q]), color='#0b0d10', lw=2.0, alpha=.5, zorder=2); ax.plot(*zip(P[k], P[q]), color=c, lw=.95, zorder=3)
    ax.plot(P[:, 0], P[:, 1], 'o', ms=3.4, mfc=c, mec='#0b0d10', mew=.5, zorder=5)
fig.canvas.draw(); Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).save(H + 'med-connectome.webp', quality=90)
