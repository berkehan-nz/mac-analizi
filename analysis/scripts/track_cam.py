import os
os.environ['OMP_NUM_THREADS'] = '1'; os.environ['OPENBLAS_NUM_THREADS'] = '1'
import sys, json, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, cv2
cv2.setNumThreads(1)
from cam import *
from reg import feats, match_H
VID = sys.argv[1]; OUT = sys.argv[2]; T0, T1 = float(sys.argv[3]), float(sys.argv[4]); STEP = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
KF = {}
base = os.path.join(os.path.dirname(__file__), '..', 'work', 'kf')
for t in [1100, 1150]:
    img = cv2.imread(os.path.join(base, f'kf_{t}.png'))
    KF[t] = (feats(img), np.load(os.path.join(base, f'w7_{t}.npy')))
def present(fr):
    s = fr[316:356]
    nb = s[18:33, 110:210].reshape(-1,3).mean(0); bk = s[18:33, 260:360].reshape(-1,3).mean(0)
    return bool(nb[0] > 95 and nb[0]-nb[1] > 8 and bk[2]-bk[0] > 15)
def init_from_kf(F, img):
    best = None
    for t, (fk, wk) in KF.items():
        H, n = match_H(fk, F)
        if H is not None and (best is None or n > best[0]): best = (n, H, wk, t)
    if best is None or best[0] < 45: return None
    n, Hrel, wk, t = best
    w0, rms = w_from_H(Hrel @ Hmat(wk[:3], *wk[3:]), wk)
    return w0, f'kf{t}:{n}'
cap = cv2.VideoCapture(VID)
rows = []; prevF = None; prevw = None; t = T0
tick = time.time()
while t < T1:
    cap.set(cv2.CAP_PROP_POS_MSEC, t*1000); ok, img = cap.read()
    if not ok: break
    rec = {'t': round(t, 2)}
    if not present(img):
        rec['skip'] = 1; rows.append(rec); prevF = None; prevw = None; t += STEP; continue
    F = feats(img); dt = dist_map(img); bm = blue_mask(img)
    w0 = None; mode = ''
    if prevF is not None:
        Hrel, n = match_H(prevF, F, min_inl=30)
        if Hrel is not None:
            w0, rms = w_from_H(Hrel @ Hmat(prevw[:3], *prevw[3:]), prevw); mode = f'trk:{n}'
    if w0 is None:
        r = init_from_kf(F, img)
        if r is not None: w0, mode = r
    if w0 is None:
        rec['fail'] = 1; rows.append(rec); prevF = None; prevw = None; t += STEP; continue
    w, f = fit7(dt, bm, w0, maxiter=1500)
    # if tracking result poor, try re-init from keyframes
    if f > 3.2 and mode.startswith('trk'):
        r = init_from_kf(F, img)
        if r is not None:
            w2, f2 = fit7(dt, bm, r[0], maxiter=1500)
            if f2 < f: w, f, mode = w2, f2, r[1] + '(re)'
    rec.update({'w': [round(float(x), 5) for x in w], 'cost': round(float(f), 3), 'mode': mode})
    rows.append(rec)
    if f < 3.5: prevF, prevw = F, w
    else: prevF, prevw = None, None
    t += STEP
json.dump(rows, open(OUT, 'w'))
print('done', OUT, len(rows), f'{time.time()-tick:.0f}s')
