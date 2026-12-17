"""Per-player on-court ratings from PBP: ORtg/DRtg per 100 poss, TOV%, opp OREB%."""
import json, os, collections as C
B = os.path.join(os.path.dirname(__file__), '..')
D = json.load(open(os.path.join(B, 'data_pbp_v.json'))); E = D['events']; ST = D['starters']
P = json.load(open(os.path.join(B, 'data', 'pbp_analysis.json')))['possessions']
US, OPP = 'BCP', 'ROK'
key = lambda n, nm: f'{n} {nm}'
on = {US: set(), OPP: set()}; cur_q = 0; snap = []  # (g, frozenset BCP five) at each event
st = C.defaultdict(lambda: C.Counter())
for e in E:
    if e['q'] != cur_q:
        cur_q = e['q']
        for tm in (US, OPP):
            on[tm] = {key(int(n), nm.strip().split()[0] + ' ' + nm.strip().split()[1][0]) for n, nm in ST[str(cur_q)][tm]}
    if e['type'] == 'sub_out': on[e['team']].discard(key(e['no'], e['name'])); continue
    if e['type'] == 'sub_in': on[e['team']].add(key(e['no'], e['name'])); continue
    five = frozenset(on[US]); e['_five'] = five
    for p in five:
        s = st[p]
        if e['type'] == 'to' and e['team'] == US: s['to'] += 1
        if e['type'] == 'oreb' and e['team'] == OPP: s['opp_oreb'] += 1
        if e['type'] == 'dreb' and e['team'] == US: s['dreb'] += 1
        if e['type'] == 'oreb' and e['team'] == US: s['oreb'] += 1
        if e['type'] == 'dreb' and e['team'] == OPP: s['opp_dreb'] += 1
        if e['type'] == 'stl' and e['team'] == OPP: s['opp_stl'] += 1
# possessions -> five at possession start (nearest event at/after g0 in same quarter)
evs = [e for e in E if '_five' in e]
def five_at(q, g):
    c = [e for e in evs if e['q'] == q and e['g'] >= g]
    return c[0]['_five'] if c else evs[-1]['_five']
for p in P:
    f = five_at(p['q'], p['g0']); p['five'] = sorted(f)
    for pl in f:
        s = st[pl]
        if p['team'] == US: s['poss'] += 1; s['pf'] += p['pts']
        else: s['dposs'] += 1; s['pa'] += p['pts']
out = {}
for pl, s in st.items():
    if not s['poss']: continue
    out[pl] = {'poss': s['poss'], 'dposs': s['dposs'], 'ortg': round(100 * s['pf'] / s['poss'], 1), 'drtg': round(100 * s['pa'] / max(1, s['dposs']), 1),
               'tov': round(s['to'] / s['poss'], 3), 'opp_orb': round(s['opp_oreb'] / max(1, s['opp_oreb'] + s['dreb']), 3), 'orb': round(s['oreb'] / max(1, s['oreb'] + s['opp_dreb']), 3), 'opp_stl': s['opp_stl']}
json.dump({'players': out, 'poss_five': [{'i': i, 'five': p['five']} for i, p in enumerate(P)]}, open(os.path.join(B, 'data', 'oncourt.json'), 'w'), ensure_ascii=False)
for pl, v in sorted(out.items(), key=lambda x: -x[1]['poss']):
    if pl.split()[1] and any(pl.startswith(str(n) + ' ') for n in range(100)): print(pl, v)
