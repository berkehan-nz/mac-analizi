import numpy as np, cv2, json, sys
from collections import Counter, defaultdict
d = np.load(sys.argv[1]); S = d['strips']; T = d['times']
ocr = {x['i']: x for x in json.load(open(sys.argv[2]))}
F = {'A': (218, 250, 15, 34), 'B': (369, 402, 15, 34)}
def present(s):
    nb = s[18:33, 110:210].reshape(-1, 3).mean(0); bk = s[18:33, 260:360].reshape(-1, 3).mean(0)
    return bool(nb[0] > 95 and nb[0] - nb[1] > 8 and bk[2] - bk[0] > 15)
def glyphs(crop):
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY); b = (g > 160).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    comps = [st[k] for k in range(1, n) if st[k][3] >= 9 and st[k][4] >= 12]
    comps.sort(key=lambda s: s[0])
    merged = []
    for s in comps:
        x, y, w, h, a = s
        if merged and x <= merged[-1][0] + merged[-1][2] - 1:
            X, Y, Wd, Hd, A = merged[-1]; x2 = max(X + Wd, x + w); y2 = max(Y + Hd, y + h)
            merged[-1] = [min(X, x), min(Y, y), x2 - min(X, x), y2 - min(Y, y), A + a]
        else: merged.append([x, y, w, h, a])
    out = []
    for x, y, w, h, a in merged:
        if h < 9 or w > 14: continue
        gl = b[y:y + h, x:x + w].astype(np.float32)
        out.append((cv2.resize(gl, (10, 16), interpolation=cv2.INTER_AREA), w / h, x))
    return out
idx = list(range(0, len(S), 2))
G = {}  # (i,field) -> glyph list
for i in idx:
    if not present(S[i]): continue
    for k, (x0, x1, y0, y1) in F.items():
        G[(i, k)] = glyphs(S[i][y0:y1, x0:x1])
# templates from 2-digit OCR labels
acc = defaultdict(list)
for (i, k), gl in G.items():
    lab = (ocr.get(i) or {}).get(k)
    if lab and len(lab) == 2 and lab.isdigit() and len(gl) == 2:
        for ch, (img, ar, x) in zip(lab, gl): acc[ch].append((img, ar))
TPL = {}
for ch, L in acc.items():
    imgs = np.stack([a for a, _ in L]); med = np.median(imgs, 0)
    # robust: keep the 70% closest to median then average
    dist = np.abs(imgs - med).mean((1, 2)); keep = imgs[dist <= np.percentile(dist, 70)]
    TPL[ch] = (keep.mean(0), np.median([ar for _, ar in L]))
print('templates for digits', sorted(TPL), {c: len(acc[c]) for c in sorted(acc)})
def classify(img, ar):
    best = None
    for ch, (tp, tar) in TPL.items():
        dd = np.abs(img - tp).mean() + 0.6 * abs(ar - tar)
        if best is None or dd < best[0]: best = (dd, ch)
    return best
res = {}
for (i, k), gl in G.items():
    if not gl or len(gl) > 2: res[(i, k)] = None; continue
    cs = [classify(img, ar) for img, ar, x in gl]
    if max(c[0] for c in cs) > 0.33: res[(i, k)] = None; continue
    res[(i, k)] = int(''.join(c[1] for c in cs))
rows = []
for i in idx:
    pr = present(S[i])
    rows.append({'i': i, 't': float(T[i]), 'present': pr, 'A': res.get((i, 'A')) if pr else None, 'B': res.get((i, 'B')) if pr else None,
                 'P': (ocr.get(i) or {}).get('P'), 'CLK': (ocr.get(i) or {}).get('CLK')})
json.dump(rows, open(sys.argv[3], 'w'))
c = Counter((r['A'] is None) for r in rows if r['present']); print('A unread', c)
c = Counter((r['B'] is None) for r in rows if r['present']); print('B unread', c)
