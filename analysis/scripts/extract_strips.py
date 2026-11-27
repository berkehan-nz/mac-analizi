import cv2, numpy as np, sys
src, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS)
step = int(round(fps/2))  # 2 samples per second
strips, times = [], []
i = 0
while True:
    ok = cap.grab()
    if not ok: break
    if i % step == 0:
        ok, fr = cap.retrieve()
        if ok:
            strips.append(fr[316:356, 0:640].copy())
            times.append(i/fps)
    i += 1
np.savez_compressed(out, strips=np.array(strips), times=np.array(times))
print(len(strips), 'strips', times[-1])
