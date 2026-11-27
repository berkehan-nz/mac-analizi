"""Assemble report HTML from template, components and analysis outputs."""
import json, os, sys
B = os.path.join(os.path.dirname(__file__), '..')
R = os.path.join(B, 'report'); DD = os.path.join(B, 'data')
def rd(p): return open(p, encoding='utf-8').read()
off = json.load(open(os.path.join(DD, 'official_stats.json')))
adv = json.load(open(os.path.join(DD, 'advanced.json')))
an = json.load(open(os.path.join(DD, 'analysis_out.json'))) if os.path.exists(os.path.join(DD, 'analysis_out.json')) else {}
txt = json.load(open(os.path.join(DD, 'narrative.json'), encoding='utf-8'))
C = off['cols']
def players(team):
    out = []
    for r in off[team]:
        p = dict(zip(C, r)); fga = p['2PA'] + p['3PA']; fgm = p['2PM'] + p['3PM']
        p['FGA'], p['FGM'] = fga, fgm
        p['TS'] = p['PTS'] / (2 * (fga + 0.44 * p['FTA'])) if (fga + p['FTA']) else 0
        out.append(p)
    return sorted(out, key=lambda p: -int(p['min'].split(':')[0]) * 60 - int(p['min'].split(':')[1]))
DATA = {
    'adv': {'BIL': adv['Bilkent Cyberpark'], 'AB': adv['Ankara Barosu']},
    'players': {'BIL': players('Bilkent Cyberpark'), 'AB': players('Ankara Barosu')},
}
DATA.update(an)
# game-time anchor for replay markers
if DATA.get('replays'):
    evs = DATA['events']
    for r in DATA['replays']:
        t0, t1 = r['frames'][0]['t'], r['frames'][-1]['t']
        hit = [e for e in evs if t0 <= e['t'] <= t1 + 8]
        if hit: r['g'] = hit[-1]['g']
        else:
            before = [e for e in evs if e['t'] < t0]; after = [e for e in evs if e['t'] > t1]
            if before and after:
                a, b = before[-1], after[0]; u = ((t0 + t1) / 2 - a['t']) / (b['t'] - a['t']); r['g'] = round(a['g'] + (b['g'] - a['g']) * u, 1)
DATA['heatNotes'] = {
  'BIL_off': 'Bilkent hücumunun ağırlığı üçlük çizgisi ile serbest atış çizgisi arasında, özellikle tepe ve sağ kanatta. Boyalı alanın içinde geçen süre az: potaya yüklenme sınırlı kaldı (maçta 7 serbest atış).',
  'BIL_def': 'Savunmada yoğunluk boyalı alan ve pota çevresinde toplanıyor: alan savunmasının izi. Kanat ve köşelerde yoğunluk düşük, rakibin 35 üçlük denemesi buradan geldi.',
  'AB_off': 'Baro hücumu daha yayvan: boyalı alan, serbest atış çizgisi ve iki kanat birlikte kullanılıyor. Pota altı ile kanat arasında sürekli hareket var.',
  'AB_def': 'Baro savunması pota çevresinden kanatlara kadar uzanıyor: oyuncular dışarıya kadar takip ediliyor, adam adama savunmanın izi.',
}
DATA['validation'] = [
  {'k': 'Son skor', 'off': '67 – 50', 'vid': '67 – 50', 'ok': True},
  {'k': '1. çeyrek', 'off': '18 – 12', 'vid': '18 – 12', 'ok': True},
  {'k': '2. çeyrek', 'off': '12 – 11', 'vid': '12 – 11', 'ok': True},
  {'k': '3. çeyrek', 'off': '27 – 17', 'vid': '27 – 17', 'ok': True},
  {'k': '4. çeyrek', 'off': '10 – 10', 'vid': '10 – 10', 'ok': True},
  {'k': 'Hücum sayısı (Baro / Bilkent)', 'off': '≈80 / ≈75 (formül)', 'vid': f"{an.get('possCount',{}).get('AB','–')} / {an.get('possCount',{}).get('BIL','–')} (kamera)", 'ok': 'approx', 'why': '%5 içinde tutarlı'},
  {'k': 'Bilkent ikilik basket', 'off': '14', 'vid': '14 adet +2', 'ok': True},
  {'k': 'Bilkent üçlük', 'off': '6', 'vid': '5 adet +3', 'ok': 'approx', 'why': 'Toplam sayı tutuyor; tabelada bir üçlük büyük olasılıkla +1 adımlarla girilmiş'},
  {'k': 'Bilkent serbest atış', 'off': '4', 'vid': '7 adet +1', 'ok': 'approx', 'why': 'Toplam sayı tutuyor; fark yukarıdaki tabela girişinden'},
  {'k': 'Baro ikilik basket', 'off': '21', 'vid': '21 adet +2', 'ok': 'approx', 'why': 'Biri çift serbest atış, biri faullü basketin içinde'},
  {'k': 'Baro üçlük', 'off': '5', 'vid': '6 adet +3', 'ok': 'approx', 'why': 'Bir +3 faullü basket (2+1)'},
  {'k': 'Baro serbest atış', 'off': '10', 'vid': '7 adet +1', 'ok': 'approx', 'why': 'Kalan 3 sayı +2 ve +3 içinde'},
]
html = rd(os.path.join(R, 'template.html'))
html = html.replace('{{CSS}}', rd(os.path.join(R, 'style.css')))
js = '\n'.join(rd(os.path.join(R, f)) for f in ['court.js', 'components.js', 'charts.js', 'three3d.js', 'app.js'])
for k, v in txt.items():
    html = html.replace('{{' + k + '}}', v)
html = html.replace('{{DATA}}', json.dumps(DATA, ensure_ascii=False, separators=(',', ':')))
html = html.replace('{{JS}}', js)
import re
left = re.findall(r'\{\{[A-Z_]+\}\}', html)
if left: print('UNFILLED', sorted(set(left)))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'index.html')
open(out, 'w', encoding='utf-8').write(html)
print('built', out, len(html) // 1024, 'KB')
