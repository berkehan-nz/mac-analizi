"""Rakibin oynadığı bir maçın PBP'sinden scouting verisi: sahadaki beşliler, hücumlar, şut profili, kayıplar, oyuncu eğilimleri.

Kullanım: python3 -I analyze_opp_game.py <pbp.json> <scout_team> <out.json>
Doğrulamalar (assert): sahada kalma dakikaları = resmi dakika, sahadayken +/- = resmi +/-, sayılar = skor.
"""
import json, sys, collections as C

d = json.load(open(sys.argv[1])); T = sys.argv[2]; OUT = sys.argv[3]
E, BOX = d['events'], d['box']; TEAMS = d['meta']['teams']; O = [t for t in TEAMS if t != T][0]
sec = lambda e: (e['q'] - 1) * 600 + 600 - (int(e['clock'][:2]) * 60 + int(e['clock'][3:]))
NAME = {t: {r['no']: r['name'] for r in BOX[t]} for t in TEAMS}

# ---------- sahadaki beşliler ----------
on = {t: set() for t in TEAMS}; stints = {t: C.defaultdict(list) for t in TEAMS}; cur_q = 0; start = {t: {} for t in TEAMS}
def close(t, n, s): stints[t][n].append((start[t].pop(n), s))
for i, e in enumerate(E):
    s = sec(e)
    if e['q'] != cur_q:
        if cur_q:
            for t in TEAMS:
                for n in list(on[t]): close(t, n, cur_q * 600)
        cur_q = e['q']
        for t in TEAMS:
            on[t] = set(d['starters'][str(cur_q)][t]);
            for n in on[t]: start[t][n] = (cur_q - 1) * 600
    e['on'] = {t: sorted(on[t]) for t in TEAMS}
    # çeyrek başı (10:00) değişiklikleri çeyrek ilk beşine zaten işlenmiş: tekrar uygulanmaz
    if e['type'] == 'out' and e['no'] in on[e['team']]: close(e['team'], e['no'], s); on[e['team']].discard(e['no'])
    elif e['type'] == 'in' and e['no'] not in on[e['team']]: on[e['team']].add(e['no']); start[e['team']][e['no']] = s
for t in TEAMS:
    for n in list(on[t]): close(t, n, cur_q * 600)
mins = {t: {n: sum(b - a for a, b in v) / 60 for n, v in stints[t].items()} for t in TEAMS}
for t in TEAMS:
    for r in BOX[t]:
        assert abs(mins[t].get(r['no'], 0) - r['min']) < 0.1, (t, r['no'], mins[t].get(r['no']), r['min'])

# skor olaylarında sahadaki beşli (serbest atışlarda faul anındaki beşli yerine atış anı kullanılır; resmi +/- ile karşılaştırılır)
pm = {t: C.Counter() for t in TEAMS}; prev = (0, 0)
for e in E:
    if 'score' not in e: continue
    a, b = map(int, e['score'].split('-')); da, db = a - prev[0], b - prev[1]; prev = (a, b)
    gain = {TEAMS[0]: da - db, TEAMS[1]: db - da}
    for t in TEAMS:
        for n in e['on'][t]: pm[t][n] += gain[t]
pm_ok = all(pm[t][r['no']] == r['pm'] for t in TEAMS for r in BOX[t])

# ---------- hücumlar ----------
poss = []; cur = None; qq = 0
for i, e in enumerate(E):
    if e['q'] != qq: qq = e['q']; cur = None
    if e['type'] in ('shot', 'ft', 'to', 'oreb', 'dreb'):
        t = e['team']
        if t != cur:
            poss.append({'team': t, 'q': e['q'], 't0': sec(e), 'i0': i, 'start': 'dreb' if e['type'] == 'dreb' else ('to' if poss and poss[-1]['team'] != t and E[i - 1]['type'] in ('to', 'stl') else 'other'), 'on': e['on'], 'ev': []})
            cur = t
        poss[-1]['ev'].append(i)
for p in poss:
    evs = [E[i] for i in p['ev']]
    p['pts'] = sum(e['pts'] for e in evs if e['type'] == 'shot' and e['made']) + sum(1 for e in evs if e['type'] == 'ft' and e['made'])
    p['to'] = any(e['type'] == 'to' for e in evs); p['fga'] = sum(e['type'] == 'shot' for e in evs); p['orb'] = sum(e['type'] == 'oreb' for e in evs)
# hücumu başlatan olay: rakibin top kaybı/çalma sonrası ise 'to'
for k, p in enumerate(poss):
    if k and poss[k - 1]['to']: p['start'] = 'to'
    elif k and p['start'] != 'dreb':
        pe = E[poss[k - 1]['ev'][-1]]
        p['start'] = 'make' if pe['type'] in ('shot', 'ft') and pe.get('made') else p['start']
