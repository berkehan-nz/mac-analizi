"""Detect players on an upscaled crop of the attacked half court. usage: det_crop.py out.json t1 t2 ... | @file"""
import os, sys, json, numpy as np, cv2, torch
torch.set_num_threads(4)
from ultralytics import YOLO
W = os.path.join(os.path.dirname(__file__), '..', 'work')
src = open(os.path.join(os.path.dirname(__file__), 'detect.py')).read()
exec(src[src.index('def colfeat'):src.index('cap = cv2.VideoCapture')])
model = YOLO(os.path.join(os.path.dirname(__file__), '..', 'models', 'yolo11m.pt'))
cap = cv2.VideoCapture(os.path.join(W, '..', 'video', 'match_raw.mp4'))
T = {round(o['t'], 1): (np.array(o['H']).reshape(3, 3), o['cx']) for o in json.load(open(os.path.join(W, 'H_track.json')))}
args = sys.argv[2:]
if args and args[0].startswith('@'): args = open(args[0][1:]).read().split()
jobs = [(float(a.split(':')[0]), a.split(':')[1]) if ':' in a else (float(a), None) for a in args]
rows = []
for n, (t, sd) in enumerate(jobs):
    if round(t, 1) not in T: continue
    H, cx = T[round(t, 1)]; sd = sd or ('R' if cx > 0 else 'L')
    sx = 1 if sd == 'R' else -1
    P = np.array([[sx*(14 - d), l, 1] for d in (0, float(os.environ.get('DMAX', 11))) for l in (-7.6, 7.6)]) @ H.T; P = P[:, :2] / P[:, 2:]
    x0, x1 = max(0, P[:, 0].min() - 25), min(640, P[:, 0].max() + 25)
    y0, y1 = max(0, P[:, 1].min() - 70), min(360, P[:, 1].max() + 10)
    x0, x1, y0, y1 = int(x0), int(x1), int(y0), int(y1)
    cap.set(cv2.CAP_PROP_POS_MSEC, t*1000); ok, im = cap.read()
    if not ok or x1 - x0 < 50: continue
    crop = im[y0:y1, x0:x1]; s = 1280 / crop.shape[1]
    big = cv2.resize(crop, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    r = model.predict(big, imgsz=1280, conf=0.2, classes=[0, 32], verbose=False)[0]
    dets = []
    for b, c, k in zip(r.boxes.xyxy.numpy(), r.boxes.conf.numpy(), r.boxes.cls.numpy()):
        bb = [float(b[0]/s + x0), float(b[1]/s + y0), float(b[2]/s + x0), float(b[3]/s + y0)]
        d = {'b': [round(v, 1) for v in bb], 'c': round(float(c), 3), 'k': int(k)}
        if int(k) == 0: d['f'] = colfeat(big, b)   # colour features from the upscaled crop
        dets.append(d)
    rows.append({'t': t, 'side': sd, 'd': dets, 'crop': [x0, y0, x1, y1]})
    if n % 50 == 0: print(n, len(jobs), flush=True)
json.dump(rows, open(sys.argv[1], 'w'))
