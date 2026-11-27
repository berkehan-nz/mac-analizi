import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from scipy.optimize import linear_sum_assignment
from scipy.ndimage import gaussian_filter
B = os.path.join(os.path.dirname(__file__), '..'); W = os.path.join(B, 'work'); DD = os.path.join(B, 'data')
ZONE_MATCH = float(os.environ.get('ZONE_MATCH', '2.6'))   # matched defender-attacker distance threshold (m)
flow = json.load(open(os.path.join(W, 'flow.json')))
P = json.load(open(os.path.join(W, 'poss.json'))); poss = P['poss']
pos = json.load(open(os.path.join(W, 'pos.json'))); pt = np.array([f['t'] for f in pos])
HOOP = np.array([1.575, 0.0])
def to_att(X, Y, side): return (X + 14, -Y) if side == 'L' else (14 - X, Y)
def frames_in(t0, t1):
    return pos[np.searchsorted(pt, t0): np.searchsorted(pt, t1, side='right')]
def split(f, team, side):
    O, D = [], []
    for tm, X, Y, c in f['p']:
        if tm not in ('AB', 'BIL'): continue
        d, l = to_att(X, Y, side)
        if d < -0.5 or d > 15.5: continue
        (O if tm == team else D).append((d, l))
    return np.array(O).reshape(-1, 2), np.array(D).reshape(-1, 2)
def heat(points, nd=19, nl=20, sigma=1.0):
    H = np.zeros((nd, nl))
    for d, l in points:
        i = int(d / 14.25 * nd); j = int((l + 7.5) / 15 * nl)
        if 0 <= i < nd and 0 <= j < nl: H[i, j] += 1
    Hs = gaussian_filter(H, sigma)
    return {'nx': nd, 'ny': nl, 'd0': 0, 'd1': 14.25, 'y0': -7.5, 'y1': 7.5, 'v': np.round(Hs, 2).tolist(), 'total': float(Hs.sum()) or 1.0, 'n': int(H.sum())}
# ---- per-possession features & heat accumulation ----
pts_acc = {'BIL_off': [], 'BIL_def': [], 'AB_off': [], 'AB_def': []}
scheme_pts = {}
rows = []
for k, p in enumerate(poss):
    dur = p['last'] - p['start']
    t0, t1 = p['start'] + 2, min(p['last'], p['start'] + 45)
    dteam = 'AB' if p['team'] == 'BIL' else 'BIL'
    m_d, per_d, insd = [], [], []
    for f in frames_in(t0, t1 + 0.5):
        O, D = split(f, p['team'], p['side'])
        pts_acc[f"{p['team']}_off"] += [tuple(x) for x in O]
        pts_acc[f"{dteam}_def"] += [tuple(x) for x in D]
        if len(O) >= 3 and len(D) >= 3 and f['t'] >= p['start'] + 4:
            C = np.linalg.norm(O[:, None, :] - D[None, :, :], axis=2); r, c = linear_sum_assignment(C); m_d.append(C[r, c].mean())
            perim = O[np.linalg.norm(O - HOOP, axis=1) > 6.4]
            if len(perim): per_d.append(np.min(np.linalg.norm(perim[:, None, :] - D[None, :, :], axis=2), axis=1).mean())
            insd.append(np.mean(np.linalg.norm(D - HOOP, axis=1) < 5.0))
    rows.append({'k': k, 'team': p['team'], 'def': dteam, 'side': p['side'], 'period': p['period'], 'start': p['start'], 'dur': dur, 'pts': p['pts'],
                 'fast': p['fast'], 'n': len(m_d), 'match': float(np.median(m_d)) if m_d else None, 'perim': float(np.median(per_d)) if per_d else None,
                 'inside': float(np.mean(insd)) if insd else None})
json.dump(rows, open(os.path.join(W, 'def_feats.json'), 'w'))
# ---- classify half-court possessions ----
for r in rows:
    if r['match'] is None or r['n'] < 2 or r['dur'] < 8: r['scheme'] = 'na'; continue
    per = r['perim'] if r['perim'] is not None else 3.5
    r['zscore'] = (r['match'] - 2.9) / 0.45 + ((r['inside'] or 0) - 0.56) / 0.10 + (per - 3.5) / 0.45
    r['scheme'] = 'zone' if r['zscore'] > 0 else 'man'
summary = {}
for dteam in ('BIL', 'AB'):
    S = {}
    for sch in ('zone', 'man', 'na'):
        R = [r for r in rows if r['def'] == dteam and r['scheme'] == sch]
        S[sch] = {'poss': len(R), 'pts': sum(r['pts'] for r in R), 'ppp': round(sum(r['pts'] for r in R) / len(R), 2) if R else None}
    summary[dteam] = S
    print(dteam, 'defense', S)
# scheme-specific defender heat maps
sch_heat = {}
for dteam in ('BIL', 'AB'):
    for sch in ('zone', 'man'):
        L = []
        for r in rows:
            if r['def'] != dteam or r['scheme'] != sch: continue
            p = poss[r['k']]
            for f in frames_in(p['start'] + 4, min(p['last'], p['start'] + 45) + 0.5):
                O, D = split(f, p['team'], p['side']); L += [tuple(x) for x in D]
        sch_heat[f'{dteam}_{sch}'] = heat(L, sigma=1.1)
heatmaps = {k: heat(v) for k, v in pts_acc.items()}
for k, v in heatmaps.items(): print('heat', k, v['n'])
# quarter PPP
qppp = {}
for tm in ('BIL', 'AB'):
    qppp[tm] = []
    for q in (1, 2, 3, 4):
        L = [p for p in poss if p['team'] == tm and p['period'] == q]
        qppp[tm].append({'q': q, 'poss': len(L), 'pts': sum(p['pts'] for p in L), 'ppp': round(sum(p['pts'] for p in L) / max(len(L), 1), 2)})
out = {'worm': flow['worm'], 'events': flow['events'], 'runs': flow['runs'], 'heat': heatmaps, 'schemeHeat': sch_heat,
       'defense': summary, 'qppp': qppp, 'possCount': {tm: sum(1 for p in poss if p['team'] == tm) for tm in ('BIL', 'AB')}}
if os.path.exists(os.path.join(W, 'replays_out.json')): out['replays'] = json.load(open(os.path.join(W, 'replays_out.json')))
json.dump(out, open(os.path.join(DD, 'analysis_out.json'), 'w'), separators=(',', ':'))
print('saved analysis_out.json')
