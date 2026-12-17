"""Scheme stats from visual labels. usage: scheme.py work/cls.json -> data/scheme.json"""
import sys, os, json, collections, numpy as np
M = os.path.join(os.path.dirname(__file__), '..')
A = json.load(open(os.path.join(M, 'data', 'pbp_analysis.json'))); P = A['possessions']
E = json.load(open(os.path.join(M, 'data_pbp_v.json')))['events']
R = {r['k']: r for r in json.load(open(os.path.join(M, 'work', 'def_feats2.json')))}
L = {int(x['k']): x for x in json.load(open(sys.argv[1]))}
def evs(p): return [e for e in E if e['q'] == p['q'] and e.get('team') == p['team'] and p['g0'] <= e['g'] <= p['g1']]
def stats(ks):
    s = collections.Counter()
    for k in ks:
        p = P[k]; s['n'] += 1; s['pts'] += p['pts']; s['to'] += p['to']; s['oreb'] += p['oreb']; s['fta'] += p['fta']
        for e in evs(p):
            if e['type'] == 'shot':
                t3 = '3pt' in e['act']; s['fga'] += 1; s['fgm'] += e['made']; s['3pa'] += t3; s['3pm'] += e['made'] and t3
        if p['oreb']: s['poss_oreb'] += 1
        s['miss_poss'] += 1 if (p['fga'] > 0) else 0
        s['score'] += p['pts'] > 0
    s = dict(s); n = max(s.get('n', 0), 1)
    s['ppp'] = round(s.get('pts', 0) / n, 3); s['score_pct'] = round(s.get('score', 0) / n, 3)
    return s
out = {}
for team, lab in (('ROK', 'BIL'), ('BCP', 'AB')):
    by = collections.defaultdict(list)
    for k, x in L.items():
        if P[k]['team'] != team: continue
        by[x['label']].append(k)
    # all possessions of this offence not labelled (short / transition / no camera)
    rest = [k for k, p in enumerate(P) if p['team'] == team and k not in L]
    by['_not_in_tiles'] = rest
    out[lab] = {l: {'k': sorted(v), 'q': dict(collections.Counter(P[k]['q'] for k in v)), **stats(v)} for l, v in by.items()}
    # timeline
    out[lab + '_timeline'] = [[k, P[k]['q'], L[k]['label'] if k in L else ('trans' if R[k]['dur'] < 9 else 'na'), P[k]['pts']] for k, p in enumerate(P) if p['team'] == team]
json.dump(out, open(os.path.join(M, 'data', 'scheme.json'), 'w'), ensure_ascii=False)
for lab in ('BIL', 'AB'):
    print(lab, 'defending')
    for l, v in out[lab].items(): print(f"  {l:14s} n={v['n']:2d} pts={v.get('pts',0):3d} ppp={v['ppp']:.2f} fg={v.get('fgm',0)}/{v.get('fga',0)} 3p={v.get('3pm',0)}/{v.get('3pa',0)} oreb={v.get('oreb',0)} to={v.get('to',0)} fta={v.get('fta',0)} q={v['q']}")
