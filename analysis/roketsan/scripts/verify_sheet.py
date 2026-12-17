import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import positions as P
W = os.path.join(os.path.dirname(__file__), '..', 'work')
DC = {r['t']: r for r in json.load(open(sys.argv[1]))}; meta = {int(k): v for k, v in json.load(open(sys.argv[2])).items()}
DT = sys.argv[3]; out = sys.argv[4]; ks = [int(a) for a in sys.argv[5:]]
cap = cv2.VideoCapture(os.path.join(W, '..', 'video', 'match_raw.mp4'))
def score(r):
    H, c = P.H_at(r['t']); Hi = np.linalg.inv(H); s = 0; top = mid = 0
    for d in r['d']:
        if d['k'] or d['c'] < .25 or d['f'] is None: continue
        x0, y0, x1, y1 = d['b']; p = Hi @ np.array([(x0+x1)/2, y1, 1.]); X, Y = p[0]/p[2], p[1]/p[2]
        dd, ll = (X + 14, -Y) if r['side'] == 'L' else (14 - X, Y)
        if P.team_of(d['f'], y1 - y0) == DT:
            s += 1; top |= (7 <= dd < 10.8 and abs(ll) < 2.6); mid |= (4 <= dd < 7 and abs(ll) < 2)
    return (top and mid, s)
tiles = []
for k in ks:
    rs = [DC[t] for t in meta[k] if t in DC]; r = max(rs, key=score)
    cap.set(cv2.CAP_PROP_POS_MSEC, r['t']*1000); ok, im = cap.read()
    for d in r['d']:
        if d['k'] or d['c'] < .25 or d['f'] is None: continue
        tm = P.team_of(d['f'], d['b'][3] - d['b'][1]); col = {'BIL': (255, 80, 0), 'AB': (0, 200, 0), 'REF': (0, 0, 0)}.get(tm)
        if col: cv2.rectangle(im, tuple(int(v) for v in d['b'][:2]), tuple(int(v) for v in d['b'][2:]), col, 1)
    x0, y0, x1, y1 = r['crop']; c = im[y0:y1, x0:x1]; c = cv2.resize(c, (640, int(640 * c.shape[0] / c.shape[1])))
    c = cv2.resize(c, (640, 300)) if c.shape[0] > 300 else np.vstack([c, np.zeros((300 - c.shape[0], 640, 3), np.uint8)])
    cv2.putText(c, f'k{k} t{int(r["t"])}', (5, 22), 0, 0.7, (0, 255, 255), 2); tiles.append(c)
if len(tiles) % 2: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i+2]) for i in range(0, len(tiles), 2)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
