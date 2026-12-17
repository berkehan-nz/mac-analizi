import sys, numpy as np, cv2
sys.path.insert(0,'scripts'); sys.path.insert(0,'work')
from reg import feats, match_H
cap=cv2.VideoCapture('video/match_raw.mp4')
def grab(t): cap.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,fr=cap.read(); return fr
def chain(H0, t0, t1, step=0.5):
    """propagate court->image H from t0 to t1 via consecutive frames; on failure match to last good frame"""
    goodF, goodH = feats(grab(t0)), H0; fails = 0
    for t in np.arange(t0 + np.sign(t1 - t0) * step, t1 + np.sign(t1 - t0) * 1e-6, np.sign(t1 - t0) * step):
        F = feats(grab(t)); Hr, n = match_H(goodF, F, min_inl=30)
        if Hr is None: fails += 1; continue
        goodF, goodH = F, Hr @ goodH
    return goodH, fails
