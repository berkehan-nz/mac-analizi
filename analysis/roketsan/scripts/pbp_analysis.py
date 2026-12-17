"""Deep analysis from validated play-by-play + shot chart vectors. Writes data/pbp_analysis.json"""
import json, os, collections, math
B = os.path.join(os.path.dirname(__file__), '..')
D = json.load(open(os.path.join(B, 'data_pbp.json'))); E = D['events']; ST = D['starters']
US, OPP = 'BCP', 'ROK'
def secs(c): m, s = c.split(':'); return int(m) * 60 + int(s)
for i, e in enumerate(E): e['i'] = i; e['g'] = (e['q'] - 1) * 600 + (600 - secs(e['clock']))
# ---------- score series, runs, droughts ----------
score = [0, 0]; worm = [{'g': 0, 'a': 0, 'b': 0}]; scoring = []
for e in E:
    p = e.get('pts', 0) if (e['type'] in ('shot', 'ft') and e['made']) else 0
    if p:
        score[0 if e['team'] == US else 1] += p
        scoring.append({'g': e['g'], 'team': e['team'], 'pts': p, 'score': score[:], 'q': e['q'], 'clock': e['clock'], 'who': e['name'], 'no': e['no'], 'type': e['type'], 'ctx': e.get('ctx', []), 'shot': e.get('shot')})
        worm.append({'g': e['g'], 'a': score[0], 'b': score[1]})
assert score == [64, 96], score
worm.append({'g': 2400, 'a': 64, 'b': 96})
runs = []; i = 0
while i < len(scoring):
    tm = scoring[i]['team']; j = i; p = 0
    while j < len(scoring) and scoring[j]['team'] == tm: p += scoring[j]['pts']; j += 1
    if p >= 7:
        runs.append({'team': tm, 'pts': p, 'g0': scoring[i - 1]['g'] if i else 0, 'g1': scoring[j - 1]['g'],
                     'from': scoring[i - 1]['score'] if i else [0, 0], 'to': scoring[j - 1]['score'], 'q': scoring[i]['q']})
    i = j
dro = {}
for tm in (US, OPP):
    gs = [0] + [s['g'] for s in scoring if s['team'] == tm] + [2400]
    dro[tm] = sorted([(gs[k + 1] - gs[k], gs[k], gs[k + 1]) for k in range(len(gs) - 1)], reverse=True)[:4]
# ---------- lineups & on/off ----------
def key(no, name): return f'{no} {name}'
on = {US: set(), OPP: set()}; stints = []; cur_q = 0; last_g = 0
lin_stats = collections.defaultdict(lambda: {'sec': 0, 'pf': 0, 'pa': 0, 'poss_note': 0})
player_on = {US: collections.defaultdict(lambda: {'sec': 0, 'pf': 0, 'pa': 0}), OPP: collections.defaultdict(lambda: {'sec': 0, 'pf': 0, 'pa': 0})}
def advance(g):
    global last_g
    dt = g - last_g
    if dt > 0:
        lk = tuple(sorted(on[US])); lin_stats[lk]['sec'] += dt
        for tm in (US, OPP):
            for p in on[tm]: player_on[tm][p]['sec'] += dt
    last_g = g
def credit(team, pts):
    lk = tuple(sorted(on[US]))
    if team == US: lin_stats[lk]['pf'] += pts
    else: lin_stats[lk]['pa'] += pts
    for tm in (US, OPP):
        for p in on[tm]:
            player_on[tm][p]['pf' if tm == team else 'pa'] += pts
pending_in = {US: [], OPP: []}
for e in E:
    if e['q'] != cur_q:
        advance((e['q'] - 1) * 600)
        cur_q = e['q']
        for tm in (US, OPP):
            on[tm] = {key(int(n), nm.strip().split()[0] + ' ' + nm.strip().split()[1][0]) for n, nm in ST[str(cur_q)][tm]}
    advance(e['g'])
    if e['type'] == 'sub_out': on[e['team']].discard(key(e['no'], e['name']))
    elif e['type'] == 'sub_in': on[e['team']].add(key(e['no'], e['name']))
    p = e.get('pts', 0) if (e['type'] in ('shot', 'ft') and e['made']) else 0
    if p: credit(e['team'], p)
