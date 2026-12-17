import numpy as np, cv2
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize
from court import court_lines, densify
CX, CY = 320.0, 180.0
MODEL = np.vstack([densify(l, 0.08) for l in court_lines()])
MODEL3 = np.hstack([MODEL, np.zeros((len(MODEL),1))])
def rot(pan, tilt, roll):
    R0 = np.array([[1,0,0],[0,0,-1],[0,1,0]], float)   # look +Y, image-down = -Z
    cp, sp = np.cos(pan), np.sin(pan)
    Rp = np.array([[cp,-sp,0],[sp,cp,0],[0,0,1]])        # yaw about world Z (positive = turn left toward -X? sign handled by fit)
    ct, st = np.cos(tilt), np.sin(tilt)
    Rt = np.array([[1,0,0],[0,ct,-st],[0,st,ct]])        # pitch about camera x
    cr, sr = np.cos(roll), np.sin(roll)
    Rr = np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])
    return Rr @ Rt @ R0 @ Rp
def Hmat(C, pan, tilt, roll, f):
    K = np.array([[f,0,CX],[0,f,CY],[0,0,1.]])
    R = rot(pan, tilt, roll)
    H = K @ np.column_stack([R[:,0], R[:,1], -R @ np.asarray(C, float)])
    return H / H[2,2]
def proj(H, P):
    p = np.hstack([P, np.ones((len(P),1))]) @ H.T
    return p[:,:2] / p[:,2:3], p[:,2]
def line_mask(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    w = np.clip(hsv[...,2].astype(int) - hsv[...,1].astype(int), 0, 255).astype(np.uint8)
    th = cv2.morphologyEx(w, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9,9)))
    m = (th > 15).astype(np.uint8)
    m[316:, :] = 0; m[:105, :] = 0
    return m
def dist_map(img):
    m = line_mask(img)
    return cv2.distanceTransform((1-m).astype(np.uint8), cv2.DIST_L2, 3).astype(np.float32)
def cost_H(H, dt, trunc=6.0, ylo=112, yhi=312):
    # project model points; must be in front of camera
    p, z = proj(H, MODEL)
    ok = (z > 0) & (p[:,0] >= 1) & (p[:,0] < 638) & (p[:,1] >= ylo) & (p[:,1] < yhi)
    n = ok.sum()
    if n < 80: return 50.0, n
    d = map_coordinates(dt, [p[ok,1], p[ok,0]], order=1, mode='nearest')
    return float(np.minimum(d, trunc).mean()), n

def fit_frame(dt, C, v0, n_ref=None, iters=1):
    """optimize pan,tilt,roll,f with fixed C; coverage-penalized chamfer"""
    def f(v):
        if not (np.radians(3) < v[1] < np.radians(45)) or abs(v[2]) > 0.08 or not (300 < v[3] < 3000): return 99
        c, n = cost_H(Hmat(C, *v), dt)
        pen = 0 if n_ref is None else max(0, (0.6*n_ref - n)/max(n_ref,1))*10
        return c + pen
    best = None; v = np.array(v0, float)
    for _ in range(iters):
        r = minimize(f, v, method='Powell', options={'maxiter':6000,'xtol':1e-5,'ftol':1e-6})
        if best is None or r.fun < best.fun: best = r
        v = r.x
    return best.x, best.fun

def search_frame(dt, C, pans=None, tilts=None, fs=None, topk=4):
    pans = np.radians(np.arange(-64, 65, 3)) if pans is None else pans
    tilts = np.radians(np.arange(6, 34, 2.5)) if tilts is None else tilts
    fs = [520, 620, 720, 850, 1000, 1180, 1400] if fs is None else fs
    cands = []
    for p in pans:
        for t in tilts:
            for f in fs:
                c, n = cost_H(Hmat(C, p, t, 0.0, f), dt)
                if n > 300: cands.append((c - 0.0002*n, p, t, f, n))
    cands.sort(key=lambda x: x[0])
    best = None
    for c, p, t, f, n in cands[:topk]:
        v, fun = fit_frame(dt, C, [p, t, 0.0, f], n_ref=n)
        c2, n2 = cost_H(Hmat(C, *v), dt)
        sc = c2 - 0.0002*n2
        if best is None or sc < best[0]: best = (sc, v, c2, n2)
    return best[1], best[2], best[3]

