"""Assemble match-2 report HTML from template, JS components, narrative and analysis outputs."""
import json, os, sys, re
B = os.path.join(os.path.dirname(__file__), '..'); R = os.path.join(B, 'report'); DD = os.path.join(B, 'data')
rd = lambda p: open(p, encoding='utf-8').read()
L = lambda f: json.load(open(os.path.join(DD, f), encoding='utf-8'))
off, pa, deep, txt = L('official_stats.json'), L('pbp_analysis.json'), L('deep.json'), L('narrative.json')
vid = L('video_out.json') if os.path.exists(os.path.join(DD, 'video_out.json')) else {}
C = off['cols']
def players(team):
    out = []
    for r in off[team]:
        p = dict(zip(C, r)); fga = p['2PA'] + p['3PA']; fgm = p['2PM'] + p['3PM']
        p['FGA'], p['FGM'] = fga, fgm; p['REB'] = p['OREB'] + p['DREB']
        p['TS'] = p['PTS'] / (2 * (fga + 0.44 * p['FTA'])) if (fga + p['FTA']) else 0
        out.append(p)
    return sorted(out, key=lambda p: -int(p['min'].split(':')[0]) * 60 - int(p['min'].split(':')[1]))
# display names from narrative module
NAMES = {1: 'Alp BOSTANCI', 2: 'Oluş AKTAŞ', 5: 'Ethem ARKIN', 6: 'İnan KÖPRÜLÜ', 7: 'Caner İPEK', 8: 'Serdar ŞAHİN', 10: 'Emre İŞLER', 13: 'Berkehan TÜRK',
 17: 'Ahmet Taner MAY', 48: 'Burak Can KIŞLA', 57: 'Hakan ÖZTÜRK', 99: 'Serhat DERNEK', }
RNAMES = {5: 'Altuğ ÇİMEN', 6: 'Yağız TÜRKYILMAZ', 7: 'Kaan DAYAN', 9: 'Arda AKDOĞAN', 13: 'Haktan PULAT', 18: 'Serhat KERİMOĞLU', 21: 'Çağatay KOÇOĞLU',
 22: 'Nurhan ERK', 90: 'Taylan UZUNLAR', 93: 'Atakan GEÇKO', 97: 'Ozan SOYYİĞİT', 98: 'Mehmet Sinan SAVAŞ'}
PB, PR = players('Bilkent Cyberpark'), players('Roketsan')
for p in PB: p['name'] = NAMES[p['no']]
for p in PR: p['name'] = RNAMES[p['no']]
ff = deep['ff']
adv = {k: {'eFG': ff[s]['efg'], 'TOVp': ff[s]['tov'], 'OREBp': ff[s]['orb'], 'FTr': ff[s]['ftr']} for k, s in (('BIL', 'BCP'), ('AB', 'ROK'))}
worm = [{'g': p['g'], 'a': p['b'], 'b': p['a']} for p in pa['worm']]   # a = Roketsan, b = Cyberpark
def runlab(r):
    tm = 'BIL' if r['team'] == 'BCP' else 'AB'; who = 'Cyberpark' if tm == 'BIL' else 'Roketsan'
    return {'team': tm, 'g0': r['g0'], 'g1': r['g1'], 'label': f"{who} {r['pts']}–0 serisi", 'desc': f"{r['q']}. çeyrek · {r['from'][0]}–{r['from'][1]} → {r['to'][0]}–{r['to'][1]}"}
shots = {'BIL': pa['chart']['BCP'], 'AB': pa['chart']['ROK']}
DATA = {'names': {'us': 'Cyberpark', 'opp': 'Roketsan', 'oppShort': 'Roketsan'}, 'adv': adv, 'players': {'BIL': PB, 'AB': PR},
        'worm': worm, 'events': [], 'runs': [runlab(r) for r in pa['runs']], 'shots': shots}
DATA.update(vid)
DATA['validation'] = [
  {'k': 'Son skor ve çeyrekler', 'off': '64–96 · 18–22, 16–19, 14–25, 16–30', 'vid': 'Olay kaydı ve tabela aynı', 'ok': True},
  {'k': 'Oyuncu toplamları = takım toplamı', 'off': 'Sayı, şut, ribaund, asist, kayıp', 'vid': 'Tüm kalemler', 'ok': True},
  {'k': 'Olay kaydından şut sayıları', 'off': '2P 18/36 · 3P 5/24 · SA 13/17 (CP)', 'vid': 'Birebir; Roketsan 22/52 · 13/35 · 13/18', 'ok': True},
  {'k': 'Şut çizelgesi işaretleri', 'off': '58 isabet · 89 kaçan', 'vid': '58 + 89 işaret okundu', 'ok': True},
  {'k': 'Üçlük ayrımı (mesafeden)', 'off': 'CP 5/24 · RS 13/35', 'vid': 'CP 5/24 · RS 13/35', 'ok': True},
  {'k': 'Top kaybı', 'off': '23 oyuncu + 3 takım = 26 · RS 10', 'vid': '26 · 10', 'ok': True},
  {'k': 'Hücum ribaundu (takım dahil)', 'off': 'CP 9+4 · RS 21+6', 'vid': '13 · 27', 'ok': True},
  {'k': 'Hücum sayısı', 'off': '80,5 / 77,9 (formül)', 'vid': '79 / 79 (olay kaydı)', 'ok': 'approx', 'why': 'Formül tahmini; olay kaydı kesin sayım'},
  {'k': 'Top kaybından sayı (Roketsan)', 'off': '23', 'vid': '25 (hücum yöntemi)', 'ok': 'approx', 'why': 'Tanım farkı: kayıptan sonraki hücumun tüm sayıları'},
] + vid.get('validation_extra', [])
html = rd(os.path.join(R, 'template.html'))
html = html.replace('{{CSS}}', rd(os.path.join(R, 'style.css')))
js = '\n'.join(rd(os.path.join(R, f)) for f in ['court.js', 'components.js', 'charts.js', 'three3d.js', 'app.js'])
for k, v in txt.items(): html = html.replace('{{' + k + '}}', v)
html = html.replace('{{DATA}}', json.dumps(DATA, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
html = html.replace('{{JS}}', js)
left = re.findall(r'\{\{[A-Z_0-9]+\}\}', html)
if left: print('UNFILLED', sorted(set(left)))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'index.html')
open(out, 'w', encoding='utf-8').write(html)
print('built', out, len(html) // 1024, 'KB')
