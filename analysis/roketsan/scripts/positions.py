import sys, os, json, glob, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from cam import Hmat
W = os.path.join(os.path.dirname(__file__), '..', 'work')
cam = {}
for r in json.load(open(os.path.join(W, 'H_track.json'))):
    if r['s'] < 2.4: cam[round(r['t'], 2)] = (np.array(r['H']).reshape(3, 3), r['s'])
camt = np.array(sorted(cam))
def H_at(t):
    if len(camt) == 0: return None, None
    i = np.searchsorted(camt, t)
    near = [camt[j] for j in (i-1, i) if 0 <= j < len(camt) and abs(camt[j] - t) <= 0.6]
    if not near: return None, None
    k = min(near, key=lambda c: abs(c - t)); return cam[k]
def team_of(f, h):
    # torso f[0:8], lower f[8:16]: [red, white, dark, S, V, Hmed, blue, green]
    tb, tg, tS, tV, tw = f[6], f[7], f[3], f[4], f[1]; lb, lg, ld = f[14], f[15], f[10]
    if tb >= 0.15 and tb > 1.5 * tg: return 'BIL'                       # Cyberpark blue jersey
    if tg >= 0.15 and tg > 1.5 * tb: return 'AB'                        # Roketsan green jersey
    if tg >= 0.05 and tg > 2.5 * tb: return 'AB'                        # faint / blurred green jersey
    if lg >= 0.12 and lg > 2 * lb and tb < 0.05: return 'AB'           # green shorts
    if lb >= 0.25 and lb > 1.5 * lg and tg < 0.08: return 'BIL'         # white top + blue shorts (Cyberpark)
    if lg >= 0.25 and lg > 1.5 * lb and tb < 0.08: return 'AB'
    if tb < 0.08 and tg < 0.08 and tS < 90 and tV >= 75 and ld >= 0.6: return 'REF'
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
