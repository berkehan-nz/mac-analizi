"""FIBA (Genius Sports) PDF raporundan kutu skor ve play-by-play çıkarır.

Kullanım: python3 -I parse_pbp_pdf.py <pdf> <out.json>
Çıktı: {"meta", "box": {takım: [oyuncu satırları]}, "events": [...], "starters": {q: {takım: [no]}}}
PBP sayfalarında sütunlar x konumuna göre ayrılır: sol takım metni, skor, fark, sağ takım metni.
"""
import json, re, sys
import pdfplumber

PDF, OUT = sys.argv[1], sys.argv[2]
pdf = pdfplumber.open(PDF)

def rows(page, tol=2.5):
    W = sorted(page.extract_words(), key=lambda w: (round(w['top']), w['x0']))
    out = []
    for w in W:
        if out and abs(out[-1][0] - w['top']) <= tol: out[-1][1].append(w)
        else: out.append([w['top'], [w]])
    return [sorted(r[1], key=lambda w: w['x0']) for r in out]

# ---------- kutu skor (ilk sayfa = maç sonu) ----------
def parse_box_rows(page):
    """Satır başına: no, isim, başlangıç, dakika ve 24 sayısal alan (son alan sayı)."""
    box, team, teams = {}, None, []
    for ln in page.extract_text().split('\n'):
        s = ln.strip()
        m = re.match(r'^(.+?) \(([A-Z]+)\)', s)
        if m and not re.match(r'^\*?\d', s): team = m.group(2); teams.append(team); box[team] = []; continue
        if team is None: continue
        m = re.match(r'^(\*?)(\d+) (.+?) (\d+:\d+) (.*)$', s)
        if not m: continue
        nums = m.group(5).replace('/', ' ').split()
        if len(nums) != 24: continue
        f = [float(x.replace(',', '.')) for x in nums]
        r = dict(zip(['fgm', 'fga', 'fgp', '2pm', '2pa', '2pp', '3pm', '3pa', '3pp', 'ftm', 'fta', 'ftp', 'oreb', 'dreb', 'reb', 'ast', 'to', 'stl', 'blk', 'pf', 'fd', 'pm', 'eff', 'pts'], f))
        r = {k: (int(v) if k[-1] != 'p' else v) for k, v in r.items()}
        mm, ss = m.group(4).split(':')
        r.update(no=int(m.group(2)), name=m.group(3).replace(' (C)', '').strip(), captain='(C)' in m.group(3), starter=m.group(1) == '*', min=int(mm) + int(ss) / 60)
        box[team].append(r)
    return box, teams

box, TEAMS = parse_box_rows(pdf.pages[0])
LEFT, RIGHT = TEAMS  # PDF'de soldaki takım ilk listelenen
hdr = pdf.pages[0].extract_text()
meta = {'teams': TEAMS, 'title': re.search(r'\n(.+ \d+ – \d+ .+)\n', hdr).group(1).strip(),
        'date': re.search(r'(\w{3} \d{2} \w{3} \d{4})', hdr).group(1), 'venue': hdr.split('\n')[1].split(',')[0].strip()}

