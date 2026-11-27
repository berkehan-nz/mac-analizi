import numpy as np, cv2, sys, json
sys.path.insert(0, sys.path[0])
from court import *
from scipy.optimize import minimize
def white_mask(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    w = np.clip(hsv[...,2].astype(int) - hsv[...,1].astype(int), 0, 255).astype(np.uint8)
    th = cv2.morphologyEx(w, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9,9)))
    m = (th > 15).astype(np.uint8)
    m[316:, :] = 0; m[:110, :] = 0
    return m
def score(H, dt, pts_model, w=640, h=360):
    p = project(H, pts_model)
    ok = (p[:,0] >= 0) & (p[:,0] < w-1) & (p[:,1] >= 112) & (p[:,1] < 314)
    if ok.sum() < 50: return 1e3, ok.sum()
    d = dt[p[ok,1].astype(int), p[ok,0].astype(int)]
    d = np.minimum(d, 6.0)
    return d.mean(), ok.sum()
def refine(img, src_court, dst_img, iters=3):
    H0, _ = cv2.findHomography(np.array(src_court, np.float32), np.array(dst_img, np.float32))
    m = white_mask(img)
    dt = cv2.distanceTransform((1-m).astype(np.uint8), cv2.DIST_L2, 3)
    model = np.vstack([densify(l, 0.1) for l in court_lines()])
    dst0 = np.array(dst_img, np.float64)
    def f(v):
        d = dst0 + v.reshape(-1,2)
        H, _ = cv2.findHomography(np.array(src_court, np.float32), d.astype(np.float32))
        if H is None: return 1e3
        s, n = score(H, dt, model)
        return s + 0.002*np.sum(v**2)
    best = None
    for k in range(iters):
        v0 = np.zeros(dst0.size) if best is None else best.x
        r = minimize(f, v0, method='Powell', options={'maxiter': 4000, 'xtol': 0.05, 'ftol': 1e-4})
        if best is None or r.fun < best.fun: best = r
    d = dst0 + best.x.reshape(-1,2)
    H, _ = cv2.findHomography(np.array(src_court, np.float32), d.astype(np.float32))
    return H, best.fun, m
if __name__ == '__main__':
    cfg = json.loads(sys.argv[2]); img = cv2.imread(sys.argv[1])
    src = [c[0] for c in cfg]; dst = [c[1] for c in cfg]
    H0, _ = cv2.findHomography(np.array(src, np.float32), np.array(dst, np.float32))
    H, f, m = refine(img, src, dst)
    print('final cost', round(f,3)); print(json.dumps(H.tolist()))
    out = img.copy(); draw_court(out, H0, (0,0,255), 1); draw_court(out, H, (0,255,255), 1)
    out[m>0] = (out[m>0]*0.5 + np.array([255,0,255])*0.5).astype(np.uint8)
    cv2.imwrite(sys.argv[3], cv2.resize(out, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC))
    np.save(sys.argv[3].replace('.png','_H.npy'), H)

def refine_from_H(img, H_init, iters=2):
    cand = np.array([[x, y] for x in np.arange(-14, 14.1, 2.0) for y in [-7.5, -3.5, 0, 3.5, 7.5]], float)
    p = project(H_init, cand)
    ok = (p[:,0] > 10) & (p[:,0] < 630) & (p[:,1] > 115) & (p[:,1] < 310)
    sel = cand[ok]
    if len(sel) < 4: return H_init, 99, None
    # pick 6 well-spread points
    idx = [np.argmin(sel[:,0]+sel[:,1]), np.argmax(sel[:,0]+sel[:,1]), np.argmin(sel[:,0]-sel[:,1]), np.argmax(sel[:,0]-sel[:,1])]
    c = sel.mean(0); idx.append(int(np.argmin(((sel-c)**2).sum(1))))
    idx = list(dict.fromkeys(idx))
    src = sel[idx]; dst = project(H_init, src)
    H, f, m = refine(img, src.tolist(), dst.tolist(), iters)
    return H, f, m