GRID = np.array([[x, y] for x in np.linspace(-15, 15, 31) for y in np.linspace(-8, 8, 9)])
def params_from_H(Ht, C, v0):
    p_t, z_t = proj(Ht, GRID)
    ok = (z_t > 0) & (p_t[:,0] > -200) & (p_t[:,0] < 840) & (p_t[:,1] > 60) & (p_t[:,1] < 420)
    if ok.sum() < 8: return None, 1e9
    P = GRID[ok]; pt = p_t[ok]
    def f(v):
        p, z = proj(Hmat(C, *v), P)
        if (z <= 0).any(): return 1e9
        return np.mean(np.sum((p - pt)**2, 1))
    best = None
    for dp in [0, -0.3, 0.3]:
        w = np.array(v0, float); w[0] += dp
        r = minimize(f, w, method='Nelder-Mead', options={'maxiter': 4000, 'xatol': 1e-6, 'fatol': 1e-4})
        if best is None or r.fun < best.fun: best = r
    return best.x, np.sqrt(best.fun)

# ---- region (blue paint vs wood) term ----
def _region_pts():
    g = np.array([[x, y] for x in np.arange(-13.7, 13.71, 0.4) for y in np.arange(-7.1, 7.11, 0.4)])
    ax = np.abs(g[:,0]); ay = np.abs(g[:,1])
    paint = (ay < 2.15) & (ax > 8.5) & (ax < 13.7)
    wood = ~((ay < 2.85) & (ax > 7.8)) & (np.hypot(g[:,0], g[:,1]) > 3.0)
    return g[paint], g[wood]
