import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import positions as P
W = os.path.join(os.path.dirname(__file__), '..', 'work')
DC = {r['t']: r for r in json.load(open(sys.argv[1]))}; out = sys.argv[2]; ts = [float(a) for a in sys.argv[3:]]
cap = cv2.VideoCapture(os.path.join(W, '..', 'video', 'match_raw.mp4')); tiles = []
for t in ts:
    r = DC[t]; cap.set(cv2.CAP_PROP_POS_MSEC, t*1000); ok, im = cap.read()
    for d in r['d']:
        if d['k'] or d['c'] < .25 or d['f'] is None: continue
        tm = P.team_of(d['f'], d['b'][3] - d['b'][1]); col = {'BIL': (255, 80, 0), 'AB': (0, 200, 0)}.get(tm)
        if col: cv2.rectangle(im, tuple(int(v) for v in d['b'][:2]), tuple(int(v) for v in d['b'][2:]), col, 1)
    x0, y0, x1, y1 = r['crop']; c = cv2.resize(im[y0:y1, x0:x1], (520, 250)); cv2.putText(c, f't{int(t)}', (5, 20), 0, 0.6, (0, 255, 255), 2); tiles.append(c)
while len(tiles) % 2: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i+2]) for i in range(0, len(tiles), 2)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
