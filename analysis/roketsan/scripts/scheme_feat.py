"""Aggregate crop detections per possession -> shape features. usage: scheme_feat.py dc.json meta.json def_team out.json"""
import sys, os, json, numpy as np, collections
sys.path.insert(0, os.path.dirname(__file__))
import positions as P
DC, META, DT, OUT = sys.argv[1:5]
OT = 'AB' if DT == 'BIL' else 'BIL'
meta = {int(k): v for k, v in json.load(open(META)).items()}
SB = {round(r['t']): r.get('clk') for r in json.load(open(os.path.join(os.path.dirname(__file__), '..', 'work', 'sb.json')))}
def running(t):
    a, b = SB.get(round(t) - 1), SB.get(round(t) + 1)
    return a is not None and b is not None and b < a
meta = {k: [t for t in v if running(t)] for k, v in meta.items()}
fr = {}
for r in json.load(open(DC)):
    H, c = P.H_at(r['t'])
    if H is None: continue
    Hi = np.linalg.inv(H); D, O = [], []
    for d in r['d']:
        if d['k'] != 0 or d['c'] < 0.25 or d['f'] is None: continue
        x0, y0, x1, y1 = d['b']
        if y1 >= 352: continue
        fx, fy = (x0 + x1) / 2, y1 - 0.02*(y1 - y0)
        if fy > 312 and 95 < fx < 540: continue
        p = Hi @ np.array([fx, fy, 1.0]); X, Y = p[0]/p[2], p[1]/p[2]
        if abs(X) > 14.6 or abs(Y) > 7.9: continue
        tm = P.team_of(d['f'], y1 - y0)
        dd, ll = (X + 14, -Y) if r['side'] == 'L' else (14 - X, Y)
        if dd > 12.5: continue
        if tm == DT: D.append((dd, ll))
        elif tm == OT: O.append((dd, ll))
    fr[r['t']] = (np.array(D).reshape(-1, 2), np.array(O).reshape(-1, 2))
Z = {'top': lambda d, l: (d >= 7.0) & (d < 10.8) & (abs(l) < 2.6), 'mid': lambda d, l: (d >= 4.0) & (d < 7.0) & (abs(l) < 2.0),
     'wing': lambda d, l: (d >= 3.5) & (d < 8.0) & (abs(l) >= 3.0) & (abs(l) < 7.0), 'low': lambda d, l: (d < 3.2) & (abs(l) < 3.5)}
res = {}
for k, ts in meta.items():
    F = [fr[t] for t in ts if t in fr]
    F = [f for f in F if len(f[0]) >= 3]
    if len(F) < 2: res[k] = {'nf': len(F)}; continue
    occ = collections.Counter(); nn = []; stack = 0; wings2 = 0
    for D, O in F:
        d, l = D[:, 0], D[:, 1]
        for z, fn in Z.items(): occ[z] += int(fn(d, l).any())
        stack += int(Z['top'](d, l).any() and Z['mid'](d, l).any())
        wl = Z['wing'](d, l); wings2 += int((l[wl] > 0).any() and (l[wl] < 0).any())
        if len(O): nn += list(np.min(np.linalg.norm(D[:, None] - O[None], axis=2), axis=1))
    n = len(F)
    res[k] = {'nf': n, 'nD': round(float(np.mean([len(f[0]) for f in F])), 1), 'nO': round(float(np.mean([len(f[1]) for f in F])), 1),
              **{z: round(occ[z] / n, 2) for z in Z}, 'stack': round(stack / n, 2), 'wings2': round(wings2 / n, 2),
              'nn': round(float(np.median(nn)), 2) if nn else None}
json.dump(res, open(OUT, 'w'))
print(len(res))
