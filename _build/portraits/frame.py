"""Portrait framing for the Team page. For each photo, the head size and eye position (from keypoints and a face box,
measured once and stored in faces.json) give a zoom s >= 1 and an anchor p in [0, 1] per axis, so that heads appear at
about the same size with the eyes at about the same height. The page applies them with CSS (transform: scale(s),
transform-origin: p) -- the photo files are not changed. Run: python3 _build/portraits/frame.py"""
import json, os, numpy as np
HERE = os.path.dirname(__file__)
F = json.load(open(os.path.join(HERE, 'faces.json')))
W, H = 640, 800                                   # every photo is 4:5, like the frame
T, TY, TX, SMAX = .46, .415, .5, 1.9              # head width / frame width, eye height from top, eye x, largest zoom

def head(f):
    v = [f['ears']] + ([f['face'][2] / 1.19] if f.get('face') else []) + [f['d_eye'] / .43]
    return float(np.median(v))

def solve(f):
    hs = head(f) / W; ax, ay = f['eye'][0] / W, f['eye'][1] / H
    best = None
    for s in np.arange(1, SMAX + 1e-9, .005):
        def place(a, t):
            if s == 1: return 0.5, a
            p = min(1, max(0, (t - s * a) / (1 - s)))
            return p, p + s * (a - p)
        px, ex = place(ax, TX); py, ey = place(ay, TY)
        cost = ((s * hs - T) / (.08 * T)) ** 2 + ((ey - TY) / .02) ** 2 + ((ex - TX) / .06) ** 2
        if best is None or cost < best[0]: best = (cost, s, px, py, s * hs, ex, ey)
    return best

out = {}
for name, f in sorted(F.items()):
    if name.startswith('eungjoo-lee'): continue     # the professor's photo keeps its own framing
    c, s, px, py, hs, ex, ey = solve(f)
    out[name] = {'s': round(s, 3), 'px': round(px * 100, 1), 'py': round(py * 100, 1)}
    print(f'{name:28s} head {head(f) / W:.2f} -> {hs:.2f}  eye y {f["eye"][1] / H:.3f} -> {ey:.3f}  x {f["eye"][0] / W:.2f} -> {ex:.2f}  s {s:.3f}')
json.dump(out, open(os.path.join(HERE, '..', '..', '_data', 'portrait-framing.json'), 'w'), indent=1)
