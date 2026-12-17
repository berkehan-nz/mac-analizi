"""Parse FIBA play-by-play text (pdftotext -layout) into structured events + lineups.
usage: parse_pbp.py stats.txt out.json"""
import re, sys, json
lines = open(sys.argv[1], encoding='utf-8').read().split('\n')
ev = []; q = 0; hdr = None; starters = {}
TEAM_L, TEAM_R = 'BCP', 'ROK'
for ln in lines:
    mq = re.search(r'^\s*Quarter (\d)\s*$', ln)
    if mq: q = int(mq.group(1)); continue
    ms = re.match(r'^(BCP|ROK)\s+(.+)$', ln.strip())
    if ms and q and 'Quarter Starters' not in ln and re.match(r'^(BCP|ROK)\s+\d', ln.strip()):
        starters.setdefault(q, {})[ms.group(1)] = re.findall(r'(\d+) ([A-ZÇĞİÖŞÜ][^\d]+?)(?= \d|$)', ms.group(2).strip())
        continue
    if 'Game Time' in ln and 'Score' in ln:
        hdr = (ln.index('Score'), ln.rindex('ROKETSAN')); continue
    m = re.match(r'^\s*(\d\d:\d\d)\s+(\S.*)$', ln)
    if not m or not q or hdr is None: continue
    clock = m.group(1); s_idx, r_idx = hdr
    segs = [(mm.start(), mm.group().strip()) for mm in re.finditer(r'\S(?:.*?)(?=\s{3,}|$)', ln[m.start(2):])]
    segs = [(a + m.start(2), t) for a, t in segs]
    left = right = ''; sc = None
    for a, t in segs:
        ms_ = re.fullmatch(r'(\d+)-(\d+)', t)
        if ms_ and s_idx - 20 <= a <= s_idx + 12: sc = ms_; continue
        if re.fullmatch(r'[+-]?\d+', t) and s_idx - 5 <= a <= r_idx: continue
        if a < s_idx - 15: left = (left + ' ' + t).strip()
        else: right = (right + ' ' + t).strip()
    for team, txt in ((TEAM_L, left), (TEAM_R, right)):
        if not txt: continue
        mp = re.match(r'^(\d+) (\S+ \S)\b\s*(.*)$', txt)
        no, name, act = (int(mp.group(1)), mp.group(2), mp.group(3)) if mp else (None, None, txt)
        e = {'q': q, 'clock': clock, 'team': team, 'no': no, 'name': name, 'act': act}
        if sc: e['score'] = [int(sc.group(1)), int(sc.group(2))]
        a = act.lower()
        if 'fg' in a and ('made' in a or 'missed' in a):
            e['type'] = 'shot'; e['made'] = 'made' in a.split(',')[-1] if ',' in a else 'made' in a
            e['made'] = bool(re.search(r'\bmade\b', a)); e['pts'] = 3 if '3pt' in a else 2
            e['ctx'] = [k for k in ('2nd chance', 'from turnover', 'fast break', 'in the paint') if k in a]
            e['shot'] = re.sub(r'.*?(?:in the paint, |fg, |fg )', '', a).replace(' made', '').replace(' missed', '').split(' (')[0].strip(', ')
        elif 'free throw' in a: e['type'] = 'ft'; e['made'] = bool(re.search(r'\bmade\b', a)); e['pts'] = 1
        elif 'turnover' in a: e['type'] = 'to'; e['sub'] = a.split('turnover')[-1].strip(', ')
        elif 'steal' in a: e['type'] = 'stl'
        elif 'block' in a: e['type'] = 'blk'
        elif 'offensive rebound' in a: e['type'] = 'oreb'
        elif 'defensive rebound' in a: e['type'] = 'dreb'
        elif 'rebound' in a: e['type'] = 'reb'
        elif 'assist' in a: e['type'] = 'ast'
        elif 'foul' in a and 'turnover' not in a: e['type'] = 'foul'; e['sub'] = a
        elif 'substitution in' in a: e['type'] = 'sub_in'
        elif 'substitution out' in a: e['type'] = 'sub_out'
        elif 'timeout' in a: e['type'] = 'timeout'
        elif 'jump ball' in a: e['type'] = 'jump'
        else: e['type'] = 'other'
        ev.append(e)
json.dump({'events': ev, 'starters': starters}, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
print(len(ev), 'events; quarters', sorted({e['q'] for e in ev}), 'starters', {k: {t: len(v) for t, v in d.items()} for k, d in starters.items()})
