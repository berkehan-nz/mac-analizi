"""Read score / period / game clock from new-video strips using glyph templates learned on the previous video.
usage: digits2.py old_strips.npz old_ocr.json new_strips.npz out.json"""
import numpy as np, cv2, json, sys, re
from collections import defaultdict
F = {'A': (218, 250, 15, 34), 'B': (369, 402, 15, 34), 'P': (413, 437, 15, 34), 'CLK': (438, 492, 15, 34)}
def present(s):
    nb = s[18:33, 110:210].reshape(-1, 3).mean(0); bk = s[18:33, 260:360].reshape(-1, 3).mean(0)
    return bool(nb[0] > 95 and nb[0] - nb[1] > 8 and bk[2] - bk[0] > 15)
def glyphs(crop, thr=160, minh=9):
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY); b = (g > thr).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    comps = sorted([list(st[k]) for k in range(1, n) if st[k][3] >= minh and st[k][4] >= 10], key=lambda s: s[0])
    merged = []
    for x, y, w, h, a in comps:
        if merged and x <= merged[-1][0] + merged[-1][2] - 1:
            X, Y, Wd, Hd, A = merged[-1]; x2 = max(X + Wd, x + w); y2 = max(Y + Hd, y + h)
            merged[-1] = [min(X, x), min(Y, y), x2 - min(X, x), y2 - min(Y, y), A + a]
        else: merged.append([x, y, w, h, a])
    return [(cv2.resize(b[y:y + h, x:x + w].astype(np.float32), (10, 16), interpolation=cv2.INTER_AREA), w / h) for x, y, w, h, a in merged if h >= minh and w <= 14]
def build(strips, rows, field, labfn):
    acc = defaultdict(list)
    for r in rows:
        if not r.get('present'): continue
        lab = labfn(r.get(field))
        if not lab: continue
        x0, x1, y0, y1 = F[field]; gl = glyphs(strips[r['i']][y0:y1, x0:x1])
        if len(gl) != len(lab): continue
        for ch, (img, ar) in zip(lab, gl): acc[ch].append((img, ar))
    T = {}
    for ch, L in acc.items():
        imgs = np.stack([a for a, _ in L]); med = np.median(imgs, 0); dist = np.abs(imgs - med).mean((1, 2))
        T[ch] = (imgs[dist <= np.percentile(dist, 70)].mean(0), float(np.median([ar for _, ar in L])), len(L))
    return T
def classify(T, img, ar):
    best = min(((np.abs(img - tp).mean() + 0.6 * abs(ar - tar), ch) for ch, (tp, tar, n) in T.items()))
    return best
old = np.load(sys.argv[1])['strips']; orows = json.load(open(sys.argv[2]))
score_lab = lambda s: s if (s and s.isdigit() and len(s) == 2) else None
def clk_lab(s):
    if not s: return None
    m = re.fullmatch(r'(\d\d):(\d\d)', s) or re.fullmatch(r'(\d\d)\.(\d)', s)
    return ''.join(m.groups()) if m else None
TS = build(old, orows, 'A', score_lab); TS2 = build(old, orows, 'B', score_lab)
for k, v in TS2.items():
    if k not in TS: TS[k] = v
TC = build(old, orows, 'CLK', clk_lab)
print('score templates', sorted(TS), 'clock templates', sorted(TC), {k: v[2] for k, v in TC.items()})
d = np.load(sys.argv[3]); S, T = d['strips'], d['times']
out = []
for i in range(0, len(S), 2):
    s = S[i]; r = {'t': float(T[i]), 'present': present(s)}
    if r['present']:
        for k in ('A', 'B'):
            x0, x1, y0, y1 = F[k]; gl = glyphs(s[y0:y1, x0:x1])
            if 1 <= len(gl) <= 2:
                cs = [classify(TS, im, ar) for im, ar in gl]
                if max(c[0] for c in cs) <= 0.33: r[k] = int(''.join(c[1] for c in cs))
        x0, x1, y0, y1 = F['CLK']; gl = glyphs(s[y0:y1, x0:x1])
        if len(gl) in (3, 4):
            cs = [classify(TC, im, ar) for im, ar in gl]
            if max(c[0] for c in cs) <= 0.33:
                dg = ''.join(c[1] for c in cs)
                r['clk'] = int(dg[:2]) * 60 + int(dg[2:]) if len(dg) == 4 else int(dg[:2]) + int(dg[2]) / 10
        x0, x1, y0, y1 = F['P']; gl = glyphs(s[y0:y1, x0:x1])
        if gl:
            c = classify(TC, *gl[-1])
            if c[0] <= 0.33 and c[1] in '1234': r['P'] = int(c[1])
    out.append(r)
json.dump(out, open(sys.argv[4], 'w'))
pres = [r for r in out if r['present']]
print('samples', len(out), 'present', len(pres), 'A read', sum('A' in r for r in pres), 'clk read', sum('clk' in r for r in pres), 'P read', sum('P' in r for r in pres))
