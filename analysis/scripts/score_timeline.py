import json, re, sys, numpy as np
from collections import Counter
rows = json.load(open(sys.argv[1]))
def toint(s):
    if s is None: return None
    if isinstance(s, int): return s
    s = s.replace('O','0').replace('o','0').replace('l','1').replace('I','1').replace('S','5').replace('B','8')
    m = re.fullmatch(r'\d{1,2}', s.strip())
    return int(m.group()) if m else None
def period(s):
    if not s: return None
    m = re.search(r'([1-4])', s); return int(m.group(1)) if m else None
def clock(s):
    if not s: return None
    s = s.replace(' ', '').replace('O','0')
    m = re.fullmatch(r'(\d{1,2})[:.](\d{2})', s)
    if m and ':' in s: return int(m.group(1))*60 + int(m.group(2))
    m = re.fullmatch(r'(\d{1,2})\.(\d)', s)
    if m: return int(m.group(1)) + int(m.group(2))/10
    m = re.fullmatch(r'(\d{1,2}):(\d{2})', s)
    if m: return int(m.group(1))*60 + int(m.group(2))
    return None
T = np.array([r['t'] for r in rows]); pres = np.array([r['present'] for r in rows])
A = [toint(r.get('A')) if r['present'] else None for r in rows]
B = [toint(r.get('B')) if r['present'] else None for r in rows]
P = [period(r.get('P')) if r['present'] else None for r in rows]
CL = [clock(r.get('CLK')) if r['present'] else None for r in rows]
SC = [toint(r.get('SC')) if r['present'] else None for r in rows]
def stable_series(X, need=3):
    """accept value v at i only if it appears in >= need of the surrounding 5 present samples; then enforce monotone non-decreasing"""
    n = len(X); out = [None]*n
    idx = [i for i in range(n) if X[i] is not None]
    for k, i in enumerate(idx):
        win = [X[j] for j in idx[max(0,k-2):k+3]]
        v, c = Counter(win).most_common(1)[0]
        if X[i] == v and c >= need: out[i] = v
    # monotone: forward fill and running max with rejection of big jumps
    cur = 0; res = [None]*n; pend = None; pc = 0
    for i in range(n):
        v = out[i]
        if v is not None:
            if cur <= v <= cur + 4: cur = v; pend = None; pc = 0
            elif v > cur + 4:
                if pend == v: pc += 1
                else: pend, pc = v, 1
                if pc >= 8: cur = v; pend = None; pc = 0
        res[i] = cur if pres[i] else None
    return res
As = stable_series(A); Bs = stable_series(B)
Ps = stable_series(P, need=3)
# events
ev = []; pa, pb = 0, 0
for i in range(len(rows)):
    if As[i] is None: continue
    for team, cur, prev in (('AB', As[i], pa), ('BIL', Bs[i], pb)):
        if cur > prev:
            ev.append({'t': float(T[i]), 'team': team, 'pts': cur - prev, 'score': [As[i], Bs[i]], 'period': Ps[i], 'clock': CL[i]})
    pa, pb = As[i], Bs[i]
json.dump({'events': ev, 'series': [{'t': float(T[i]), 'A': As[i], 'B': Bs[i], 'P': Ps[i], 'clk': CL[i], 'sc': SC[i], 'present': bool(pres[i])} for i in range(len(rows))]},
          open(sys.argv[2], 'w'))
# quarter totals
q = {1:[0,0],2:[0,0],3:[0,0],4:[0,0]}
for e in ev:
    p = e['period'] or 0
    if p in q: q[p][0 if e['team']=='AB' else 1] += e['pts']
print('final', As[[i for i in range(len(As)) if As[i] is not None][-1]], Bs[[i for i in range(len(Bs)) if Bs[i] is not None][-1]])
print('quarters (AB,BIL):', q)
c = Counter((e['team'], e['pts']) for e in ev); print('deltas', sorted(c.items()))
print('events', len(ev))
