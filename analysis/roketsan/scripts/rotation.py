"""Match 2 rotation / lineup-structure analysis from PBP substitutions (this match only).
Outputs data/rotation.json: per-player stints, minutes by quarter, lineup structures, lineups with possessions."""
import json, os, collections as C, itertools as I
B = os.path.join(os.path.dirname(__file__), '..'); DD = os.path.join(B, 'data')
L = lambda f: json.load(open(os.path.join(DD, f), encoding='utf-8'))
D = json.load(open(os.path.join(B, 'data_pbp_v.json'))); E, ST = D['events'], D['starters']
P = L('pbp_analysis.json')['possessions']; PF = L('oncourt.json')['poss_five']
RO = {p['no']: p for p in L('roster.json')['players']}
off = L('official_stats.json'); BOX = {r[0]: dict(zip(off['cols'], r)) for r in off['Bilkent Cyberpark']}
US = 'BCP'
# ---- stints (game seconds 0..2400) ----
on, open_at, stints = set(), {}, C.defaultdict(list); cur_q = 0
def close(n, g):
    if n in open_at: stints[n].append([open_at.pop(n), g])
for e in E:
    if e['q'] != cur_q:
        for n in list(on): close(n, (cur_q) * 600)
        cur_q = e['q']; on = {int(n) for n, _ in ST[str(cur_q)][US]}
        for n in on: open_at[n] = (cur_q - 1) * 600
    if e['team'] != US: continue
    if e['type'] == 'sub_out': on.discard(e['no']); close(e['no'], e['g'])
    elif e['type'] == 'sub_in': on.add(e['no']); open_at[e['no']] = e['g']
for n in list(on): close(n, cur_q * 600)
mins = {n: sum(b - a for a, b in s) / 60 for n, s in stints.items()}
for n, m in mins.items():  # check against box minutes
    bm = BOX[n]['min']; bm = int(bm.split(':')[0]) + int(bm.split(':')[1]) / 60
    assert abs(m - bm) < 0.6, (n, m, bm)
qmin = {n: [round(sum(max(0, min(b, q * 600) - max(a, (q - 1) * 600)) for a, b in s) / 60, 1) for q in (1, 2, 3, 4)] for n, s in stints.items()}
# ---- structure of a five ----
BIG = lambda n: RO[n]['pos'] == 'C' or RO[n]['h'] >= 193
GRD = lambda n: RO[n]['pos'] == 'G'
def struct(five):
    return {'bigs': sum(BIG(n) for n in five), 'guards': sum(GRD(n) for n in five), 'h': sum(RO[n]['h'] for n in five) / 5}
# ---- per-possession aggregation ----
five_of = [sorted(int(x.split()[0]) for x in pf['five']) for pf in PF]
def agg(sel):
    s = C.Counter()
    for i, p in enumerate(P):
        if not sel(five_of[i]): continue
        ch = p['oreb'] + (1 if p['end'] == 'miss' else 0)
        if p['team'] == US: s['op'] += 1; s['pf'] += p['pts']; s['to'] += p['to']; s['orb'] += p['oreb']; s['orb_ch'] += ch
        else: s['dp'] += 1; s['pa'] += p['pts']; s['opp_orb'] += p['oreb']; s['opp_orb_ch'] += ch; s['opp_to'] += p['to']
    return dict(s)
# seconds on court per structure (from stints timeline)
def sec_by(keyf):
    cnt = C.Counter()
    for t in range(0, 2400):
        five = tuple(sorted(n for n, s in stints.items() if any(a <= t < b for a, b in s)))
        if len(five) == 5: cnt[keyf(five)] += 1
    return cnt
out = {'stints': {str(n): s for n, s in stints.items()}, 'qmin': {str(n): q for n, q in qmin.items()}, 'min': {str(n): round(m, 1) for n, m in mins.items()}}
sb = sec_by(lambda f: struct(f)['bigs']); sg = sec_by(lambda f: struct(f)['guards'])
out['by_bigs'] = {str(k): dict(agg(lambda f, k=k: struct(f)['bigs'] == k), min=round(sb[k] / 60, 1)) for k in sorted(sb)}
out['by_guards'] = {str(k): dict(agg(lambda f, k=k: struct(f)['guards'] == k), min=round(sg[k] / 60, 1)) for k in sorted(sg)}
# İPEK on/off ball-handling: who handled when he sat
out['ipek_on'] = agg(lambda f: 7 in f); out['ipek_off'] = agg(lambda f: 7 not in f)
out['bost_ipek'] = agg(lambda f: 7 in f and 1 in f); out['ipek_no_bost'] = agg(lambda f: 7 in f and 1 not in f)
# lineups with possessions
lc = sec_by(lambda f: f)
lins = []
for f, sec in lc.most_common():
    a = agg(lambda ff, f=f: tuple(ff) == f)
    lins.append(dict(five=list(f), min=round(sec / 60, 1), **struct(f), **a))
out['lineups'] = lins
# pairs (min 8 minutes together)
pairs = []
for a_, b_ in I.combinations(sorted(stints), 2):
    sec = sum(v for f, v in lc.items() if a_ in f and b_ in f)
    if sec >= 480: pairs.append(dict(pair=[a_, b_], min=round(sec / 60, 1), **agg(lambda f: a_ in f and b_ in f)))
out['pairs'] = pairs
# on-court score per player, event order (matches official +/- exactly)
on, cq, opf, opa = set(), 0, C.Counter(), C.Counter()
for e in E:
    if e['q'] != cq: cq = e['q']; on = {int(n) for n, _ in ST[str(cq)][US]}
    if e['team'] == US and e['type'] == 'sub_out': on.discard(e['no']); continue
    if e['team'] == US and e['type'] == 'sub_in': on.add(e['no']); continue
    if e['type'] in ('shot', 'ft') and e.get('made'):
        for n in on: (opf if e['team'] == US else opa)[n] += e['pts']
for n in stints: assert opf[n] - opa[n] == BOX[n]['PM'], n
out['oncourt_pts'] = {str(n): [opf[n], opa[n]] for n in stints}
# substitution counts / stint lengths
out['n_subs'] = sum(1 for e in E if e['team'] == US and e['type'] == 'sub_in')
out['stint_len'] = {str(n): round(sum(b - a for a, b in s) / len(s) / 60, 1) for n, s in stints.items()}
json.dump(out, open(os.path.join(DD, 'rotation.json'), 'w'), ensure_ascii=False)
print('subs', out['n_subs'], 'lineups', len(lins))
for k in ('by_bigs', 'by_guards'): print(k, json.dumps(out[k]))
for x in lins[:10]: print(x)
for k in ('ipek_on', 'ipek_off', 'bost_ipek', 'ipek_no_bost'): print(k, out[k])
for p in sorted(pairs, key=lambda p: -(p['pf'] - p['pa'])): print(p['pair'], p['min'], p['pf'], p['pa'], p.get('op'), p.get('dp'))
print(out['stint_len']); print(out['qmin'])