RP_PAINT, RP_WOOD = _region_pts()
def blue_mask(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    return ((hsv[...,0] > 92) & (hsv[...,0] < 128) & (hsv[...,1] > 70)).astype(np.float32)
def region_cost(H, bm, ylo=112, yhi=312):
    tot = 0; bad = 0
    for P, want in ((RP_PAINT, 1), (RP_WOOD, 0)):
        p, z = proj(H, P)
        ok = (z > 0) & (p[:,0] >= 0) & (p[:,0] < 639) & (p[:,1] >= ylo) & (p[:,1] < yhi)
        if ok.sum() == 0: continue
        v = bm[p[ok,1].astype(int), p[ok,0].astype(int)]
        w = 3.0 if want == 1 else 1.0
        bad += w * (np.abs(v - want)).sum(); tot += w * ok.sum()
    return (bad / tot) if tot > 0 else 1.0, tot
def cost2(H, dt, bm):
    c, n = cost_H(H, dt); r, nt = region_cost(H, bm)
    return c + 8.0 * r, n
def fit_frame2(dt, bm, C, v0, n_ref=None):
    def f(v):
        if not (np.radians(3) < v[1] < np.radians(45)) or abs(v[2]) > 0.08 or not (300 < v[3] < 3000): return 99
        c, n = cost2(Hmat(C, *v), dt, bm)
        pen = 0 if n_ref is None else max(0, (0.6*n_ref - n)/max(n_ref,1))*10
        return c + pen
    r = minimize(f, np.array(v0, float), method='Powell', options={'maxiter':6000,'xtol':1e-5,'ftol':1e-6})
    return r.x, r.fun
def search_frame2(img, C, topk=6, prior_pan=None):
    dt = dist_map(img); bm = blue_mask(img)
    pans = np.radians(np.arange(-64, 65, 3)) if prior_pan is None else prior_pan + np.radians(np.arange(-15, 15.1, 2.5))
    cands = []
    for p in pans:
        for t in np.radians(np.arange(5, 32, 2.5)):
            for f in [520, 620, 720, 850, 1000, 1200]:
                c, n = cost2(Hmat(C, p, t, 0.0, f), dt, bm)
                if n > 300: cands.append((c, p, t, f, n))
    cands.sort(key=lambda x: x[0])
    best = None
    for c, p, t, f, n in cands[:topk]:
        v, fun = fit_frame2(dt, bm, C, [p, t, 0.0, f], n_ref=n)
        c2, n2 = cost2(Hmat(C, *v), dt, bm)
        if best is None or c2 < best[0]: best = (c2, v, n2)
    return best[1], best[0], best[2]

_IMG_PTS = np.array([[x, y] for x in np.arange(10, 640, 30) for y in np.arange(150, 306, 22)], float)
def coverage(H):
    Hi = np.linalg.inv(H)
    p = np.hstack([_IMG_PTS, np.ones((len(_IMG_PTS),1))]) @ Hi.T
    w = p[:,2]; q = p[:,:2] / w[:,None]
    # point must be in front (consistent sign with a court point) and inside extended court
    sgn = np.sign((Hi @ np.array([320, 250, 1.0]))[2])
    ok = (np.sign(w) == sgn) & (np.abs(q[:,0]) < 16.0) & (np.abs(q[:,1]) < 10.0)
    return ok.mean()
def cost3(H, dt, bm):
    c, n = cost_H(H, dt); r, nt = region_cost(H, bm); cov = coverage(H)
    return c + 8.0 * r + 12.0 * max(0, 0.92 - cov), n
def fit_frame3(dt, bm, C, v0):
    def f(v):
        if not (np.radians(3) < v[1] < np.radians(45)) or abs(v[2]) > 0.08 or not (300 < v[3] < 3000): return 99
        return cost3(Hmat(C, *v), dt, bm)[0]
    r = minimize(f, np.array(v0, float), method='Powell', options={'maxiter':6000,'xtol':1e-5,'ftol':1e-6})
    return r.x, r.fun
def search_frame3(img, C, topk=6, pans=None):
    dt = dist_map(img); bm = blue_mask(img)
    pans = np.radians(np.arange(-64, 65, 3)) if pans is None else pans
    cands = []
    for p in pans:
        for t in np.radians(np.arange(5, 32, 2.5)):
            for f in [520, 620, 720, 850, 1000, 1200]:
                H = Hmat(C, p, t, 0.0, f)
                c, n = cost3(H, dt, bm)
                cands.append((c, p, t, f, n))
    cands.sort(key=lambda x: x[0])
    best = None
    for c, p, t, f, n in cands[:topk]:
        v, fun = fit_frame3(dt, bm, C, [p, t, 0.0, f])
        if best is None or fun < best[0]: best = (fun, v)
    return best[1], best[0]

C_NOM = np.array([2.6, -12.5, 4.6])
def ok_params(w):
    C, v = w[:3], w[3:]
    return (np.radians(2) < v[1] < np.radians(50)) and abs(v[2]) < 0.1 and (250 < v[3] < 3500) \
        and (-6 < C[0] < 10) and (-22 < C[1] < -8.5) and (2.0 < C[2] < 9.0)
def cost7(w, dt, bm, prior=0.02):
    if not ok_params(w): return 99.0
    H = Hmat(w[:3], *w[3:])
    c = cost3(H, dt, bm)[0]
    return c + prior * np.sum((w[:3] - C_NOM)**2)
def fit7(dt, bm, w0, prior=0.02, maxiter=3000):
    r = minimize(lambda w: cost7(w, dt, bm, prior), np.array(w0, float), method='Powell',
                 options={'maxiter': maxiter, 'xtol': 1e-4, 'ftol': 1e-5})
    return r.x, r.fun
def w_from_H(Ht, w0):
    p_t, z_t = proj(Ht, GRID)
    ok = (z_t > 0) & (p_t[:,0] > -60) & (p_t[:,0] < 700) & (p_t[:,1] > 100) & (p_t[:,1] < 380)
    if ok.sum() < 8: return np.array(w0, float), 1e9
    P = GRID[ok]; pt = p_t[ok]
    def f(w):
        if not ok_params(w): return 1e9
        p, z = proj(Hmat(w[:3], *w[3:]), P)
        if (z <= 0).any(): return 1e9
        return np.mean(np.sum((p - pt)**2, 1)) + 0.5*np.sum((w[:3]-C_NOM)**2)
    r = minimize(f, np.array(w0, float), method='Nelder-Mead', options={'maxiter': 3000, 'xatol': 1e-5, 'fatol': 1e-3})
    return r.x, np.sqrt(max(r.fun, 0))
