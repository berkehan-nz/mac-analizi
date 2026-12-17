import sys, json, numpy as np, cv2
sys.path.insert(0, 'scripts')
from court import court_lines, densify
def overlay(img, H, col=(0,0,255)):
    im = img.copy()
    for l in court_lines():
        P = densify(l, 0.1); p = np.hstack([P, np.ones((len(P), 1))]) @ H.T; z = p[:, 2]; q = (p[:, :2] / z[:, None])
        for a, b, za, zb in zip(q[:-1], q[1:], z[:-1], z[1:]):
            if za * z.mean() > 0 and zb * z.mean() > 0 and np.abs(a).max() < 3000 and np.abs(b).max() < 3000: cv2.line(im, tuple(a.astype(int)), tuple(b.astype(int)), col, 1)
    return im
