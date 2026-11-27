"""Render review sheets for made field goals: frames before the scoreboard change with a projected court grid.
Grid labels are in attacking-basket coordinates: d = meters from attacked baseline, lateral marks every 2 m."""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from cam import Hmat
from court import draw_court
W = os.path.join(os.path.dirname(__file__), '..', 'work')
cam = {}
import glob
for f in glob.glob(os.path.join(W, 'cam_[0-9]*.json')):
    for r in json.load(open(f)):
        if 'w' in r and r.get('cost', 9) < 3.6: cam[round(r['t'])] = np.array(r['w'])
def H_at(t):
    a, b = int(np.floor(t)), int(np.ceil(t))
    if a in cam and b in cam:
        u = t - a; w = cam[a] * (1 - u) + cam[b] * u
    elif a in cam: w = cam[a]
    elif b in cam: w = cam[b]
    else:
        near = [k for k in cam if abs(k - t) <= 2]
        if not near: return None
        w = cam[min(near, key=lambda k: abs(k - t))]
    return Hmat(w[:3], *w[3:])
def proj(H, P):
    p = np.hstack([P, np.ones((len(P), 1))]) @ H.T; return p[:, :2] / p[:, 2:3], p[:, 2]
def grid_overlay(img, H, side):
    # draw iso-lines of d (distance from attacked baseline) every 2 m and lateral every 2.5 m
    sgn = -1 if side == 'L' else 1
    for d in range(2, 15, 2):
        X = (-14 + d) if side == 'L' else (14 - d)
        P = np.array([[X, y] for y in np.linspace(-7.5, 7.5, 30)]); p, z = proj(H, P)
        p = p[z > 0].astype(int); cv2.polylines(img, [p], False, (0, 200, 255), 1, cv2.LINE_AA)
        q = p[len(p) // 2] if len(p) else None
        if q is not None and 0 < q[0] < 630 and 100 < q[1] < 330: cv2.putText(img, f'd{d}', (q[0] + 2, q[1] - 2), 0, 0.4, (0, 220, 255), 1)
    for lat in [-5, -2.5, 0, 2.5, 5]:
        Y = -lat if side == 'L' else lat
        xs = np.linspace(-14, -1, 30) if side == 'L' else np.linspace(1, 14, 30)
        P = np.array([[x, Y] for x in xs]); p, z = proj(H, P)
        p = p[z > 0].astype(int); cv2.polylines(img, [p], False, (255, 120, 255), 1, cv2.LINE_AA)
        if len(p):
            q = p[len(p) // 3]
            if 0 < q[0] < 630 and 100 < q[1] < 330: cv2.putText(img, f'L{lat:+g}', (q[0] + 2, q[1] + 10), 0, 0.38, (255, 150, 255), 1)
    return img
if __name__ == '__main__':
    events = json.load(open(sys.argv[1]))  # list of {id,t,team,pts,side}
    outdir = sys.argv[2]; os.makedirs(outdir, exist_ok=True)
    cap = cv2.VideoCapture(os.path.join(W, '..', 'video', 'match_raw.mp4'))
    offs = [-4.5, -3.5, -2.5, -1.5]
    sheets = []
    rows = []
    for e in events:
        tiles = []
        for o in offs:
            t = e['t'] + o
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, img = cap.read()
            if not ok: img = np.zeros((360, 640, 3), np.uint8)
            H = H_at(t)
            if H is not None:
                draw_court(img, H, (255, 255, 255), 1); grid_overlay(img, H, e['side'])
            cv2.putText(img, f"#{e['id']} {e['team']} {e['pts']}p  t{o:+.1f}", (8, 22), 0, 0.6, (0, 255, 0), 2)
            tiles.append(img[:320])
        rows.append(np.hstack(tiles))
        if len(rows) == 3:
            sheets.append(np.vstack(rows)); rows = []
    if rows: sheets.append(np.vstack(rows + [np.zeros_like(rows[0])] * (3 - len(rows))))
    for k, s in enumerate(sheets):
        cv2.imwrite(os.path.join(outdir, f'sheet_{k:02d}.jpg'), cv2.resize(s, None, fx=0.75, fy=0.75), [cv2.IMWRITE_JPEG_QUALITY, 82])
    print('sheets', len(sheets))
