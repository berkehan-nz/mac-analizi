"""Re-detect tile frames at imgsz 1280 (2x upscale) -> work/det_hi.json"""
import os, sys, json, numpy as np, cv2, torch
torch.set_num_threads(4)
from ultralytics import YOLO
W = os.path.join(os.path.dirname(__file__), '..', 'work')
src = open(os.path.join(os.path.dirname(__file__), 'detect.py')).read()
exec(src[src.index('def colfeat'):src.index('cap = cv2.VideoCapture')])
model = YOLO(os.path.join(os.path.dirname(__file__), '..', 'models', 'yolo11m.pt'))
cap = cv2.VideoCapture(os.path.join(W, '..', 'video', 'match_raw.mp4'))
ts = sorted({t for x in json.load(open(os.path.join(W, 'tiles', 'index.json'))) for t in x['t']} | {float(a) for a in sys.argv[1:]})
rows = []
for i in range(0, len(ts), 4):
    imgs = []
    for t in ts[i:i+4]:
        cap.set(cv2.CAP_PROP_POS_MSEC, t*1000); ok, im = cap.read(); imgs.append(im)
    big = [cv2.resize(im, (1280, 720), interpolation=cv2.INTER_CUBIC) for im in imgs]
    res = model.predict(big, imgsz=1280, conf=0.15, classes=[0, 32], verbose=False)
    for t, im, r in zip(ts[i:i+4], imgs, res):
        dets = []
        for b, c, k in zip(r.boxes.xyxy.numpy() / 2, r.boxes.conf.numpy(), r.boxes.cls.numpy()):
            d = {'b': [round(float(v), 1) for v in b], 'c': round(float(c), 3), 'k': int(k)}
            if int(k) == 0: d['f'] = colfeat(im, b)
            dets.append(d)
        rows.append({'t': t, 'd': dets})
    if i % 40 == 0: print(i, len(ts), flush=True)
json.dump(rows, open(os.path.join(W, 'det_hi.json'), 'w'))
