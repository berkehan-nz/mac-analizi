"""Build smooth replay tracks from dense detections for selected time windows.
usage: replays.py <pos_dense.json> <windows.json> <out.json>
windows: [{id,title,sub,result,team,t0,t1,q,desc,notes:[[t,text],...]}]"""
import sys, json, numpy as np
from scipy.optimize import linear_sum_assignment
pos = json.load(open(sys.argv[1])); wins = json.load(open(sys.argv[2]))
pt = np.array([f['t'] for f in pos])
def track(frames, team, max_jump=2.2, hold=3):
    tracks = []  # each: {'id','pts':{t:(x,y)}, 'last':(t,x,y), 'miss'}
    nid = 0
    for f in frames:
        P = [(x, y) for tm, x, y, c in f['p'] if tm == team]
        live = [tr for tr in tracks if tr['miss'] <= hold]
        if live and P:
            C = np.array([[np.hypot(tr['last'][1] - x, tr['last'][2] - y) for (x, y) in P] for tr in live])
            r, c = linear_sum_assignment(C)
            used = set()
            for i, j in zip(r, c):
                if C[i, j] <= max_jump * (1 + live[i]['miss']):
                    tr = live[i]; tr['pts'][f['t']] = P[j]; tr['last'] = (f['t'], *P[j]); tr['miss'] = 0; used.add(j)
            for k, tr in enumerate(live):
                if k not in set(r[[i for i in range(len(r)) if C[r[i], c[i]] <= max_jump * (1 + live[r[i]]['miss'])]]): tr['miss'] += 1
            new = [P[j] for j in range(len(P)) if j not in used]
        else:
            for tr in live: tr['miss'] += 1
            new = P
        for (x, y) in new:
            if len([tr for tr in tracks if tr['miss'] <= hold]) >= 5: break
            tracks.append({'id': nid, 'pts': {f['t']: (x, y)}, 'last': (f['t'], x, y), 'miss': 0}); nid += 1
    return [tr for tr in tracks if len(tr['pts']) >= 3]
def interp(tr, times):
    ks = sorted(tr['pts']); out = {}
    for t in times:
        if t < ks[0] - 0.6 or t > ks[-1] + 0.6: continue
        i = np.searchsorted(ks, t)
        if i == 0: out[t] = tr['pts'][ks[0]]
        elif i >= len(ks): out[t] = tr['pts'][ks[-1]]
        else:
            a, b = ks[i - 1], ks[i]
            if b - a > 2.0 and min(t - a, b - t) > 0.6: continue
            u = (t - a) / (b - a); pa, pb = tr['pts'][a], tr['pts'][b]
            out[t] = (pa[0] + (pb[0] - pa[0]) * u, pa[1] + (pb[1] - pa[1]) * u)
    return out
res = []
for w in wins:
    i0, i1 = np.searchsorted(pt, w['t0']), np.searchsorted(pt, w['t1'], side='right')
    fr = pos[i0:i1]
    if not fr: continue
    times = [round(t, 2) for t in np.arange(w['t0'], w['t1'] + 1e-6, 0.5)]
    frames = [{'t': t, 'p': [], 'clk': None} for t in times]
    for team in ('BIL', 'AB'):
        for tr in track(fr, team):
            # smooth: moving average over 3 samples
            ip = interp(tr, times)
            ks = sorted(ip)
            for t in ks:
                nb = [ip[s] for s in ks if abs(s - t) <= 0.51]
                x = float(np.mean([p[0] for p in nb])); y = float(np.mean([p[1] for p in nb]))
                frames[times.index(t)]['p'].append([team, round(x, 2), round(y, 2), tr['id']])
    notes = {round(t, 2): txt for t, txt in w.get('notes', [])}
    for f in frames:
        f['clk'] = w.get('clk0', 0) - (f['t'] - w['t0']) if w.get('clk0') is not None else None
        if f['t'] in notes: f['note'] = notes[f['t']]
    out = {k: w[k] for k in ('id', 'title', 'sub', 'result', 'team', 'q', 'desc') if k in w}
    out['frames'] = [{k: v for k, v in f.items() if k != 't'} | {'t': f['t']} for f in frames]
    res.append(out)
json.dump(res, open(sys.argv[3], 'w'))
print('replays', len(res), [len(r['frames']) for r in res])
