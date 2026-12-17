"""Match 2 final analysis: PBP possessions (exact) + video positions (defense shape, heat maps). Internal codes: BIL = Cyberpark (us), AB = Roketsan."""
import sys, os, json, glob, numpy as np, collections
sys.path.insert(0, os.path.dirname(__file__))
from cam import Hmat
from scipy.optimize import linear_sum_assignment
from scipy.ndimage import gaussian_filter
B = os.path.join(os.path.dirname(__file__), '..'); W = os.path.join(B, 'work'); DD = os.path.join(B, 'data')
P = json.load(open(os.path.join(B, 'data_pbp_v.json'))); E = P['events']
A = json.load(open(os.path.join(DD, 'pbp_analysis.json')))
CODE = {'BCP': 'BIL', 'ROK': 'AB'}
pos = json.load(open(os.path.join(W, 'pos.json'))); pt = np.array([f['t'] for f in pos])
# ---- game time -> video time per quarter (from events) ----
GV = {q: (np.array([e['g'] for e in E if e['q'] == q], float), np.array([e['vt'] for e in E if e['q'] == q], float)) for q in (1, 2, 3, 4)}
def vt(g, q):
    G, V = GV[q]; i = np.searchsorted(G, g)
    return float(V[min(i, len(V) - 1)])
# ---- camera centre per second ----
cc = {}
for r in json.load(open(os.path.join(W, 'H_track.json'))):
    if r['s'] < 2.4: cc[round(r['t'])] = float(np.clip(r['cx'], -16, 16))
poss = A['possessions']
for i, p in enumerate(poss):
    p['gs'] = poss[i-1]['g1'] if i and poss[i-1]['q'] == p['q'] else 0
    p['code'] = CODE[p['team']]; p['v0'] = vt(p['gs'], p['q']); p['v1'] = vt(p['g1'], p['q']) + 2
    xs = [cc[t] for t in range(int(p['v0']), int(p['v1']) + 1) if t in cc]
    p['camx'] = float(np.median(xs)) if xs else 0.0
# attack direction per team & half by majority of camera side during long possessions
votes = collections.defaultdict(list)
for p in poss:
    if p['v1'] - p['v0'] >= 6 and abs(p['camx']) > 3.5: votes[(p['code'], 1 if p['q'] <= 2 else 2)].append(np.sign(p['camx']))
sgn = {k: (1 if np.mean(v) > 0 else -1) for k, v in votes.items()}
print('attack dir', {f'{k[0]}H{k[1]}': (sgn[k], round(float(np.mean(v)), 2), len(v)) for k, v in votes.items()})
for p in poss: p['side'] = 'R' if sgn.get((p['code'], 1 if p['q'] <= 2 else 2), 1) > 0 else 'L'
HOOP = np.array([1.575, 0.0])
TPL = {'131': np.array([[8.0, 0], [5.4, 5.0], [5.2, 0], [5.4, -5.0], [1.6, 0]]),
       '23': np.array([[6.2, 2.4], [6.2, -2.4], [2.0, 3.6], [1.8, 0], [2.0, -3.6]])}
def tfit(D, tpl):
    best = 9
    for sh in np.arange(-2.5, 2.51, 0.5):
        T = tpl + np.array([0, sh]); C = np.linalg.norm(D[:, None] - T[None], axis=2); r, c = linear_sum_assignment(C)
        best = min(best, C[r, c].mean())
    return best
def to_att(X, Y, side): return (X + 14, -Y) if side == 'L' else (14 - X, Y)
def frames_in(t0, t1): return pos[np.searchsorted(pt, t0): np.searchsorted(pt, t1, side='right')]
def split(f, team, side):
    O, D = [], []
    for tm, X, Y, c in f['p']:
        if tm not in ('AB', 'BIL'): continue
        d, l = to_att(X, Y, side)
        if -0.5 <= d <= 15.5: (O if tm == team else D).append((d, l))
    return np.array(O).reshape(-1, 2), np.array(D).reshape(-1, 2)