# ---------- play-by-play ----------
TIME = re.compile(r'^\d{2}:\d{2}$')
events, starters, q, held = [], {}, 0, []
for pi in range(len(pdf.pages)):
    page = pdf.pages[pi]
    t = page.extract_text() or ''
    if 'Play by Play' not in t.split('\n')[0]: continue
    R_ = rows(page); hdr_top = max([r[0]['top'] for r in R_ if r[0]['text'] == 'Scoring'] or [0]) + 20
    for r in R_:
        if r[0]['top'] < hdr_top: continue  # sayfa başlığı
        txt = ' '.join(w['text'] for w in r)
        mq = re.match(r'^(Quarter|Overtime) (\d+)$', txt)
        if mq: q = int(mq.group(2)) + (4 if mq.group(1) == 'Overtime' else 0); starters[q] = {}; continue
        if r[0]['text'] in ('ING', 'BAR') or (r[0]['x0'] < 45 and r[0]['text'] in TEAMS):
            if q and r[0]['x0'] < 45 and len(r) > 2:
                starters[q][r[0]['text']] = [int(w['text']) for w in r[1:] if w['text'].isdigit()]
            continue
        if TIME.match(r[0]['text']) and r[0]['x0'] < 70:
            L = [w['text'] for w in r[1:] if 70 <= w['x0'] < 285]
            S = [w['text'] for w in r[1:] if 285 <= w['x0'] < 335]
            Rr = [w['text'] for w in r[1:] if w['x0'] >= 365]
            first = None
            if not (L or Rr) and held: first = held.pop()          # saat iki satırlı hücrenin ortasında
            for side, words in held:                               # önceki olayın devam satırları
                if events: events[-1]['text'] += ' ' + ' '.join(words)
            held = []
            if first: side, words = first
            else: side, words = (LEFT, L) if L else (RIGHT, Rr)
            ev = {'q': q, 'clock': r[0]['text'], 'team': side, 'text': ' '.join(words)}
            sc = [x for x in S if re.match(r'^\d+-\d+$', x)]
            if sc: ev['score'] = sc[0]
            events.append(ev)
        elif q and r[0]['x0'] >= 70 and not re.search(r'Game Time|Scoring by|Report Generated|Crew Chief|Attendance|Game No|Play by Play', txt):
            L = [w['text'] for w in r if 70 <= w['x0'] < 285]; Rr = [w['text'] for w in r if w['x0'] >= 365]
            if L or Rr: held.append((LEFT, L) if L else (RIGHT, Rr))
    for side, words in held:
        if events: events[-1]['text'] += ' ' + ' '.join(words)
    held = []

# ---------- olay sınıflama ----------
def classify(e):
    s = e['text']
    m = re.match(r'^(\d+) (.+?) ([A-ZÇĞİÖŞÜ])\.? (.*)$', s)
    if m: e['no'] = int(m.group(1)); e['name'] = m.group(2) + ' ' + m.group(3); act = m.group(4)
    else: act = s
    act = re.sub(r'\s+', ' ', act).strip()
    e['act'] = act
    cnt = re.search(r'\((\d+)(?: - (\d+))?\)\s*$', act)
    a = re.sub(r'\s*\([\d -]+\)\s*$', '', act)
    if re.match(r'^[23]pt FG', a):
        e['type'] = 'shot'; e['pts'] = int(a[0]); e['made'] = a.endswith('made')
        e['paint'] = 'in the paint' in a; e['sc'] = 'second chance' in a; e['fb'] = 'fast break' in a; e['fto'] = 'from turnover' in a
        e['shot'] = re.sub(r'^.*, ', '', a).replace(' made', '').replace(' missed', '')
    elif a.startswith('free throw'):
        mm = re.search(r'(\d) - (\d) (made|missed)', a); e['type'] = 'ft'; e['made'] = mm.group(3) == 'made'; e['ftn'], e['ftof'] = int(mm.group(1)), int(mm.group(2))
    elif 'dead ball rebound' in a or a.startswith(('team ', 'Team ')): e['type'] = 'oreb' if 'offensive' in a else 'dreb'; e['teamreb'] = True
    elif 'offensive rebound' in a: e['type'] = 'oreb'
    elif 'defensive rebound' in a: e['type'] = 'dreb'
    elif a.startswith('assist'): e['type'] = 'ast'
    elif a.startswith('steal'): e['type'] = 'stl'
    elif a.startswith('block'): e['type'] = 'blk'
    elif a.startswith('turnover'): e['type'] = 'to'; e['sub'] = a.replace('turnover ', '')
    elif a.startswith('foul received'): e['type'] = 'fd'
    elif a.startswith('foul'): e['type'] = 'pf'; e['sub'] = a.replace('foul ', '')
    elif a.startswith('substitution in'): e['type'] = 'in'
    elif a.startswith('substitution out'): e['type'] = 'out'
    elif 'Timeout' in a: e['type'] = 'timeout'
    elif 'jumpball' in a: e['type'] = 'jump'
    else: e['type'] = 'other'
    return e

events = [classify(e) for e in events]
json.dump({'meta': meta, 'box': box, 'starters': starters, 'events': events}, open(OUT, 'w'), ensure_ascii=False, indent=0)
print(meta, {t: len(box[t]) for t in box}, 'events', len(events), 'quarters', sorted(starters))
print('types', {k: sum(1 for e in events if e['type'] == k) for k in sorted({e['type'] for e in events})})
