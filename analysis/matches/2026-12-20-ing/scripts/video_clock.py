"""Yayın videosunun skor bandından saniyede bir çeyrek, oyun saati ve skoru okur (CBL yayın grafiği, 640x360).
Kullanım: python3 video_clock.py <video.mp4> <out.json>
Alan konumları Roketsan maçı videosuyla aynı yayın şablonundan (analysis/roketsan/scripts/ocr_fast.py)."""
import os, sys, json, time
os.environ['OMP_NUM_THREADS'] = '2'
import numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR()
SRC, OUT = sys.argv[1], sys.argv[2]
FIELDS = {'A': (220, 248, 16, 35), 'B': (371, 400, 16, 35), 'P': (413, 436, 16, 35), 'CLK': (438, 492, 16, 35)}
def present(s):
    nb = s[18:33, 110:210].reshape(-1, 3).mean(0); bk = s[18:33, 260:360].reshape(-1, 3).mean(0)
    return bool(nb[0] > 95 and nb[0] - nb[1] > 8 and bk[2] - bk[0] > 15)
def prep(c):
    c = cv2.resize(c, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    return cv2.copyMakeBorder(c, 12, 12, 12, 12, cv2.BORDER_REPLICATE)
cache = {k: [] for k in FIELDS}; calls = 0
def read(k, crop):
    global calls
    kk = (cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY) > 150).astype(np.uint8)
    for ck, txt in cache[k]:
        if ck.shape == kk.shape and np.mean(ck != kk) < 0.03: return txt
    res, _ = ocr(prep(crop), use_det=False, use_cls=False); calls += 1
    txt = next((x for x in res[0] if isinstance(x, str)), '') if res else ''
    cache[k].append((kk, txt)); cache[k] = cache[k][-400:]
    return txt
cap = cv2.VideoCapture(SRC); fps = cap.get(cv2.CAP_PROP_FPS); step = int(round(fps)); i = 0; rows = []; t0 = time.time()
while True:
    if not cap.grab(): break
    if i % step == 0:
        ok, fr = cap.retrieve()
        if ok:
            s = fr[316:356, 0:640]; r = {'t': round(i / fps, 2), 'present': present(s)}
            if r['present']:
                for k, (x0, x1, y0, y1) in FIELDS.items(): r[k] = read(k, s[y0:y1, x0:x1])
            rows.append(r)
            if len(rows) % 600 == 0: print(f'{len(rows)} s, ocr calls {calls}, {time.time() - t0:.0f}s', flush=True)
    i += 1
json.dump(rows, open(OUT, 'w'))
print('done', len(rows), 'calls', calls, f'{time.time() - t0:.0f}s', flush=True)
