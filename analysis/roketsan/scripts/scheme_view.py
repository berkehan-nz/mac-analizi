"""Tiles with frame + 2D half-court diagram, plus per-frame shape features (hi-res detections)."""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from scipy.optimize import linear_sum_assignment
import positions as P
W = os.path.join(os.path.dirname(__file__), '..', 'work')
B = json.load(open(os.path.join(W, 'final2_base.json'))); side = {i: p['side'] for i, p in enumerate(B['poss'])}
DH = {r['t']: r for r in json.load(open(os.path.join(W, 'det_hi.json')))}
IDX = json.load(open(os.path.join(W, 'tiles', 'index.json')))
HOOP = np.array([1.575, 0.0])
TPL = {'131': np.array([[8.0, 0], [5.4, 5.0], [5.2, 0], [5.4, -5.0], [1.6, 0]]),
       '23': np.array([[6.2, 2.4], [6.2, -2.4], [2.0, 3.6], [1.8, 0], [2.0, -3.6]])}
def tfit(D, tpl):
    best = 9
    for sh in np.arange(-2.5, 2.51, 0.5):
        T = tpl + np.array([0, sh]); C = np.linalg.norm(D[:, None] - T[None], axis=2); r, c = linear_sum_assignment(C); best = min(best, C[r, c].mean())
    return best
def players(t):
    r = DH.get(t); H, c = P.H_at(t)
    if r is None or H is None: return []
    Hi = np.linalg.inv(H); out = []
    for d in r['d']:
        if d['k'] != 0 or d['f'] is None or d['c'] < 0.25: continue
        x0, y0, x1, y1 = d['b']
        if y1 >= 352: continue
        fx, fy = (x0 + x1) / 2, y1 - 0.02*(y1 - y0)
        if fy > 312 and 95 < fx < 540: continue
        p = Hi @ np.array([fx, fy, 1.0]); X, Y = p[0]/p[2], p[1]/p[2]
        if not (abs(X) <= 14.6 and abs(Y) <= 8.0): continue
        tm = P.team_of(d['f'], y1 - y0)
        if tm in ('AB', 'BIL'): out.append((tm, X, Y))
    return out
S = 22; HP = 15*S
COL = {'BIL': (216, 78, 29), 'AB': (61, 128, 21)}
def diagram(pl, sidec, dteam):
    im = np.full((360, 15*S + 10, 3), 245, np.uint8)
    def px(d, Y): return int((Y + 7.5)*S) + 5, int(HP - d*S) + 15
    lc = (120, 120, 120)
    cv2.rectangle(im, px(0, -7.5), px(15, 7.5), lc, 1)
    cv2.rectangle(im, px(0, -2.45), px(5.8, 2.45), lc, 1)
    cv2.circle(im, px(5.8, 0), int(1.8*S), lc, 1); cv2.circle(im, px(1.575, 0), 5, (0, 100, 255), 2)
    for Y in (-6.6, 6.6): cv2.line(im, px(0, Y), px(2.99, Y), lc, 1)
    a = np.linspace(-np.arccos(-0) + 0.0, 0, 1)
    th = np.linspace(np.arcsin(-6.6/6.75), np.arcsin(6.6/6.75), 60)
    pts = [px(1.575 + 6.75*np.cos(x), 6.75*np.sin(x)) for x in th]
    cv2.polylines(im, [np.array(pts)], False, lc, 1)
    feats = None; O, D = [], []
    for tm, X, Y in pl:
        d = X + 14 if sidec == 'L' else 14 - X
        l = -Y if sidec == 'L' else Y
        if d > 15.5: continue
        Yd = Y if sidec == 'R' else -Y   # keep camera side on the left of the diagram... flip for L basket
        Yd = Y
        (D if tm == dteam else O).append((d, l))
        c = px(d, Y if sidec == 'R' else Y)
        if tm == dteam: cv2.circle(im, c, 8, COL[tm], -1); cv2.putText(im, 'D', (c[0]-4, c[1]+4), 0, 0.35, (255, 255, 255), 1)
        else: cv2.circle(im, c, 8, COL[tm], 2)
    O = np.array(O).reshape(-1, 2); D = np.array(D).reshape(-1, 2)
    f = {'nD': len(D), 'nO': len(O)}
    if len(D) >= 4 and np.all(D[:, 0] < 11): f['f131'] = round(tfit(D, TPL['131']), 2); f['f23'] = round(tfit(D, TPL['23']), 2)
    if len(D) >= 3 and len(O) >= 3:
        C = np.linalg.norm(O[:, None] - D[None], axis=2); r, c = linear_sum_assignment(C); f['match'] = round(float(C[r, c].mean()), 2)
    if len(D) >= 3: f['top'] = int(np.sum(D[:, 0] >= 7.6)); f['low'] = int(np.sum(D[:, 0] < 3.2))
    cv2.putText(im, 'baseline', (5, HP + 32), 0, 0.4, (90, 90, 90), 1)
    return im, f
os.makedirs(os.path.join(W, 'tiles2'), exist_ok=True)
allf = {}
for x in IDX:
    k = x['k']; sc = side[k]; rows = []; fl = []
    for j, t in enumerate(x['t']):
        cap = P  # noqa
        fr = cv2.imread(os.path.join(W, 'tiles', f'p{k:03d}.jpg'))[j*360:(j+1)*360]
        dg, f = diagram(players(t), sc, x['def']); fl.append(f)
        rows.append(np.hstack([fr, dg]))
    cv2.imwrite(os.path.join(W, 'tiles2', f'p{k:03d}.jpg'), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82])
    allf[k] = fl
json.dump(allf, open(os.path.join(W, 'tiles2', 'feats.json'), 'w'))
print('ok', len(allf))