acc = {'BIL_off': [], 'BIL_def': [], 'AB_off': [], 'AB_def': []}
rows = []
for k, p in enumerate(poss):
    dteam = 'AB' if p['code'] == 'BIL' else 'BIL'
    m_d, per_d, insd, band, top, f131, f23 = [], [], [], [], [], [], []
    for f in frames_in(p['v0'] + 1, min(p['v1'], p['v0'] + 40)):
        O, D = split(f, p['code'], p['side'])
        acc[f"{p['code']}_off"] += [tuple(x) for x in O]; acc[f'{dteam}_def'] += [tuple(x) for x in D]
        if f['t'] < p['v0'] + 4: continue
        if len(O) >= 3 and len(D) >= 3:
            C = np.linalg.norm(O[:, None] - D[None], axis=2); r, c = linear_sum_assignment(C); m_d.append(C[r, c].mean())
            per = O[np.linalg.norm(O - HOOP, axis=1) > 6.4]
            if len(per): per_d.append(np.min(np.linalg.norm(per[:, None] - D[None], axis=2), axis=1).mean())
        if len(D) >= 3:
            dd = np.linalg.norm(D - HOOP, axis=1); insd.append(np.mean(dd < 5.0))
            band.append(np.mean((D[:, 0] > 3.8) & (D[:, 0] < 7.6))); top.append(np.mean(D[:, 0] >= 7.6))
            if len(D) >= 4 and np.all(D[:, 0] < 10.5): f131.append(tfit(D, TPL['131'])); f23.append(tfit(D, TPL['23']))
    rows.append({'k': k, 'team': p['code'], 'def': dteam, 'q': p['q'], 'pts': p['pts'], 'end': p['end'], 'dur': p['v1'] - p['v0'], 'n': len(m_d),
                 'match': float(np.median(m_d)) if m_d else None, 'perim': float(np.median(per_d)) if per_d else None,
                 'inside': float(np.mean(insd)) if insd else None, 'band': float(np.mean(band)) if band else None, 'top': float(np.mean(top)) if top else None, 'f131': float(np.median(f131)) if f131 else None, 'f23': float(np.median(f23)) if f23 else None, 'nf': len(f131),
                 'fast': 'fast break' in p['ctx'], 'v0': p['v0'], 'v1': p['v1'], 'g0': p['g0'], 'clock0': None})
json.dump(rows, open(os.path.join(W, 'def_feats2.json'), 'w'))
for d in ('BIL', 'AB'):
    R = [r for r in rows if r['def'] == d and r['match'] is not None and r['n'] >= 2]
    print(d, 'defending, n', len(R))
    for kf in ('match', 'perim', 'inside', 'band', 'top', 'f131', 'f23'):
        v = np.array([r[kf] for r in R if r[kf] is not None]); print('   ', kf, np.percentile(v, [10, 25, 50, 75, 90]).round(2))
def heat(points, nd=19, nl=20, sigma=1.0):
    H = np.zeros((nd, nl))
    for d, l in points:
        i = int(d / 14.25 * nd); j = int((l + 7.5) / 15 * nl)
        if 0 <= i < nd and 0 <= j < nl: H[i, j] += 1
    Hs = gaussian_filter(H, sigma)
    return {'nx': nd, 'ny': nl, 'd0': 0, 'd1': 14.25, 'y0': -7.5, 'y1': 7.5, 'v': np.round(Hs, 2).tolist(), 'total': float(Hs.sum()) or 1.0, 'n': int(H.sum())}
json.dump({'heat': {k: heat(v) for k, v in acc.items()}, 'poss': poss, 'sgn': {f'{k[0]}{k[1]}': v for k, v in sgn.items()}}, open(os.path.join(W, 'final2_base.json'), 'w'))
print('heat counts', {k: len(v) for k, v in acc.items()})
