import json, collections
D = json.load(open('data_pbp_v.json')); E = D['events']; A = json.load(open('data/pbp_analysis.json'))
US, OP = 'BCP', 'ROK'
def ff(tm, q=None):
    L = [e for e in E if (q is None or e['q'] == q)]
    f = lambda ty, t: [e for e in L if e['type'] == ty and e['team'] == t]
    sh = f('shot', tm); fga = len(sh); fgm = sum(e['made'] for e in sh); m3 = sum(e['made'] for e in sh if e['pts'] == 3)
    fta = len(f('ft', tm)); to = len(f('to', tm)); orb = len(f('oreb', tm)); odr = len(f('dreb', OP if tm == US else US))
    poss = fga - orb + to + 0.44 * fta
    pts = sum(e['pts'] * e['made'] for e in sh) + sum(e['made'] for e in f('ft', tm))
    return dict(pts=pts, poss=round(poss, 1), ppp=round(pts / poss, 2) if poss else 0, efg=round((fgm + 0.5 * m3) / fga, 3) if fga else 0,
                tov=round(to / poss, 3) if poss else 0, orb=round(orb / (orb + odr), 3) if orb + odr else 0, ftr=round(fta / fga, 2) if fga else 0)
out = {'ff_q': {tm: [ff(tm, q) for q in (1, 2, 3, 4)] for tm in (US, OP)}, 'ff': {tm: ff(tm) for tm in (US, OP)}}
for tm in (US, OP): print(tm, 'game', out['ff'][tm]); [print('   Q', i + 1, x) for i, x in enumerate(out['ff_q'][tm])]
# timeouts: points 3 min before / after (game time)
sc = A['scoring']
def pts_window(g0, g1):
    return [sum(s['pts'] for s in sc if s['team'] == t and g0 <= s['g'] < g1) for t in (US, OP)]
tos = [e for e in E if e['type'] == 'timeout']
out['timeouts'] = []
for e in tos:
    b, a = pts_window(e['g'] - 180, e['g']), pts_window(e['g'], e['g'] + 180)
    out['timeouts'].append({'team': e['team'], 'q': e['q'], 'clock': e['clock'], 'g': e['g'], 'vt': e['vt'], 'before': b, 'after': a, 'score': next((s['score'] for s in reversed(sc) if s['g'] <= e['g']), [0, 0])})
    print('TIMEOUT', e['team'], 'Q', e['q'], e['clock'], 'score', out['timeouts'][-1]['score'], 'last3min (BCP-ROK)', b, 'next3min', a)
# steals by opponent player + TO -> fast break pts
stl = collections.Counter(f"{e['no']} {e['name']}" for e in E if e['type'] == 'stl' and e['team'] == OP); print('ROK steals by', dict(stl.most_common(5)))
# key run sequences (events between run start/end) compact
for r in A['runs']:
    if r['team'] != OP or r['pts'] < 8: continue
    seq = [e for e in E if r['g0'] <= e['g'] <= r['g1'] and e['type'] in ('shot', 'ft', 'to', 'oreb', 'stl', 'timeout')]
    print(f"RUN ROK {r['pts']}-0 Q{r['q']} {r['from']}->{r['to']}:", ' | '.join(f"{e['clock']} {e['team']} {e['no']} {e['name']} {e['type']}{'+' if e.get('made') else ''}{e.get('pts','') if e['type']=='shot' else ''}{'/'+e.get('sub','') if e['type']=='to' else ''}" for e in seq))
# player efficiency (official) BCP
json.dump(out, open('data/deep.json', 'w'), ensure_ascii=False)
