"""Collect video-derived outputs for the report -> data/video_out.json"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../scripts'))
from trsfx import sfx
sys.path.insert(0, os.path.dirname(__file__))
from scipy.ndimage import gaussian_filter
from scipy.spatial import ConvexHull
from scipy.cluster.vq import kmeans2
import positions as P
M = os.path.join(os.path.dirname(__file__), '..'); W = os.path.join(M, 'work')
base = json.load(open(os.path.join(W, 'final2_base.json')))
def heat(points, nd=19, nl=20, sigma=1.0):
    H = np.zeros((nd, nl))
    for d, l in points:
        i = int(d / 14.25 * nd); j = int((l + 7.5) / 15 * nl)
        if 0 <= i < nd and 0 <= j < nl: H[i, j] += 1
    Hs = gaussian_filter(H, sigma)
    return {'nx': nd, 'ny': nl, 'd0': 0, 'd1': 14.25, 'y0': -7.5, 'y1': 7.5, 'v': np.round(Hs, 2).tolist(), 'total': float(Hs.sum()) or 1.0, 'n': int(H.sum())}
# pooled defender / attacker positions per scheme from crop detections (running clock only)
SB = {round(r['t']): r.get('clk') for r in json.load(open(os.path.join(W, 'sb.json')))}
def running(t):
    a, b = SB.get(round(t) - 1), SB.get(round(t) + 1); return a is not None and b is not None and b < a
meta = {int(k): v for k, v in json.load(open(os.path.join(W, 'dc_meta.json'))).items()}
lab = {x['k']: x['label'] for x in json.load(open(os.path.join(W, 'cls_bil.json')))}
DC = {r['t']: r for r in json.load(open(os.path.join(W, 'dc_bil.json')))}
pool = {'131': ([], []), 'man': ([], [])}; stackD = []
for k, ts in meta.items():
    L = lab.get(k)
    if L not in pool: continue
    for t in ts:
        if t not in DC or not running(t): continue
        r = DC[t]; H, c = P.H_at(t); Hi = np.linalg.inv(H); D, O = [], []
        for d in r['d']:
            if d['k'] or d['c'] < .25 or d['f'] is None: continue
            x0, y0, x1, y1 = d['b']
            if y1 >= 352: continue
            p = Hi @ np.array([(x0 + x1)/2, y1 - .02*(y1 - y0), 1.]); X, Y = p[0]/p[2], p[1]/p[2]
            if abs(X) > 14.6 or abs(Y) > 7.9: continue
            dd, ll = (X + 14, -Y) if r['side'] == 'L' else (14 - X, Y)
            if dd > 12.5: continue
            tm = P.team_of(d['f'], y1 - y0)
            (D if tm == 'BIL' else O if tm == 'AB' else []).append((dd, ll))
        pool[L][0].extend(D); pool[L][1].extend(O)
        if L == '131':
            Da = np.array(D).reshape(-1, 2)
            if len(Da) >= 4 and ((Da[:, 0] >= 7) & (Da[:, 0] < 10.8) & (abs(Da[:, 1]) < 2.6)).any() and ((Da[:, 0] >= 4) & (Da[:, 0] < 7) & (abs(Da[:, 1]) < 2)).any(): stackD.extend(D)
def centroids(pts, k=5, seed=1):
    X = np.array(pts); X = np.vstack([X, X * np.array([1, -1])]); np.random.seed(seed); c, _ = kmeans2(X, k, minit='++', seed=seed)
    return sorted([[round(float(a), 2), round(float(b), 2)] for a, b in c], key=lambda p: -p[0])
f131 = centroids(stackD); fman = centroids(pool['man'][0]); aman = centroids(pool['man'][1])
hull = [f131[i] for i in ConvexHull(np.array(f131)).vertices]
out = {'heat': base['heat'],
       'schemeHeat': {'BIL_zone': heat(pool['131'][0]), 'BIL_man': heat(pool['man'][0])},
       'formations': {'BIL_131': {'team': 'BIL', 'def': f131, 'hull': hull}, 'BIL_man': {'team': 'BIL', 'def': fman, 'att': aman}}}
def share(g, cond):
    v = np.array(g['v']); tot = v.sum() or 1; s = 0
    for i in range(g['nx']):
        for j in range(g['ny']):
            d = (i + .5) * 14.25 / g['nx']; l = -7.5 + (j + .5) * 15 / g['ny']
            if cond(d, l): s += v[i, j]
    return s / tot
paint = lambda d, l: d < 5.8 and abs(l) < 2.45
three = lambda d, l: np.hypot(d - 1.575, l) > 6.75 or abs(l) > 6.6
hn = {}
for key, txt in (('BIL_off', 'Cyberpark hücumda'), ('AB_off', 'Roketsan hücumda'), ('BIL_def', 'Cyberpark savunmada'), ('AB_def', 'Roketsan savunmada')):
    g = out['heat'][key]; hn[key] = f"{txt}: oyuncu konumlarının {sfx('%' + f'{100*share(g, paint):.0f}', 'poss')} boyalı alanda, {sfx('%' + f'{100*share(g, three):.0f}', 'poss')} üçlük çizgisinin dışında ({g['n']} konum ölçümü)."
out['heatNotes'] = hn
out['_counts'] = {k: len(v[0]) for k, v in pool.items()} | {'stack_frames_pts': len(stackD)}
json.dump(out, open(os.path.join(M, 'data', 'video_out.json'), 'w'), ensure_ascii=False)
print(out['_counts'], '\n131', f131, '\nman', fman, '\natt', aman); print(hn)