advance(2400)
lineups = sorted([{'five': list(k), 'min': round(v['sec'] / 60, 1), 'pf': v['pf'], 'pa': v['pa'], 'pm': v['pf'] - v['pa']} for k, v in lin_stats.items() if len(k) == 5], key=lambda x: -x['min'])
bad5 = [l for l in lin_stats if len(l) != 5]
onoff = {}
for tm in (US, OPP):
    tot_pf = sum(s['pts'] for s in scoring if s['team'] == tm); tot_pa = sum(s['pts'] for s in scoring if s['team'] != tm)
    onoff[tm] = {p: {'min': round(v['sec'] / 60, 1), 'on_pm': v['pf'] - v['pa'], 'off_pm': (tot_pf - v['pf']) - (tot_pa - v['pa'])} for p, v in player_on[tm].items()}
# ---------- possessions ----------
poss = []; cur = None
def start(team, e):
    global cur
    if cur: poss.append(cur)
    cur = {'team': team, 'q': e['q'], 'g0': e['g'], 'g1': e['g'], 'pts': 0, 'oreb': 0, 'fga': 0, 'to': 0, 'fta': 0, 'end': None, 'ctx': set(), 'ev': []}
other = lambda t: OPP if t == US else US
for k, e in enumerate(E):
    ty = e['type']; tm = e['team']
    if ty in ('sub_in', 'sub_out', 'timeout', 'jump', 'other'): continue
    if ty in ('stl', 'blk', 'ast', 'foul') and cur: cur['ev'].append(k); continue
    off = None
    if ty in ('shot', 'ft', 'to', 'oreb'): off = tm
    elif ty == 'dreb': off = tm
    if cur is None or (cur['q'] != e['q']) or (off and off != cur['team']):
        if ty == 'dreb' and cur and cur['q'] == e['q']: cur['end'] = cur['end'] or 'miss'; cur['g1'] = e['g']
        start(off or tm, e)
        if ty == 'dreb': continue
    cur['g1'] = e['g']; cur['ev'].append(k)
    if ty == 'shot':
        cur['fga'] += 1; cur['ctx'] |= set(e.get('ctx', []))
        if e['made']: cur['pts'] += e['pts']; cur['end'] = f"made{e['pts']}"
        else: cur['end'] = 'miss'
    elif ty == 'ft':
        cur['fta'] += 1
        if e['made']: cur['pts'] += 1
        cur['end'] = 'ft'
    elif ty == 'to': cur['to'] += 1; cur['end'] = 'to'
    elif ty == 'oreb': cur['oreb'] += 1
if cur: poss.append(cur)
for p in poss: p['ctx'] = sorted(p['ctx']); p['dur'] = p['g1'] - p['g0']
pc = {tm: [p for p in poss if p['team'] == tm] for tm in (US, OPP)}
summ = {}
for tm in (US, OPP):
    L = pc[tm]
    summ[tm] = {'poss': len(L), 'pts': sum(p['pts'] for p in L), 'ppp': round(sum(p['pts'] for p in L) / len(L), 3),
                'end': dict(collections.Counter(p['end'] for p in L)),
                'by_q': [{'q': q, 'poss': len([p for p in L if p['q'] == q]), 'pts': sum(p['pts'] for p in L if p['q'] == q)} for q in (1, 2, 3, 4)]}
# ---------- turnovers detail ----------
tos = [e for e in E if e['type'] == 'to']
to_by = {tm: collections.Counter((t['sub'] or 'diğer') for t in tos if t['team'] == tm) for tm in (US, OPP)}
to_player = collections.Counter(f"{t['no']} {t['name']}" for t in tos if t['team'] == US)
to_q = {tm: collections.Counter(t['q'] for t in tos if t['team'] == tm) for tm in (US, OPP)}
# points after turnovers (opponent scores within possession following a TO)
pts_off_to = collections.Counter()
for k, p in enumerate(poss[:-1]):
    if p['end'] == 'to': pts_off_to[poss[k + 1]['team']] += poss[k + 1]['pts']
# ---------- shot context from PBP ----------
shots = [e for e in E if e['type'] == 'shot']
def ctxsum(tm, c): S = [s for s in shots if s['team'] == tm and c in s.get('ctx', [])]; return {'fga': len(S), 'fgm': sum(s['made'] for s in S), 'pts': sum(s['pts'] * s['made'] for s in S)}
ctx = {tm: {c: ctxsum(tm, c) for c in ('in the paint', 'fast break', '2nd chance', 'from turnover')} for tm in (US, OPP)}
shot_types = {tm: collections.Counter((s['shot'] or '?', s['made']) for s in shots if s['team'] == tm) for tm in (US, OPP)}
# ---------- shot chart vectors ----------
segs = json.load(open(os.path.join(B, 'pdf', 'segs.json')))
GREEN, RED = [0.08, 0.59, 0.28], [0.8, 0.16, 0.16]
court = [s for s in segs if [round(c, 2) for c in s[0]] == [0.23, 0.23, 0.23]]
def panel(xmin, xmax):
    C = [s for s in court if xmin < s[1] < xmax]
    xs = [v for s in C for v in (s[1], s[3])]; ys = [v for s in C for v in (s[2], s[4])]
    return min(xs), max(xs), min(ys), max(ys)
