"""Olay kaydındaki hücumları yayın videosuna eşler ve inceleme için kare panoları üretir.
Kullanım: python3 -I video_sample.py <video.mp4> <clock.json> <ing_scout.json> <outdir>
Eşleme: tabeladan okunan (çeyrek, oyun saati) -> video saniyesi; saat durduğunda ilk an alınır.
Panolar:
  set_*.jpg  : ING yerleşik savunması — Baro'nun ING sayısından sonra başlayan hücumları, başlangıçtan 9 ve 14 sn sonra
  ingo_*.jpg : ING yerleşik hücumu — ING'nin Baro sayısından sonra başlayan hücumları, başlangıçtan 10 sn sonra
"""
import sys, json, re, os
import cv2, numpy as np
V, CJ, SJ, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
rows = json.load(open(CJ)); poss = json.load(open(SJ))['poss_list']
def clk(s):
    m = re.fullmatch(r'(\d{1,2})[:.](\d{2})', (s or '').strip())
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None
def per(s):
    m = re.search(r'([1-4])', s or ''); return int(m.group(1)) if m else None
# oyun saniyesi -> ilk video saniyesi
g2v = {}
for r in rows:
    if not r.get('present'): continue
    q, c = per(r.get('P')), clk(r.get('CLK'))
    if q is None or c is None or c > 600: continue
    g = (q - 1) * 600 + 600 - c
    g2v.setdefault(g, r['t'])
keys = sorted(g2v)
print('eşlenen oyun saniyesi:', len(keys), 'çeyrek başına:', {q: sum(1 for g in keys if (q - 1) * 600 <= g < q * 600) for q in (1, 2, 3, 4)})
def vt(g):
    if g in g2v: return g2v[g]
    lo = max((k for k in keys if k <= g), default=None); hi = min((k for k in keys if k >= g), default=None)
    if lo is None or hi is None or hi - lo > 20 or (lo - 1) // 600 != (hi - 1) // 600: return None
    return g2v[lo] + (g - lo)
cap = cv2.VideoCapture(V)
def frame(t):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read(); return fr if ok else None
def sheet(items, name, cols=4):
    tiles = []
    for lab, t in items:
        fr = frame(t)
        if fr is None: continue
        im = cv2.resize(fr, (320, 180)); cv2.rectangle(im, (0, 0), (320, 18), (0, 0, 0), -1)
        cv2.putText(im, lab, (4, 13), cv2.FONT_HERSHEY_SIMPLEX, .42, (255, 255, 255), 1, cv2.LINE_AA); tiles.append(im)
    while len(tiles) % cols: tiles.append(np.zeros((180, 320, 3), np.uint8))
    grid = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
    cv2.imwrite(os.path.join(OUT, name), grid, [cv2.IMWRITE_JPEG_QUALITY, 82])
def q_clock(g):
    q = g // 600 + 1; c = 600 - (g - (q - 1) * 600); return f'{q}C {c // 60:02d}:{c % 60:02d}'
log = {}
for kind, team, offs, tag in (('set', 'BAR', (9, 14), 'set'), ('ingo', 'ING', (10,), 'ingo')):
    L = [p for p in poss if p['team'] == team and p['start'] == 'make' and p['te'] - p['ts'] >= max(offs) - 2]
    items = []
    for k, p in enumerate(L):
        for o in offs:
            g = p['ts'] + o; t = vt(g)
            if t is not None: items.append((f"#{k} {q_clock(g)} +{o}s {p['pts']}p", t))
    log[kind] = [{'k': k, 'q': p['q'], 'ts': p['ts'], 'pts': p['pts'], 'vt': vt(p['ts'])} for k, p in enumerate(L)]
    for s in range(0, len(items), 12): sheet(items[s:s + 12], f'{tag}_{s // 12}.jpg')
    print(kind, len(L), 'hücum,', len(items), 'kare')
json.dump(log, open(os.path.join(OUT, 'map.json'), 'w'), indent=1)
