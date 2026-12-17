"""Add H for extra timestamps by matching to the nearest tracked frame. usage: track_extra.py t0 t1 step [t0 t1 step ...]"""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from reg import feats, match_H
W = os.path.join(os.path.dirname(__file__), '..', 'work')
Tf = os.path.join(W, 'H_track.json'); T = json.load(open(Tf)); have = {round(o['t'], 2): o for o in T}
keys = np.array(sorted(k for k, o in have.items() if o['s'] < 2.0))
cap = cv2.VideoCapture(os.path.join(W, '..', 'video', 'match_raw.mp4'))
def grab(t): cap.set(cv2.CAP_PROP_POS_MSEC, t*1000); ok, fr = cap.read(); return fr
a = [float(x) for x in sys.argv[1:]]; add = 0
for i in range(0, len(a), 3):
    for t in np.arange(a[i], a[i+1] + 1e-6, a[i+2]):
        t = round(float(t), 2)
        if t in have: continue
        ref = keys[np.argmin(abs(keys - t))]
        Hr, n = match_H(feats(grab(ref)), feats(grab(t)), min_inl=30)
        if Hr is None: continue
        H = Hr @ np.array(have[ref]['H']).reshape(3, 3); H /= H[2, 2]
        c = np.linalg.inv(H) @ np.array([320, 230, 1.0])
        o = {'t': t, 'H': [round(float(v), 7) for v in H.ravel()], 'n': int(n), 'src': 'x', 's': have[ref]['s'], 'cx': round(float(c[0]/c[2]), 2)}
        T.append(o); have[t] = o; add += 1
json.dump(T, open(Tf, 'w')); print('added', add)