PS = {t: {'poss': sum(p['team'] == t for p in poss), 'pts': sum(p['pts'] for p in poss if p['team'] == t)} for t in TEAMS}
final = list(map(int, [e for e in E if 'score' in e][-1]['score'].split('-')))
assert PS[TEAMS[0]]['pts'] == final[0] and PS[TEAMS[1]]['pts'] == final[1], (PS, final)
for t in TEAMS:
    PS[t]['ppp'] = PS[t]['pts'] / PS[t]['poss']
    for st in ('dreb', 'to', 'make'):
        L = [p for p in poss if p['team'] == t and p['start'] == st]
        PS[t]['start_' + st] = {'n': len(L), 'pts': sum(p['pts'] for p in L), 'quick': sum(1 for p in L if p['pts'] and E[p['ev'][-1]] and sec(E[p['ev'][-1]]) - p['t0'] <= 8)}
    PS[t]['by_q'] = {q: {'poss': sum(1 for p in poss if p['team'] == t and p['q'] == q), 'pts': sum(p['pts'] for p in poss if p['team'] == t and p['q'] == q)} for q in (1, 2, 3, 4)}

# ---------- takım şut profili ----------
def team_prof(t):
    sh = [e for e in E if e['team'] == t and e['type'] == 'shot']; ft = [e for e in E if e['team'] == t and e['type'] == 'ft']
    zone = lambda e: '3' if e['pts'] == 3 else ('paint' if e['paint'] else 'mid')
    Z = {z: {'fga': sum(zone(e) == z for e in sh), 'fgm': sum(zone(e) == z and e['made'] for e in sh)} for z in ('paint', 'mid', '3')}
    for z in Z: Z[z]['pts'] = Z[z]['fgm'] * (3 if z == '3' else 2)
    tos = [e for e in E if e['team'] == t and e['type'] == 'to']
    opp = [x for x in TEAMS if x != t][0]
    orb = sum(e['type'] == 'oreb' for e in E if e['team'] == t); odr = sum(e['type'] == 'dreb' for e in E if e['team'] == opp)
    made = [e for e in sh if e['made']]
    ast_made = 0
    for i, e in enumerate(E):
        if e['team'] == t and e['type'] == 'shot' and e['made'] and i + 1 < len(E) and E[i + 1]['type'] == 'ast' and E[i + 1]['team'] == t: ast_made += 1
    return {'zones': Z, 'fga': len(sh), 'fgm': len(made), 'fta': len(ft), 'ftm': sum(e['made'] for e in ft),
            'sc_pts': sum(e['pts'] for e in made if e['sc']), 'fb_pts': sum(e['pts'] for e in made if e['fb']) + sum(1 for e in ft if e['made'] and 'fast break' in e['act']),
            'fto_pts': sum(e['pts'] for e in made if e['fto']), 'to': len(tos), 'to_types': dict(C.Counter(e['sub'] for e in tos)),
            'live_to': sum(1 for i, e in enumerate(E) if e['team'] == t and e['type'] == 'to' and any(E[j]['type'] == 'stl' and E[j]['team'] == opp for j in range(i, min(i + 3, len(E))))),
            'orb': orb, 'orb_ch': orb + odr, 'ast_made': ast_made,
            'shot_types': dict(C.Counter(e['shot'] for e in sh)), 'pf': sum(e['type'] == 'pf' for e in E if e['team'] == t)}
TP = {t: team_prof(t) for t in TEAMS}

# ---------- oyuncu profili (scout edilen takım) ----------
P = {}
for r in BOX[T]:
    n = r['no']; ev = [e for e in E if e['team'] == T and e.get('no') == n]
    sh = [e for e in ev if e['type'] == 'shot']
    z = C.Counter('3' if e['pts'] == 3 else ('paint' if e['paint'] else 'mid') for e in sh); zm = C.Counter('3' if e['pts'] == 3 else ('paint' if e['paint'] else 'mid') for e in sh if e['made'])
    qmin = {q: sum(max(0, min(b, q * 600) - max(a, (q - 1) * 600)) for a, b in stints[T].get(n, [])) / 60 for q in (1, 2, 3, 4)}
    ast_to = C.Counter()
    for i, e in enumerate(E):
        if e['team'] == T and e['type'] == 'ast' and e.get('no') == n and i > 0 and E[i - 1]['type'] == 'shot': ast_to[E[i - 1].get('no')] += 1
    usage = r['fga'] + 0.44 * r['fta'] + r['to']
    P[n] = {'name': r['name'], 'no': n, 'starter': r['starter'], 'captain': r.get('captain', False), 'min': round(r['min'], 1), 'pts': r['pts'], 'fgm': r['fgm'], 'fga': r['fga'], '3pm': r['3pm'], '3pa': r['3pa'],
            'ftm': r['ftm'], 'fta': r['fta'], 'oreb': r['oreb'], 'dreb': r['dreb'], 'ast': r['ast'], 'to': r['to'], 'stl': r['stl'], 'blk': r['blk'], 'pf': r['pf'], 'fd': r['fd'], 'pm': r['pm'], 'eff': r['eff'],
            'zones': {k: [zm[k], z[k]] for k in ('paint', 'mid', '3')}, 'to_types': dict(C.Counter(e['sub'] for e in ev if e['type'] == 'to')),
            'qmin': {q: round(v, 1) for q, v in qmin.items()}, 'ast_to': {NAME[T].get(k, '?'): v for k, v in ast_to.items()},
            'usage': round(usage, 1), 'tsa': r['fga'] + 0.44 * r['fta'], 'n_stints': len(stints[T].get(n, []))}
