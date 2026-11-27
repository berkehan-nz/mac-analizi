import cv2, numpy as np
_sift = cv2.SIFT_create(nfeatures=1500)
_bf = cv2.BFMatcher(cv2.NORM_L2)
def fmask(h=360, w=640):
    m = np.full((h, w), 255, np.uint8)
    m[310:, 95:540] = 0      # score overlay
    m[0:45, 0:60] = 0        # channel logo
    return m
_MASK = fmask()
def feats(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return _sift.detectAndCompute(g, _MASK)
def match_H(fa, fb, ratio=0.75, min_inl=25):
    """returns H mapping image A -> image B, inliers"""
    ka, da = fa; kb, db = fb
    if da is None or db is None or len(ka) < 10 or len(kb) < 10: return None, 0
    m = _bf.knnMatch(da, db, k=2)
    good = [x[0] for x in m if len(x) == 2 and x[0].distance < ratio * x[1].distance]
    if len(good) < min_inl: return None, len(good)
    pa = np.float32([ka[g.queryIdx].pt for g in good]); pb = np.float32([kb[g.trainIdx].pt for g in good])
    H, inl = cv2.findHomography(pa, pb, cv2.RANSAC, 3.0)
    if H is None: return None, 0
    n = int(inl.sum())
    return (H if n >= min_inl else None), n
