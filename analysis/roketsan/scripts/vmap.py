"""Map PBP events -> video time. Anchors: (1) exact score pairs seen on scoreboard, (2) period+clock readings."""
import json, numpy as np, collections
SB = json.load(open('work/sb.json')); P = json.load(open('data_pbp.json')); E = P['events']
def secs(c): m, s = c.split(':'); return int(m) * 60 + int(s)
for e in E: e['g'] = (e['q'] - 1) * 600 + 600 - secs(e['clock'])
# ---- (1) score-pair anchors ----
seq = [(0, 0, 0)]; sc = [0, 0]
for e in E:
    if e['type'] in ('shot', 'ft') and e['made']:
        sc[0 if e['team'] == 'BCP' else 1] += e['pts']; seq.append((sc[0], sc[1], e['g']))
pair_g = {}
for a, b, gg in seq: pair_g.setdefault((a, b), gg)
obs = [(r['t'], (r['A'], r['B'])) for r in SB if r.get('present') and 'A' in r and 'B' in r]
anch = []; seen = {}; lastg = -1
for i in range(1, len(obs)):
    t, pr = obs[i]
    if pr in pair_g and obs[i - 1][1] == pr and pr not in seen:
        gg = pair_g[pr]
        if gg >= lastg: seen[pr] = obs[i - 1][0]; anch.append((obs[i - 1][0], gg, 'score')); lastg = gg
print('score anchors', len(anch), 'of', len(pair_g), 'distinct scores')
# ---- (2) clock anchors (drop warm-up: before first P1 10:00) ----
t0 = min(r['t'] for r in SB if r.get('present') and r.get('P') == 1 and r.get('clk', 0) >= 599 and r['t'] > 700)
ck = sorted((r['t'], (r['P'] - 1) * 600 + 600 - r['clk']) for r in SB if r.get('present') and 'clk' in r and 'P' in r and r['t'] >= t0 and r['clk'] <= 600)
# keep clock anchors consistent with score anchors (interpolated) within 40 s game time
sa_t = np.array([a[0] for a in anch]); sa_g = np.array([a[1] for a in anch])
good = [(t, gg) for t, gg in ck if abs(np.interp(t, sa_t, sa_g) - gg) <= 40]
print('tip-off video t', t0, '| clock anchors kept', len(good), 'of', len(ck))
qof = lambda gg: min(4, int(gg // 600) + 1)
ckq = [(r['t'], (r['P'] - 1) * 600 + 600 - r['clk'], r['P']) for r in SB if r.get('present') and 'clk' in r and 'P' in r and r['t'] >= t0 and 0.5 < r['clk'] < 599.5]
goodq = [(t, gg, q) for t, gg, q in ckq if abs(np.interp(t, sa_t, sa_g) - gg) <= 40 or True]
PER = {}
for q in (1, 2, 3, 4):
    pts = [(t, gg) for t, gg, qq in goodq if qq == q]
    pts += [(t, gg) for t, gg, _ in anch if qof(gg - 0.01) == q and gg > (q - 1) * 600]
    pts.sort()
    # drop outliers vs running median
    Tq = np.array([p[0] for p in pts]); Gq = np.array([p[1] for p in pts], float)
    ok = np.ones(len(Gq), bool)
    for i in range(len(Gq)):
        lo, hi = max(0, i - 5), min(len(Gq), i + 6)
        if abs(np.median(Gq[lo:hi]) - Gq[i]) > 20: ok[i] = False
    PER[q] = (Tq[ok], np.maximum.accumulate(Gq[ok]))
def vt_of(gq, q=None):
    q = q or qof(gq); T, G = PER[q]
    idx = int(np.searchsorted(G, gq - 0.5))
    if idx <= 0: return float(T[0])
    if idx >= len(G): return float(T[-1])
    if G[idx] > G[idx - 1] and T[idx] - T[idx - 1] < 6:
        return float(T[idx - 1] + (gq - G[idx - 1]) / (G[idx] - G[idx - 1]) * (T[idx] - T[idx - 1]))
    return float(T[idx])
for e in E: e['vt'] = round(vt_of(e['g'], e['q']), 1)
# validation: score anchors vs clock-only mapping
Tc = np.array([p[0] for p in good]); Gc = np.maximum.accumulate(np.array([p[1] for p in good], float))
dif = [t - Tc[min(int(np.searchsorted(Gc, gg - 0.5)), len(Tc) - 1)] for t, gg, _ in anch]
print('scoreboard-change time minus clock-mapped time (s): median', np.median(dif).round(1), 'p10/p90', np.percentile(dif, [10, 90]).round(1))
qs = {}
for e in E: qs.setdefault(e['q'], [e['vt'], e['vt']]); qs[e['q']][1] = e['vt']
print('quarter video ranges', {q: (round(a), round(b)) for q, (a, b) in qs.items()})
json.dump(P, open('data_pbp_v.json', 'w'), ensure_ascii=False)
