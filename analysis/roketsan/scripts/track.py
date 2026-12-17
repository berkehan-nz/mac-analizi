"""Per-frame court->image homography for match 2 (rotating camera).
Each detection timestamp is SIFT-matched to a growing bank of verified keyframes (H = H_rel @ H_k);
fallback: chain from the previous frame. Output work/H_track.json"""
import sys, os, json, glob, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from reg import feats, match_H
from calib import white_mask, score
from court import court_lines, densify, project
W = os.path.join(os.path.dirname(__file__), '..', 'work')
cap = cv2.VideoCapture(os.path.join(W, '..', 'video', 'match_raw.mp4'))
def grab(t): cap.set(cv2.CAP_PROP_POS_MSEC, t*1000); ok, fr = cap.read(); return fr if ok else None
MODEL = np.vstack([densify(l, 0.1) for l in court_lines()])
def chamfer(img, H):
    m = white_mask(img); dt = cv2.distanceTransform((1-m).astype(np.uint8), cv2.DIST_L2, 3)
    return score(H, dt, MODEL)[0]
ts = sorted({r['t'] for f in glob.glob(os.path.join(W, 'det_[0-9]*.json')) + glob.glob(os.path.join(W, 'detd_r*.json')) for r in json.load(open(f))})
bank = []  # (t, feats, H)
for k in (1100, 1150, 1450):
    bank.append((k, feats(grab(k)), np.load(os.path.join(W, f'Hk_{k}.npy'))))
out = []; prev = None; last_k = 0; last_add = -1e9
for i, t in enumerate(ts):
    img = grab(t)
    if img is None: continue
    F = feats(img); best = (None, 0, None)
    order = [last_k] + [j for j in range(len(bank)) if j != last_k]
    for j in order:
        Hr, n = match_H(bank[j][1], F, min_inl=40)
        if Hr is not None and n > best[1]: best = (Hr @ bank[j][2], n, j)
        if best[1] >= 150: break
    H, n, src = best[0], best[1], 'k'
    if H is not None: last_k = best[2]
    elif prev is not None and t - prev[0] <= 1.6:
        Hr, n = match_H(prev[1], F, min_inl=30)
        if Hr is not None: H, src = Hr @ prev[2], 'c'
    if H is None: prev = None; continue
    H = H / H[2, 2]; s = chamfer(img, H)
    # grow bank with well-fitting views that matched weakly (new pan/zoom positions)
    if src == 'k' and n < 120 and s < 1.05 and t - last_add > 15 and len(bank) < 60:
        bank.append((t, F, H)); last_add = t
    c = np.linalg.inv(H) @ np.array([320, 230, 1.0]); cx = float(c[0]/c[2])
    out.append({'t': t, 'H': [round(float(v), 7) for v in H.ravel()], 'n': int(n), 'src': src, 's': round(float(s), 3), 'cx': round(cx, 2)})
    prev = (t, F, H)
    if i % 200 == 0: print(i, len(ts), t, n, src, round(s, 2), 'bank', len(bank), flush=True)
json.dump(out, open(os.path.join(W, 'H_track.json'), 'w'))
s = np.array([o['s'] for o in out]); print('done', len(out), 'of', len(ts), 'score med', np.median(s), 'p90', np.percentile(s, 90), 'good<1.3', (s < 1.3).mean())
