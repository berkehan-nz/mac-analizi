"""Build camera-side timeline, possessions, attach score events, defense features, heat maps."""
import sys, os, json, glob, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from cam import Hmat
from scipy.optimize import linear_sum_assignment
W = os.path.join(os.path.dirname(__file__), '..', 'work')

# ---------- camera center on court per second ----------
def cam_center():
    out = {}
    for f in glob.glob(os.path.join(W, 'cam_[0-9]*.json')):
        for r in json.load(open(f)):
            if 'w' not in r or r.get('cost', 9) > 3.6: continue
            w = np.array(r['w']); H = Hmat(w[:3], *w[3:]); Hi = np.linalg.inv(H)
            p = Hi @ np.array([320, 235, 1.0]); X = p[0] / p[2]
            out[round(r['t'])] = float(np.clip(X, -16, 16))
    return out

# ---------- score series ----------
def load_score():
    S = json.load(open(os.path.join(W, 'score_timeline.json')))
    return S['events'], S['series']

def game_seconds(period, clk):
    if period is None or clk is None: return None
    return (period - 1) * 600 + (600 - clk)

def main():
    cc = cam_center()
    ev, series = load_score()
    ts = np.array(sorted(cc)); xs = np.array([cc[t] for t in ts])
    # period per video second from series
    per = {}; clk = {}
    for s in series:
        if s.get('P'): per[round(s['t'])] = s['P']
        if s.get('clk') is not None: clk[round(s['t'])] = s['clk']
    # attack direction: for each score event, camera X sign shortly before
    votes = {}
    for e in ev:
        if e['pts'] == 1: continue
        t = round(e['t']); near = [cc.get(t - k) for k in range(1, 6) if cc.get(t - k) is not None]
        if not near: continue
        x = np.median(near); half = 1 if (e['period'] or 0) <= 2 else 2
        votes.setdefault((e['team'], half), []).append(np.sign(x))
    direction = {k: float(np.mean(v)) for k, v in votes.items()}
    print('attack direction votes (mean sign of camera X at score): ', {f'{k[0]} H{k[1]}': round(v, 2) for k, v in direction.items()}, {f'{k[0]} H{k[1]}': len(v) for k, v in votes.items()})
    return cc, ev, series, direction

if __name__ == '__main__':
    main()
