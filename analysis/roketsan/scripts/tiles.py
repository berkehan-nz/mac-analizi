"""Frame tiles per half-court possession for visual scheme classification."""
import sys, os, json, numpy as np, cv2
W = os.path.join(os.path.dirname(__file__), '..', 'work')
R = json.load(open(os.path.join(W, 'def_feats2.json')))
B = json.load(open(os.path.join(W, 'final2_base.json')))
side = {i: p['side'] for i, p in enumerate(B['poss'])}
T = {round(o['t']): o for o in json.load(open(os.path.join(W, 'H_track.json'))) if o['s'] < 2.4}
cap = cv2.VideoCapture(os.path.join(W, '..', 'video', 'match_raw.mp4'))
def grab(t): cap.set(cv2.CAP_PROP_POS_MSEC, t*1000); ok, fr = cap.read(); return fr
idx = []
for r in R:
    if r['dur'] < 9: continue
    sg = 1 if side[r['k']] == 'R' else -1
    q = [t for t in range(int(r['v0']) + 3, int(r['v1']) - 1) if t in T and T[t]['cx'] * sg > 3.0]
    if len(q) < 4: continue
    q = q[-min(len(q), 24):]          # last 24 s of the possession in the attacking half
    pick = [q[int(len(q) * f)] for f in (0.2, 0.55, 0.9)]
    n = 3 if r['def'] == 'BIL' else 2
    pick = pick if n == 3 else pick[1:]
    ims = []
    for j, t in enumerate(pick):
        im = grab(t); cv2.putText(im, f"{'ABC'[j]}", (590, 40), 0, 1.0, (0, 255, 255), 2); ims.append(im)
    cv2.imwrite(os.path.join(W, 'tiles', f"p{r['k']:03d}.jpg"), np.vstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 82])
    idx.append({'k': r['k'], 'def': r['def'], 'q': r['q'], 't': pick})
json.dump(idx, open(os.path.join(W, 'tiles', 'index.json'), 'w'))
print(len(idx), {d: sum(1 for x in idx if x['def'] == d) for d in ('BIL', 'AB')})
