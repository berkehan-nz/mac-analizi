"""PBP olaylarından oyuncu istatistiğini yeniden hesaplar ve resmi kutu skorla karşılaştırır."""
import json, sys, collections as C
d = json.load(open(sys.argv[1])); E = d['events']; bad = 0
for t, rows in d['box'].items():
    for r in rows:
        ev = [e for e in E if e['team'] == t and e.get('no') == r['no'] and not e.get('teamreb')]
        sh = [e for e in ev if e['type'] == 'shot']; ft = [e for e in ev if e['type'] == 'ft']
        calc = {'fgm': sum(e['made'] for e in sh), 'fga': len(sh), '3pm': sum(e['made'] for e in sh if e['pts'] == 3), '3pa': sum(e['pts'] == 3 for e in sh),
                'ftm': sum(e['made'] for e in ft), 'fta': len(ft), 'oreb': sum(e['type'] == 'oreb' for e in ev), 'dreb': sum(e['type'] == 'dreb' for e in ev),
                'ast': sum(e['type'] == 'ast' for e in ev), 'to': sum(e['type'] == 'to' for e in ev), 'stl': sum(e['type'] == 'stl' for e in ev),
                'blk': sum(e['type'] == 'blk' for e in ev), 'pf': sum(e['type'] == 'pf' for e in ev), 'fd': sum(e['type'] == 'fd' for e in ev)}
        calc['pts'] = sum(e['pts'] for e in sh if e['made']) + calc['ftm']
        diff = {k: (v, r[k]) for k, v in calc.items() if v != r[k]}
        if diff: bad += 1; print('MISMATCH', t, r['no'], r['name'], diff)
# skor akışı
last = {}
for e in E:
    if 'score' in e: last = e['score']
print('final score from pbp', last, '| team rebounds', [(e['team'], e['type']) for e in E if e.get('teamreb')])
print('OK' if not bad else f'{bad} mismatches')