panels = {US: panel(0, 297), OPP: panel(297, 600)}
def markers(color):
    S = [s for s in segs if [round(c, 2) for c in s[0]] == color]
    H = [s for s in S if abs(s[2] - s[4]) < 0.5]; V = [s for s in S if abs(s[1] - s[3]) < 0.5]
    pts = []
    for h in H:
        cx, cy = (h[1] + h[3]) / 2, h[2]
        pts.append((cx, cy))
    return pts, len(V)
made, nv = markers(GREEN); miss, _ = markers(RED)
chart = {US: [], OPP: []}
for lst, mk in ((made, 1), (miss, 0)):
    for x, y in lst:
        tm = US if x < 297 else OPP; x0, x1, y0, y1 = panels[tm]
        W, H = x1 - x0, y1 - y0
        lat = -((x - (x0 + x1) / 2) / W * 15.0); d = (y - y0) / H * 14.0
        dist = math.hypot(d - 1.575, lat)
        three = dist > 6.75 - 0.05 or (abs(lat) > 6.55 and d < 2.99)
        if abs(lat) > 6.55 and d < 2.99: zone = 'Köşe üçlük'
        elif three: zone = 'Üçlük (kanat/tepe)'
        elif dist < 1.6: zone = 'Pota dibi'
        elif abs(lat) < 2.45 and d < 5.8: zone = 'Boyalı alan'
        else: zone = 'Orta mesafe'
        chart[tm].append({'d': round(d, 2), 'y': round(lat, 2), 'made': mk, 'pts': 3 if three else 2, 'zone': zone})
chart_check = {tm: {'FGA': len(chart[tm]), 'FGM': sum(c['made'] for c in chart[tm]), '3PA': sum(c['pts'] == 3 for c in chart[tm]), '3PM': sum(c['pts'] == 3 and c['made'] for c in chart[tm])} for tm in (US, OPP)}
zones = {tm: {z: {'fga': sum(1 for c in chart[tm] if c['zone'] == z), 'fgm': sum(c['made'] for c in chart[tm] if c['zone'] == z)} for z in ('Pota dibi', 'Boyalı alan', 'Orta mesafe', 'Köşe üçlük', 'Üçlük (kanat/tepe)')} for tm in (US, OPP)}
out = {'worm': worm, 'scoring': scoring, 'runs': runs, 'droughts': dro, 'lineups': lineups, 'onoff': onoff, 'poss_summary': summ,
       'possessions': [{k: v for k, v in p.items() if k != 'ev'} for p in poss], 'to_by': {k: dict(v) for k, v in to_by.items()},
       'to_player': dict(to_player), 'to_q': {k: dict(v) for k, v in to_q.items()}, 'pts_off_to': dict(pts_off_to), 'ctx': ctx,
       'shot_types': {tm: [[k[0], k[1], v] for k, v in c.items()] for tm, c in shot_types.items()}, 'chart': chart, 'chart_check': chart_check, 'zones': zones}
os.makedirs(os.path.join(B, 'data'), exist_ok=True)
json.dump(out, open(os.path.join(B, 'data', 'pbp_analysis.json'), 'w'), ensure_ascii=False)
print('runs', [(r['team'], r['pts'], r['from'], r['to'], r['q']) for r in runs])
print('droughts', {t: [(round(a / 60, 1), b, c) for a, b, c in v[:3]] for t, v in dro.items()})
print('poss', {t: (s['poss'], s['pts'], s['ppp'], s['end']) for t, s in summ.items()})
print('pts off TO (from poss)', dict(pts_off_to), 'official BCP 6 ROK 23')
print('ctx', ctx)
print('chart check', chart_check, '| official BCP 23/60 3P 5/24, ROK 35/87 3P 13/35; vertical made segs', nv)
print('zones', zones)
print('lineups (top 8):'); [print('  ', l['min'], l['pf'], l['pa'], l['pm'], l['five']) for l in lineups[:8]]
print('bad lineup keys (not 5):', [(k, round(v['sec'] / 60, 1)) for k, v in lin_stats.items() if len(k) != 5][:5])
print('TO by type', out['to_by'][US], '| by player', dict(to_player.most_common(6)), '| by q', out['to_q'])
