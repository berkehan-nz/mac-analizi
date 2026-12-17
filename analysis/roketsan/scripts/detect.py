import os, sys, json, time
import numpy as np, cv2, torch
torch.set_num_threads(int(os.environ.get('NT', '2')))
from ultralytics import YOLO
VID, OUT, T0, T1, STEP = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
model = YOLO(os.path.join(os.path.dirname(__file__), '..', 'models', 'yolo11m.pt'))
def present(fr):
    s = fr[316:356]
    nb = s[18:33, 110:210].reshape(-1,3).mean(0); bk = s[18:33, 260:360].reshape(-1,3).mean(0)
    return bool(nb[0] > 95 and nb[0]-nb[1] > 8 and bk[2]-bk[0] > 15)
def colfeat(img, b):
    x0, y0, x1, y1 = [int(round(v)) for v in b]
    h = y1 - y0; w = x1 - x0
    if h < 12 or w < 5: return None
    def region(a, bb):
        ya, yb = y0 + int(a*h), y0 + int(bb*h); xa, xb = x0 + int(0.25*w), x1 - int(0.25*w)
        r = img[max(ya,0):max(yb,1), max(xa,0):max(xb,1)]
        if r.size == 0: return [0]*8
        hsv = cv2.cvtColor(r, cv2.COLOR_BGR2HSV).reshape(-1,3).astype(int)
        H, S, V = hsv[:,0], hsv[:,1], hsv[:,2]
        red = ((H < 10) | (H > 165)) & (S > 90) & (V > 60)
        white = (S < 50) & (V > 150)
        dark = V < 70
        blue = (H >= 95) & (H <= 132) & (S > 50) & (V > 35)
        green = (H >= 35) & (H <= 92) & (S > 55) & (V > 40)
        return [float(red.mean()), float(white.mean()), float(dark.mean()), float(S.mean()), float(V.mean()), float(np.median(H)), float(blue.mean()), float(green.mean())]
    return region(0.18, 0.45) + region(0.5, 0.72)
cap = cv2.VideoCapture(VID); rows = []; t = T0; tick = time.time()
batch, meta = [], []
def flush():
    global batch, meta
    if not batch: return
    res = model.predict(batch, imgsz=640, conf=0.2, classes=[0, 32], verbose=False)
    for (tt, img), r in zip(meta, res):
        dets = []
        for b, c, k in zip(r.boxes.xyxy.numpy(), r.boxes.conf.numpy(), r.boxes.cls.numpy()):
            d = {'b': [round(float(v), 1) for v in b], 'c': round(float(c), 3), 'k': int(k)}
            if int(k) == 0:
                d['f'] = colfeat(img, b)
            dets.append(d)
        rows.append({'t': round(tt, 2), 'd': dets})
    batch, meta = [], []
while t < T1:
    cap.set(cv2.CAP_PROP_POS_MSEC, t*1000); ok, img = cap.read()
    if not ok: break
    if present(img):
        batch.append(img); meta.append((t, img))
        if len(batch) == 8: flush()
    t += STEP
    nstep = int(round((t - T0) / STEP))
    if nstep % 100 == 0:
        print(f'progress {100*(t-T0)/(T1-T0):.0f}% t={t:.0f} frames={len(rows)} elapsed {time.time()-tick:.0f}s', flush=True)
flush()
json.dump(rows, open(OUT, 'w'))
print('done', OUT, len(rows), f'{time.time()-tick:.0f}s')
