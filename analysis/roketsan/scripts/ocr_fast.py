import os, sys, json, time
os.environ['OMP_NUM_THREADS'] = '1'
import onnxruntime as ort
_Orig = ort.InferenceSession
def _Patched(path, sess_options=None, **kw):
    so = sess_options or ort.SessionOptions(); so.intra_op_num_threads = 1; so.inter_op_num_threads = 1
    return _Orig(path, sess_options=so, **kw)
ort.InferenceSession = _Patched
import numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR()
FIELDS = {'A': (220, 248, 16, 35), 'B': (371, 400, 16, 35), 'P': (413, 436, 16, 35), 'CLK': (438, 492, 16, 35),
          'SC': (496, 525, 16, 35), 'FA': (226, 246, 0, 14), 'FB': (376, 396, 0, 14)}
d = np.load(sys.argv[1]); S, T = d['strips'], d['times']; OUT = sys.argv[2]
def prep(c, red=False):
    if red:
        b, g, r = cv2.split(c.astype(np.int16))
        m = np.clip((r - (g + b) / 2) * 3, 0, 255).astype(np.uint8); c = cv2.cvtColor(255 - m, cv2.COLOR_GRAY2BGR)
    c = cv2.resize(c, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    return cv2.copyMakeBorder(c, 12, 12, 12, 12, cv2.BORDER_REPLICATE)
def key(c, red=False):
    if red:
        b, g, r = cv2.split(c.astype(np.int16)); m = (r - (g + b) / 2) > 40
    else:
        g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY); m = g > 150
    return m.astype(np.uint8)
cache = {k: [] for k in FIELDS}; calls = 0
def read(k, crop):
    global calls
    red = (k == 'SC'); kk = key(crop, red)
    for ck, txt in cache[k]:
        if ck.shape == kk.shape and np.mean(ck != kk) < 0.035: return txt
    res, _ = ocr(prep(crop, red), use_det=False, use_cls=False); calls += 1
    txt = next((x for x in res[0] if isinstance(x, str)), '') if res else ''
    if k != 'CLK': cache[k].append((kk, txt))
    return txt
def present(s):
    nb = s[18:33, 110:210].reshape(-1, 3).mean(0); bk = s[18:33, 260:360].reshape(-1, 3).mean(0)
    return bool(nb[0] > 95 and nb[0] - nb[1] > 8 and bk[2] - bk[0] > 15)
rows = []; t0 = time.time(); idx = list(range(0, len(S), 2)); prevAB = None
for n, i in enumerate(idx):
    s = S[i]; r = {'i': int(i), 't': float(T[i]), 'present': present(s)}
    if r['present']:
        for k in ('A', 'B', 'P', 'SC'):
            x0, x1, y0, y1 = FIELDS[k]; r[k] = read(k, s[y0:y1, x0:x1])
        if n % 4 == 0:
            for k in ('FA', 'FB'):
                x0, x1, y0, y1 = FIELDS[k]; r[k] = read(k, s[y0:y1, x0:x1])
        ab = (r['A'], r['B'])
        if n % 5 == 0 or ab != prevAB:
            x0, x1, y0, y1 = FIELDS['CLK']; r['CLK'] = read('CLK', s[y0:y1, x0:x1])
            if ab != prevAB and rows and rows[-1].get('present') and 'CLK' not in rows[-1]:
                j = rows[-1]['i']; rows[-1]['CLK'] = read('CLK', S[j][y0:y1, x0:x1])
        prevAB = ab
    rows.append(r)
    if n % 500 == 0:
        print(f'progress {n}/{len(idx)} {100*n/len(idx):.0f}% ocr_calls {calls} elapsed {time.time()-t0:.0f}s', flush=True)
json.dump(rows, open(OUT, 'w'))
print('done', len(rows), 'ocr calls', calls, f'{time.time()-t0:.0f}s', flush=True)
