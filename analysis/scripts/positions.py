import sys, os, json, glob, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from cam import Hmat
W = os.path.join(os.path.dirname(__file__), '..', 'work')
cam = {}
for f in glob.glob(os.path.join(W, 'cam_[0-9]*.json')) + glob.glob(os.path.join(W, 'camd_*.json')):
    for r in json.load(open(f)):
        if 'w' in r and r.get('cost', 9) < 3.6: cam[round(r['t'], 2)] = (np.array(r['w']), r['cost'])
camt = np.array(sorted(cam))
def H_at(t):
    if len(camt) == 0: return None, None
    i = np.searchsorted(camt, t)
    cands = [camt[j] for j in (i-1, i) if 0 <= j < len(camt)]
    near = [c for c in cands if abs(c - t) <= 1.01]
    if not near: return None, None
    if len(near) == 2 and near[0] != near[1]:
        a, b = near; wa, ca = cam[a]; wb, cb = cam[b]; u = (t - a) / (b - a)
        w = wa*(1-u) + wb*u; c = max(ca, cb)
    else:
        w, c = cam[near[0]]
    return Hmat(w[:3], *w[3:]), c
def team_of(f, h):
    tr, tw, td, tS, tV, tH = f[:6]; lr, lw, ld, lS, lV, lH = f[6:]
    if tr >= 0.15: return 'BIL'
    if tr < 0.08 and tS < 115 and ld >= 0.8 and tV >= 75: return 'REF'
    if tV < 100 and tS >= 110 and ld >= 0.5: return 'BIL'          # black jersey back + black shorts
    if tr < 0.12 and ld < 0.45 and lV > 80 and tV > 95 and tS < 120: return 'AB'
    return None
def run(det_files, out):
    frames = []
    for df in det_files:
        for r in json.load(open(df)):
            H, c = H_at(r['t'])
            if H is None: continue
            Hi = np.linalg.inv(H)
            pl = []; ball = None
            for d in r['d']:
                x0, y0, x1, y1 = d['b']
                if d['k'] == 32:
                    ball = [round((x0+x1)/2, 1), round((y0+y1)/2, 1)]; continue
                if d['f'] is None or d['c'] < 0.3: continue
                if y1 >= 352: continue  # cut by frame bottom: foreground spectators
                fx, fy = (x0 + x1) / 2, y1 - 0.02*(y1 - y0)
                if fy > 312 and 95 < fx < 540: continue  # behind overlay
                p = Hi @ np.array([fx, fy, 1.0]); X, Y = p[0]/p[2], p[1]/p[2]
                if not (abs(X) <= 14.6 and abs(Y) <= 8.0): continue
                tm = team_of(d['f'], y1 - y0)
                if tm is None: continue
                pl.append([tm, round(float(X), 2), round(float(Y), 2), round(d['c'], 2)])
            frames.append({'t': r['t'], 'cc': c, 'p': pl, 'ball': ball})
    frames.sort(key=lambda x: x['t'])
    json.dump(frames, open(out, 'w'))
    import collections
    cnt = collections.Counter(p[0] for f in frames for p in f['p'])
    print(len(frames), 'frames', dict(cnt), 'per-frame avg', {k: round(v/len(frames), 2) for k, v in cnt.items()})
if __name__ == '__main__':
    run(sys.argv[2:], sys.argv[1])
