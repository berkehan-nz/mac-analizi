import numpy as np, cv2
# FIBA court model, meters. Origin center. x: -14 (left basket) .. +14 ; y: -7.5 (near/camera side) .. +7.5 (far)
L, W = 28.0, 15.0
def arc(cx, cy, r, a0, a1, n=60):
    a = np.linspace(a0, a1, n); return np.stack([cx + r*np.cos(a), cy + r*np.sin(a)], 1)
def half_lines(side):  # side=-1 left, +1 right
    s = side; bx = s*14.0; hoop = bx - s*1.575
    lines = []
    lines.append(np.array([[bx, -7.5], [bx, 7.5]]))                       # baseline
    lines.append(np.array([[bx, -2.45], [bx - s*5.8, -2.45], [bx - s*5.8, 2.45], [bx, 2.45]]))  # paint
    a = np.linspace(-np.pi/2, np.pi/2, 40) if s < 0 else np.linspace(np.pi/2, 3*np.pi/2, 40)
    lines.append(np.stack([bx - s*5.8 + 1.8*np.cos(a), 1.8*np.sin(a)], 1))  # FT circle (outer half)
    # 3pt
    xj = hoop + (-s)*np.sqrt(6.75**2 - 6.6**2) * (1)
    xj = hoop - s*np.sqrt(6.75**2 - 6.6**2)*(-1) if False else hoop + (-s)*(-1)*np.sqrt(6.75**2-6.6**2)
    ang = np.arcsin(6.6/6.75)
    if s < 0: a = np.linspace(-ang, ang, 60)
    else:     a = np.linspace(np.pi - ang, np.pi + ang, 60)
    arcp = np.stack([hoop + 6.75*np.cos(a), 6.75*np.sin(a)], 1)
    lines.append(np.vstack([[bx, -6.6], arcp, [bx, 6.6]]) if s < 0 else np.vstack([[bx, 6.6], arcp, [bx, -6.6]]))
    # restricted area
    if s < 0: a = np.linspace(-np.pi/2, np.pi/2, 30)
    else:     a = np.linspace(np.pi/2, 3*np.pi/2, 30)
    lines.append(np.stack([hoop + 1.25*np.cos(a), 1.25*np.sin(a)], 1))
    return lines
def court_lines():
    ls = half_lines(-1) + half_lines(1)
    ls.append(np.array([[-14, -7.5], [14, -7.5]])); ls.append(np.array([[-14, 7.5], [14, 7.5]]))
    ls.append(np.array([[0, -7.5], [0, 7.5]]))
    ls.append(arc(0, 0, 1.8, 0, 2*np.pi, 80))
    return ls
def densify(poly, step=0.1):
    out = []
    for a, b in zip(poly[:-1], poly[1:]):
        n = max(2, int(np.linalg.norm(b-a)/step)); out.append(np.linspace(a, b, n, endpoint=False))
    out.append(poly[-1:]); return np.vstack(out)
def project(H, pts):
    p = np.hstack([pts, np.ones((len(pts),1))]) @ H.T
    return p[:, :2] / p[:, 2:3]
def draw_court(img, H_court2img, color=(0,255,255), th=1):
    for ln in court_lines():
        p = project(H_court2img, densify(ln, 0.2))
        ok = np.isfinite(p).all(1) & (np.abs(p) < 5000).all(1)
        p = p[ok].astype(np.int32)
        if len(p) > 1: cv2.polylines(img, [p], False, color, th, cv2.LINE_AA)
    return img
