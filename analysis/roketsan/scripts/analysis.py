import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from possessions import cam_center, load_score
from scipy.optimize import linear_sum_assignment
W = os.path.join(os.path.dirname(__file__), '..', 'work'); OUTD = os.path.join(os.path.dirname(__file__), '..', 'data')

def half_of(period): return 1 if period <= 2 else 2

def main():
    cc = cam_center()
    ev, series = load_score()
    pos = None
    # --- period & clock per video second (forward filled within present overlay) ---
    per = {}; clk = {}; lastP = None
    for s in series:
        t = round(s['t'])
        if s.get('P'): lastP = s['P']
        if s['present'] and lastP: per[t] = lastP
        if s.get('clk') is not None: clk[t] = s['clk']
    # --- attack direction per team & half from score events ---
    votes = {}
    for e in ev:
        if e['pts'] == 1 or not e.get('period'): continue
        t = round(e['t']); near = [cc[t - k] for k in range(0, 6) if (t - k) in cc]
        if not near: continue
        votes.setdefault((e['team'], half_of(e['period'])), []).append(np.sign(np.median(near)))
    sgn = {k: (1 if np.mean(v) > 0 else -1) for k, v in votes.items()}
    print('attack dir (camera sign at score):', {f'{k[0]}H{k[1]}': (round(float(np.mean(v)), 2), len(v)) for k, v in votes.items()})
    # consistency: in each half teams must attack opposite sides
    for h in (1, 2):
        a, b = sgn.get(('AB', h)), sgn.get(('BIL', h))
        if a is not None and b is not None and a == b: print('WARNING direction conflict half', h)
    def attacker(t, X):
        p = per.get(round(t))
        if p is None: return None
        h = half_of(p)
        for team in ('AB', 'BIL'):
            if sgn.get((team, h)) == np.sign(X): return team
        return None
    # --- camera-side state timeline (1 Hz) ---
    ts = sorted(t for t in cc if t in per)
    state = []
    for t in ts:
        X = cc[t]
        st = 'L' if X < -3.5 else ('R' if X > 3.5 else 'M')
        state.append((t, st, X))
    # --- possessions: runs of same attacking half; M frames attach to the following half ---
    poss = []; cur = None
    for t, st, X in state:
        if st == 'M':
            if cur: cur['last'] = t
            continue
        team = attacker(t, X)
        if team is None: continue
        if cur and cur['team'] == team and t - cur['last'] <= 6:
            cur['last'] = t; cur['n'] += 1
        else:
            if cur: poss.append(cur)
            cur = {'team': team, 'side': st, 'start': t, 'last': t, 'n': 1, 'period': per[t]}
    if cur: poss.append(cur)
    poss = [p for p in poss if p['last'] - p['start'] >= 2]
    # attach score events (event time may lag the basket by 0-3 s)
    for p in poss: p['pts'] = 0; p['ev'] = []
    for e in ev:
        t = e['t']
        cand = [p for p in poss if p['team'] == e['team'] and p['start'] - 1 <= t <= p['last'] + 4]
        if cand:
            p = min(cand, key=lambda p: abs(t - (p['start'] + p['last']) / 2)); p['pts'] += e['pts']; p['ev'].append(e)
    for p in poss:
        p['dur'] = p['last'] - p['start']
        first = min((e['t'] for e in p['ev']), default=None)
        p['fast'] = bool(first is not None and first - p['start'] <= 7)
    tot = {tm: sum(p['pts'] for p in poss if p['team'] == tm) for tm in ('AB', 'BIL')}
    cnt = {tm: sum(1 for p in poss if p['team'] == tm) for tm in ('AB', 'BIL')}
    print('possessions', cnt, 'attached pts', tot, 'of', {tm: sum(e['pts'] for e in ev if e['team'] == tm) for tm in ('AB', 'BIL')})
    json.dump({'poss': poss, 'sgn': {f'{k[0]}{k[1]}': v for k, v in sgn.items()}}, open(os.path.join(W, 'poss.json'), 'w'), default=float)
    return poss, sgn, pos, per

if __name__ == '__main__':
    main()