tot_usage = sum(p['usage'] for p in P.values())
for p in P.values(): p['usage_share'] = p['usage'] / tot_usage

# ---------- beşliler ----------
# basit ve doğrulanabilir yol: dakikaları stint kesişiminden hesapla
def lineup_minutes(t):
    marks = sorted({0, 2400} | {a for v in stints[t].values() for a, b in v} | {b for v in stints[t].values() for a, b in v})
    out = C.defaultdict(float)
    for a, b in zip(marks, marks[1:]):
        m = (a + b) / 2; five = tuple(sorted(n for n, v in stints[t].items() if any(x <= m < y for x, y in v)))
        if len(five) == 5: out[five] += (b - a) / 60
    return out
LU = {}
for t in TEAMS:
    lm = lineup_minutes(t); assert abs(sum(lm.values()) - 40) < 0.05, (t, sum(lm.values()))
    sc = C.defaultdict(lambda: [0, 0]); prev = (0, 0)
    for e in E:
        if 'score' not in e: continue
        a, b = map(int, e['score'].split('-')); g = (a - prev[0], b - prev[1]); prev = (a, b)
        k = tuple(e['on'][t]); i = TEAMS.index(t); sc[k][0] += g[i]; sc[k][1] += g[1 - i]
    LU[t] = sorted([{'five': list(k), 'names': [NAME[t][n] for n in k], 'min': round(v, 1), 'pf': sc[k][0], 'pa': sc[k][1]} for k, v in lm.items()], key=lambda x: -x['min'])

# ---------- seriler, molalar, değişiklikler ----------
runs = []; cur_t, cur_pts, run_start, prev = None, 0, None, (0, 0)
for e in E:
    if 'score' not in e: continue
    a, b = map(int, e['score'].split('-')); g = (a - prev[0], b - prev[1]); prev = (a, b)
    t = TEAMS[0] if g[0] else TEAMS[1]; p = max(g)
    if t == cur_t: cur_pts += p
    else:
        if cur_t and cur_pts >= 8: runs.append({'team': cur_t, 'pts': cur_pts, 'from': run_start})
        cur_t, cur_pts, run_start = t, p, {'q': e['q'], 'clock': e['clock'], 'score': e['score']}
if cur_pts >= 8: runs.append({'team': cur_t, 'pts': cur_pts, 'from': run_start})
timeouts = [{'team': e['team'], 'q': e['q'], 'clock': e['clock'], 'score': next((x['score'] for x in reversed(E[:i]) if 'score' in x), '0-0')} for i, e in enumerate(E) if e['type'] == 'timeout']
subs = {t: sum(1 for e in E if e['type'] == 'in' and e['team'] == t) for t in TEAMS}

out = {'meta': d['meta'], 'scout': T, 'opp': O, 'poss': PS, 'team': TP, 'players': P, 'lineups': {t: LU[t][:12] for t in TEAMS}, 'n_lineups': {t: len(LU[t]) for t in TEAMS},
       'runs': runs, 'timeouts': timeouts, 'subs': subs, 'pm_ok': pm_ok, 'stints': {t: {str(n): v for n, v in stints[t].items()} for t in TEAMS},
       'box': BOX, 'starters': d['starters'],
       # video eşlemesi için hücum listesi: ts = hücumun başladığı an (önceki hücumun son olayı), te = son olayı (oyun saniyesi)
       'poss_list': [{'team': p['team'], 'q': p['q'], 'start': p['start'], 'ts': sec(E[poss[k - 1]['ev'][-1]]) if k and poss[k - 1]['q'] == p['q'] else (p['q'] - 1) * 600,
                      'te': sec(E[p['ev'][-1]]), 'pts': p['pts'], 'to': p['to']} for k, p in enumerate(poss)]}
json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=1)
print('poss', {t: (PS[t]['poss'], PS[t]['pts'], round(PS[t]['ppp'], 2)) for t in TEAMS}, 'pm_ok', pm_ok, 'subs', subs)
for t in TEAMS: print(t, 'zones', TP[t]['zones'], 'sc', TP[t]['sc_pts'], 'fb', TP[t]['fb_pts'], 'fto', TP[t]['fto_pts'], 'TO', TP[t]['to'], TP[t]['to_types'], 'live', TP[t]['live_to'], 'orb', TP[t]['orb'], '/', TP[t]['orb_ch'], 'astm', TP[t]['ast_made'], '/', TP[t]['fgm'], 'pf', TP[t]['pf'])
print('starts', {t: {k: PS[t][k] for k in PS[t] if k.startswith('start')} for t in TEAMS})
print('runs', runs); print('timeouts', timeouts)
for t in TEAMS: print(t, 'lineups', [(x['names'], x['min'], f"{x['pf']}-{x['pa']}") for x in LU[t][:6]], 'n', len(LU[t]))
