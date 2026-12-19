"""ING maç önü raporu: veriden metin + tablo + rotasyon planı -> report/index.html
Girdi: data/ing_scout.json (analyze_opp_game.py), data/our_side.json (our_side.py), season/2026-27/{season,roster}.json
Çalıştır: python3 scripts/build_report.py   (sonra: python3 analysis/site/build_all.py)
"""
import json, os, sys, html as H
B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); ROOT = os.path.abspath(os.path.join(B, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'analysis', 'scripts'))
from trsfx import sfx as _sfx
sfx = lambda n, f: _sfx(n, f).replace("'", '’')
J = lambda *p: json.load(open(os.path.join(*p), encoding='utf-8'))
S, O = J(B, 'data', 'ing_scout.json'), J(B, 'data', 'our_side.json')
SEASON, ROSTER = J(ROOT, 'season', '2026-27', 'season.json'), {p['no']: p for p in J(ROOT, 'season', '2026-27', 'roster.json')['players']}
MID = '2026-12-20-ing'; AV = SEASON['availability'][MID]
n1 = lambda v: f'{v:.1f}'.replace('.', ',')
pc = lambda v: '%' + f'{100 * v:.0f}'
p10 = lambda ppp: n1(10 * ppp)
esc = H.escape

# ---------- doğrulanmış sabitler (FIBA istatistik sayfası 1, alt tablo) ----------
FIBA = {'ING': {'fto': 7, 'paint': 18, 'sc': 6, 'fb': 3, 'bench': 8, 'pf': 5, 'oreb': 11, 'dreb': 24, 'to': 17, 'stl': 4},
        'BAR': {'fto': 25, 'paint': 54, 'sc': 21, 'fb': 31, 'bench': 20, 'pf': 6, 'oreb': 27, 'dreb': 35, 'to': 11, 'stl': 12}}
T, PS = S['team'], S['poss']
assert T['ING']['zones']['paint']['pts'] == FIBA['ING']['paint'] and T['BAR']['zones']['paint']['pts'] == FIBA['BAR']['paint']
assert T['BAR']['fb_pts'] == FIBA['BAR']['fb'] and T['ING']['fb_pts'] == FIBA['ING']['fb'] and T['ING']['pf'] == FIBA['ING']['pf']
assert (PS['ING']['poss'], PS['ING']['pts'], PS['BAR']['poss'], PS['BAR']['pts']) == (74, 46, 73, 83)
C = O['common']; US, BvU, ING, BvI = C['us_vs_bar']['us'], C['us_vs_bar']['bar'], C['ing_vs_bar']['ing'], C['ing_vs_bar']['bar']
assert (ING['oreb'], BvI['oreb'], ING['to'], BvI['to']) == (11, 27, 17, 11)
ST = O['season_team']; M1, M1o, M2, M2o = ST['m1'], ST['m1_opp'], ST['m2'], ST['m2_opp']
# video gözlemleri (scripts/video_sample.py panoları + 2 kesit; tabela skoru/saati her karede doğrulandı)
# ING yerleşik savunması (Baro'nun ING sayısından sonra başlayan hücumları): ribaund ve sayı olay kaydından
EV = J(B, 'data', 'ing_bar_pbp.json')['events']
gs = lambda e: (e['q'] - 1) * 600 + 600 - (int(e['clock'][:2]) * 60 + int(e['clock'][3:]))
SET = [p for p in S['poss_list'] if p['team'] == 'BAR' and p['start'] == 'make']
VID = {'sampled': 17, 'n': len(SET), 'pts': sum(p['pts'] for p in SET), 'oreb_poss': 0, 'oreb_n': 0, 'pts_after_oreb': 0}
for p in SET:
    ev = [e for e in EV if e['team'] == 'BAR' and e['q'] == p['q'] and p['ts'] < gs(e) <= p['te']]
    ob = [gs(e) for e in ev if e['type'] == 'oreb']
    if ob:
        VID['oreb_poss'] += 1; VID['oreb_n'] += len(ob)
        VID['pts_after_oreb'] += sum(e['pts'] if e['type'] == 'shot' else 1 for e in ev if e['type'] in ('shot', 'ft') and e.get('made') and gs(e) >= ob[0])
assert VID['n'] == 21 and VID['pts'] == 9, VID
print('yerleşik savunma:', VID)

# ---------- ING oyuncuları ----------
INGN = {1: 'Eren DÖNER', 3: 'Ertuğrul HACIBEBEKOĞLU', 7: 'Lütfi Çağlar BİLİR', 8: 'Gökalp ASLAN', 10: 'Yılmaz KILIÇARSLAN', 11: 'Ercument ERGUN',
        46: 'Gökhan KANAT', 77: 'Ertan KARSAN', 96: 'Sadık UÇKUN', 99: 'Kerim NERGİZ'}
IP = {int(k): v for k, v in S['players'].items()}
ROLE = {11: ('Kaptan · merkez oyuncu', 'crit'), 10: ('Hacimli şutör', 'warn'), 8: ('Top taşıyıcı', 'warn'), 46: ('Boyada bitirici', ''), 7: ('Düşük kullanım', ''),
        77: ('Yedek · hücum', ''), 3: ('Yedek oyun kurucu', 'good'), 1: ('Yedek · orta mesafe', ''), 96: ('Yedek', ''), 99: ('Yedek', '')}
PLAN = {
 11: 'Her şutta <b>önce ERGUN kutulanır</b>; ribaundçumuz (MAY ya da KIŞLA) onun üzerinde. Topu aldığında ikili sıkıştırma yok: yüzüne kapan, pas yoluna el koy. 3 kötü pası var, aceleye getirilince hata yapıyor.',
 10: 'Üçlükte <b>el havada, kontrollü kapan</b>, faul yok. Şut atmasından korkma (17 denemede 3 isabet); asıl tehlike ona ilk adımı verip faul yapmak.',
 8: '<b>Top üzerinde baskı</b>, ama sıçrayıp geçilmeden. Yan pası (bir kanattan ötekine) zorlaştır. 4 kaybının 2’si top sürerken.',
 46: 'Hücumda nadiren topa dokunuyor (kullanım %2). <b>Üzerindeki oyuncu yardıma gelebilir</b>, şut kalkınca kutulama görevine döner.',
 7: '21 dakikada 3 şut, 0 sayı. <b>Üzerinden yardıma gel</b>, boyayı kapat; topla buluşursa pas yoluna el.',
 77: '16 dakikada 3 kayıp (2 kötü pas, 1 geri saha). <b>Topu alınca hemen baskı</b>; kenar çizgisine sıkıştır.',
 3: '16 dakikada 3 asist, 0 kayıp: yedeklerin en temiz pasörü. O sahadayken pas yolu kumarı yok, <b>topu yavaşlat</b>.',
 1: 'Şutlarının tamamı orta mesafe (7’de 1). <b>Şutu ver</b>, potaya sürüşü kapat.',
 96: '12 dakikada 2 şut, 2 kayıp. Topla buluşunca baskı.',
 99: 'Az süre aldı (7 dk), şut denemedi. Ribaundda kutula.'}
def zl(z): return f"Boya {z['paint'][0]}/{z['paint'][1]} · Orta {z['mid'][0]}/{z['mid'][1]} · Üç {z['3'][0]}/{z['3'][1]}"
def ing_card(no):
    p = IP[no]; r, cls = ROLE[no]
    st = ''.join(f'<div><b>{v}</b><small>{k}</small></div>' for k, v in (('Dakika', n1(p['min'])), ('Sayı', p['pts']), ('Şut', f"{p['fgm']}/{p['fga']}"), ('Ribaund', p['oreb'] + p['dreb'])))
    ex = f"Asist {p['ast']} · Kayıp {p['to']} · Faul {p['pf']} · Kullanım %{p['usage']:.0f}"
    return (f'<article class="pcard"><div class="top"><span class="no ing">{no}</span><div><div class="nm">{esc(INGN[no])}{" (K)" if p["captain"] else ""}</div>'
            f'<div class="role">{"İlk beş · " if p["starter"] else ""}{r}</div></div></div><div class="stats">{st}</div>'
            f'<p class="zl">{zl(p["zones"])}<br>{ex}</p><p class="plan">{PLAN[no]}</p></article>')
ing_order = sorted(IP, key=lambda n: -IP[n]['min'])

# ---------- bizim kadro ----------
CUM = {p['no']: p for p in O['cum']}
OURROLE = {
 7: ('Birinci skor seçeneği', 'İki maçta 40 sayı, 2’likte %54. Takımın en verimli hacimli skorcusu. Ama 13 top kaybı: <b>sürüşün ikinci adımında karar</b> (bitir ya da çıkar), kalabalığa üçüncü adım yok.'),
 6: ('Oyun kurucu · temponun sahibi', 'Savunma ribaundundan sonra <b>topu ilk o ister ve hemen ileri</b> taşır. 2 maçta 0 faul: top üzerinde baskıyı o yapar. Şutta sabır (2’likte 9’da 1).'),
 2: ('Uzun forvet · kapanış oyuncusu', 'Serbest atışta 5’te 4. <b>Bölgeye karşı serbest atış çizgisinde (orta direk)</b> topu alır: şut, potaya dalan uzuna pas ya da sürüş. Son dakikalarda sahada.'),
 17: ('Ribaund makinesi', '10 dakikada 6,2 ribaund, takımın en iyisi; 2 maçta 6 hücum ribaundu ve 4 top çalma. Ama 10 dakikada 2,2 faul: <b>25 dakikada 5 faul riski</b>. İlk yarıda 10 dakika ile sınırlı.'),
 48: ('Pivot · savunma ribaundu', '2 maçta 15 ribaund. <b>ERGUN’u kutulamak birinci görev.</b> Hücumda perde ve bölgenin arkasında (dip çizgi) hücum ribaunduna dalış; şut yalnızca pota dibinden.'),
 13: ('Verimli rol oyuncusu · acil 4 numara', '2’likte 4’te 3, 27 dakikada 1 kayıp, 0 faul. Hızlı hücumda kanat koşusu, zayıf tarafta hücum ribaundu. <b>Uzunlardan biri faul sorununa girerse 4 numara.</b>'),
 8: ('İkinci top taşıyıcı', 'Tek maçta 16 dakika, 7 şutta isabet yok (üçlük 0/5). Görevi <b>topu güvenle taşımak ve top üzerinde baskı</b>; şutu yalnızca boş ve ayağı yerdeyken alır.'),
 4: ('Yedek guard', 'Bu sezon resmi istatistikte süre almadı; elimizde ölçü yok. <b>Yanında KÖPRÜLÜ ya da İPEK olan bloklarda</b> top baskısı ve temiz pas.')}
def our_card(no):
    r = ROSTER[no]; c = CUM[no]; role, txt = OURROLE[no]
    if c['MIN']:
        st = ''.join(f'<div><b>{v}</b><small>{k}</small></div>' for k, v in (('Dakika', n1(c['MIN'])), ('Sayı', c['PTS']), ('Ribaund', c['REB']), ('Kayıp', c['TOV'])))
        ex = f"{c['G']} maçın toplamı · Asist {c['AST']} · Faul {c['PF']} · Sayı/şut {n1(c['pps']) if c['pps'] else '–'}"
    else:
        st = '<div><b>–</b><small>Dakika</small></div><div><b>–</b><small>Sayı</small></div><div><b>–</b><small>Ribaund</small></div><div><b>–</b><small>Kayıp</small></div>'
        ex = 'Bu sezon süre yok'
    return (f'<article class="pcard"><div class="top"><span class="no">{no}</span><div><div class="nm">{esc(r["name"])}</div><div class="role">{r["pos"]} · {r["h"]} cm · {role}</div></div></div>'
            f'<div class="stats">{st}</div><p class="zl">{ex}</p><p class="plan">{txt}</p></article>')
avail = [a['no'] for a in AV['available']]; assert sorted(avail) == sorted(O['avail'])
out_chips = ''.join(f'<span class="chip2 out"><b>#{a["no"]} {esc(ROSTER[a["no"]]["name"])}</b> · {a["reason"]}</span>' for a in AV['out'])

# ---------- rotasyon planı (5 dakikalık 8 blok) ----------
BL = [('1Ç · 10:00–5:00', [6, 7, 13, 2, 48], 'İlk beş: tempo ve savunma ribaundu'),
      ('1Ç · 5:00–0:00', [8, 7, 13, 17, 48], 'MAY girer; KÖPRÜLÜ dinlenir'),
      ('2Ç · 10:00–5:00', [6, 4, 13, 2, 17], 'İPEK dinlenir · ERGUN’un kenarda olduğu dilim'),
      ('2Ç · 5:00–0:00', [6, 7, 4, 2, 48], 'Devreye kadar skorcu sahada'),
      ('3Ç · 10:00–5:00', [6, 7, 13, 2, 48], 'İlk beş: iki maçta da 3. çeyreği 11 farkla kaybettik'),
      ('3Ç · 5:00–0:00', [6, 8, 13, 48, 17], 'İPEK ve AKTAŞ dinlenir · gerekirse bölge'),
      ('4Ç · 10:00–5:00', [7, 8, 4, 2, 17], 'KÖPRÜLÜ dinlenir'),
      ('4Ç · 5:00–0:00', [6, 7, 8, 2, 17], 'Kapanış beşlisi (önde ve ribaund gerekirse ŞAHİN yerine TÜRK)')]
GUARDS, BIGS = {6, 8, 4}, {2, 17, 48}
for lab, five, _ in BL: assert len(set(five)) == 5 and set(five) & GUARDS and len(set(five) & BIGS) == 2, lab
MINS = {no: 5 * sum(no in f for _, f, _ in BL) for no in avail}; assert sum(MINS.values()) == 200
assert MINS == {6: 30, 8: 20, 2: 30, 17: 25, 48: 25, 7: 30, 4: 15, 13: 25}, MINS
for no in (6, 7, 2):  # en çok oynayanlar her yarıda en az bir blok dinlenir
    assert any(no not in BL[k][1] for k in range(4)) and any(no not in BL[k][1] for k in range(4, 8)), no
order = [6, 8, 4, 7, 13, 2, 17, 48]
short = lambda no: ROSTER[no]['name'].split()[-1]
gantt = ''.join(f'<div class="g-row"><span class="g-lab">{no} {short(no)}</span><span class="g-track">' +
                ''.join(f'<i class="{"big" if no in BIGS else ""}" style="left:{k * 12.5}%;width:12.5%"></i>' for k, (_, f, _) in enumerate(BL) if no in f) +
                f'</span><span class="g-min">{MINS[no]}</span></div>' for no in order)
gantt = (f'<div class="gantt" style="position:relative">{gantt}<div class="g-row"><span></span><div class="g-ticks"><i><span class="lg">1. çeyrek</span><span class="sh">1Ç</span></i><i><span class="lg">2. çeyrek</span><span class="sh">2Ç</span></i><i><span class="lg">3. çeyrek</span><span class="sh">3Ç</span></i><i><span class="lg">4. çeyrek</span><span class="sh">4Ç</span></i></div><span></span></div>'
         '<div class="g-over">' + ''.join(f'<span class="g-q" style="left:{q * 25}%"></span>' for q in (1, 2, 3)) + '</div></div>')
blocks = ''.join(f'<div class="blk"><span class="bh">B{k + 1} · {lab}</span><span class="bf">{" · ".join(short(n) for n in f)}</span><span class="bw">{why}</span></div>' for k, (lab, f, why) in enumerate(BL))

# ---------- tablolar ----------
def tbl(head, rows, cls='', cap=''):
    return (f'<div class="tbl-wrap"><table class="{cls}"><thead><tr>' + ''.join(f'<th class="{"l" if i == 0 else ""}">{h}</th>' for i, h in enumerate(head)) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td class="{"l" if i == 0 else ""}" data-label="{head[i]}">{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows)
            + '</tbody></table></div>' + (f'<p class="cap">{cap}</p>' if cap else ''))
ff_rows = lambda a, b: [
    ['10 hücumda sayı', p10(a['ppp']), p10(b['ppp'])], ['Şut isabeti (üçlük 1,5 sayılır)', pc(a['efg']), pc(b['efg'])],
    ['10 hücumda top kaybı', n1(10 * a['tov']), n1(10 * b['tov'])], ['Hücum ribaundu oranı', pc(a['orb']), pc(b['orb'])],
    ['Serbest atış / şut', f"{a['ftr']:.2f}".replace('.', ','), f"{b['ftr']:.2f}".replace('.', ',')], ['Şutların üçlük payı', pc(a['3par']), pc(b['3par'])]]
t_game = tbl(['Ölçü', 'ING', 'Baro'], [['Sayı · hücum', f"{ING['pts']} · {ING['poss']}", f"{BvI['pts']} · {BvI['poss']}"]] + ff_rows(ING, BvI) +
             [['Hızlı hücum sayısı', FIBA['ING']['fb'], FIBA['BAR']['fb']], ['İkinci şans sayısı', FIBA['ING']['sc'], FIBA['BAR']['sc']],
              ['Top kaybından sayı', FIBA['ING']['fto'], FIBA['BAR']['fto']], ['Boyalı alan sayısı', FIBA['ING']['paint'], FIBA['BAR']['paint']], ['Faul', FIBA['ING']['pf'], FIBA['BAR']['pf']]],
             cap='Hücum sayısı olay kaydından sayıldı (rakip savunma ribaundu, top kaybı ya da son serbest atışla biten her top bir hücum). Alt satırlar FIBA istatistik sayfasından.')
def zrow(t):
    z = T[t]['zones']; tot = sum(z[k]['fga'] for k in z)
    return [('ING' if t == 'ING' else 'Baro'), f"{z['paint']['fgm']}/{z['paint']['fga']} ({pc(z['paint']['fgm'] / z['paint']['fga'])})", f"{z['mid']['fgm']}/{z['mid']['fga']} ({pc(z['mid']['fgm'] / z['mid']['fga'])})",
            f"{z['3']['fgm']}/{z['3']['fga']} ({pc(z['3']['fgm'] / z['3']['fga'])})", f"{pc(z['mid']['fga'] / tot)}"]
t_zone = tbl(['Takım', 'Boyalı alan', 'Orta mesafe 2’lik', 'Üçlük', 'Orta mesafe payı'], [zrow('ING'), zrow('BAR')], cls='tstack',
             cap='Bölge, olay kaydındaki şut türü ve “boyalı alan” işaretinden çıkarıldı. ING’nin 65 şutunun 58’i sıçrayarak şut; turnike yalnızca 5.')
def srow(t, st, lab):
    d = PS[t]['start_' + st]; return [lab, d['n'], d['pts'], p10(d['pts'] / d['n']) if d['n'] else '–', d['quick']]
t_start = tbl(['Hücum nasıl başladı', 'Hücum', 'Sayı', '10 hücumda', 'İlk 8 sn’de sayı'],
              [srow('BAR', 'dreb', 'Baro · ING şutu kaçınca (savunma ribaundu)'), srow('BAR', 'to', 'Baro · ING top kaybından sonra'), srow('BAR', 'make', 'Baro · ING sayısından sonra (ING savunması yerleşik)'),
               srow('ING', 'dreb', 'ING · savunma ribaundundan sonra'), srow('ING', 'to', 'ING · Baro top kaybından sonra'), srow('ING', 'make', 'ING · Baro sayısından sonra')], cls='tstack',
              cap='“İlk 8 sn’de sayı”: topu kazandıktan sonraki 8 saniye içinde sayıyla biten hücum sayısı. Baro’nun maçın ilk hücumu tabloda yok.')
q = PS['ING']['by_q']; qb = PS['BAR']['by_q']
t_q = tbl(['Çeyrek', 'ING sayı', 'ING hücum', 'Baro sayı', 'Çeyrek skoru'], [[f'{k}. çeyrek', q[str(k)]['pts'], q[str(k)]['poss'], qb[str(k)]['pts'], f"{q[str(k)]['pts']}–{qb[str(k)]['pts']}"] for k in (1, 2, 3, 4)])
common = tbl(['Baro’ya karşı', 'Bilkent Cyberpark (15 Kas)', 'ING (6 Ara)'],
             [['Skor', f"{US['pts']}–{BvU['pts']}", f"{ING['pts']}–{BvI['pts']}"],
              ['<b>Hücumumuz:</b> 10 hücumda sayı', p10(US['ppp']), p10(ING['ppp'])], ['Şut isabeti', pc(US['efg']), pc(ING['efg'])], ['10 hücumda top kaybı', n1(10 * US['tov']), n1(10 * ING['tov'])],
              ['Hücum ribaundu oranı', pc(US['orb']), pc(ING['orb'])],
              ['<b>Savunmamız:</b> Baro 10 hücumda', p10(BvU['ppp']), p10(BvI['ppp'])], ['Baro şut isabeti', pc(BvU['efg']), pc(BvI['efg'])], ['Baro hücum ribaundu oranı', pc(BvU['orb']), pc(BvI['orb'])],
              ['Baro 10 hücumda top kaybı', n1(10 * BvU['tov']), n1(10 * BvI['tov'])], ['Baro serbest atış / şut', f"{BvU['ftr']:.2f}".replace('.', ','), f"{BvI['ftr']:.2f}".replace('.', ',')]],
             cap='Aynı ölçüler, aynı hesap: iki maçın resmi istatistiği ve olay kaydından. Takım ribaundu ve takım kaybı dahil.')
bp = [p for p in C['bar_players'] if p['us'] or p['ing']]
fmt = lambda x: f"{x['pts']} sayı · {x['reb']} rib · {x['fg']}" if x else '<span class="muted">oynamadı</span>'
t_bar = tbl(['Baro oyuncusu', 'Bize karşı', 'ING’ye karşı'], [[esc(p['name']), fmt(p['us']), fmt(p['ing'])] for p in bp], cls='tstack')
assert [p['name'] for p in bp][:2] == ['Görkem Berk BAHADIR', 'Doğa Can AYDAŞ']

# ---------- metin ----------
thesis = (f'ING, Baro’ya karşı 74 hücumda {ING["pts"]} sayı attı: 10 hücumda {p10(ING["ppp"])}. Hücumu zayıf, ama 37 sayılık farkın asıl kaynağı '
          f'savunmadaki geri dönüş ve ribaund: Baro’nun {BvI["pts"]} sayısının {FIBA["BAR"]["fb"]}’i hızlı hücumdan, {FIBA["BAR"]["sc"]}’i ikinci şanstan geldi. '
          f'Yerleşik <b>2-3 bölge savunmasında</b> ise ING iyi: Baro, ING’nin sayısından sonra başlayan 21 hücumda yalnızca 9 sayı buldu. '
          '<b>Plan: topu kaptırma, ribaundu al, bölge kurulmadan koş; bölge kurulduysa orta direkten aç ve hücum ribaunduna dal.</b> 8 kişiyiz; dakikalar önceden bloklara bölündü.')
kpis = ''.join(f'<div class="kpi"><span class="k">{k}</span><span class="v">{v}</span><span class="d">{d}</span></div>' for k, v, d in (
    ('Top kaybı', '≤ 14', f'Son iki maçımız: {M1["to"]} ve {M2["to"]}. ING tüm maçta {FIBA["ING"]["stl"]} top çaldı.'),
    ('Hücum ribaundu', '≥ 15', f'Bölge kutulamıyor: Baro {FIBA["BAR"]["oreb"]} aldı. Bizim son iki maç: {M1["oreb"]} ve {M2["oreb"]}.'),
    ('Hızlı hücum sayısı', '≥ 12', f'Baro ING’ye {FIBA["BAR"]["fb"]} attı. Bölge kurulmadan bitir.'),
    ('Çeyrekte takım faulü', '≤ 4', '8 kişiyiz: faul hem oyuncu hem serbest atış kaybı.')))
gloss = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in (
    ('10 hücumda sayı', 'Takımın her 10 topa sahip oluşunda ortalama kaç sayı attığı. 10’un üstü iyi hücum, 7’nin altı zayıf.'),
    ('Hücum', 'Topun bir takımda kaldığı süre. Rakip savunma ribaundu alınca, top kaybedilince ya da sayı olunca biter; hücum ribaundu hücumu uzatır.'),
    ('Şut isabeti', 'Üçlük isabeti 1,5 isabet sayılarak hesaplanan isabet yüzdesi. Üçlük ile ikiliği aynı terazide tartar.'),
    ('Hücum ribaundu oranı', 'Kendi kaçan şutlarımızın yüzde kaçını geri aldığımız.'),
    ('2-3 bölge', 'İki savunmacı önde (serbest atış çizgisinin iki yanı), üçü arkada (pota altı ve iki dip köşe). Herkes bir bölgeyi korur, adam takip etmez.'),
    ('Orta direk', 'Serbest atış çizgisi çevresi. 2-3 bölgenin ortasındaki boşluk; top buraya girince bölge daralır.'),
    ('Blok', 'Rotasyon planında 5 dakikalık zaman dilimi: her çeyrek iki blok, maç 8 blok.'),
    ('Kullanım payı', 'Oyuncu sahadayken takım hücumlarının yüzde kaçının onun şutu, serbest atışı ya da top kaybıyla bittiği.')))
keys = ''.join(f'<article class="key"><span class="n">{n}</span><h3>{h}</h3><p>{p}</p></article>' for n, h, p in (
    ('1 · Top', 'Kayıpları yarıya indir',
     f'Baro’ya {M1["to"]}, Roketsan’a {M2["to"]} top kaybı yaptık (10 hücumda {n1(10 * M1["tov"])} ve {n1(10 * M2["tov"])}). ING baskı yapan bir takım değil: tüm maçta {FIBA["ING"]["stl"]} top çaldı, bölgede bekliyor. Yani bu maçtaki kayıplarımızın çoğu kendi hatamız olacak. Hedef en fazla 14.'),
    ('2 · Geçiş', 'Ribaundu al, bölge kurulmadan koş',
     f'Baro, ING’nin kaçan şutundan sonra başlayan {PS["BAR"]["start_dreb"]["n"]} hücumda {PS["BAR"]["start_dreb"]["pts"]} sayı, top kaybından sonra {PS["BAR"]["start_to"]["n"]} hücumda {PS["BAR"]["start_to"]["pts"]} sayı buldu. ING sayısından sonra, bölge kurulunca: 21 hücumda 9. Sayımızın büyük kısmını ilk 8 saniyede bulmalıyız.'),
    ('3 · Ribaund', 'Bölgenin arkasına dal',
     f'ING bölge kurduğunda Baro {VID["n"]} hücumun {sfx(VID["oreb_poss"], "possloc")} hücum ribaundu aldı ({VID["oreb_n"]} ribaund); bu hücumlardaki {VID["pts"]} sayının {sfx(VID["pts_after_oreb"], "poss")} ribauddan sonra geldi. Maç geneli: Baro {FIBA["BAR"]["oreb"]} hücum ribaundu, {FIBA["BAR"]["sc"]} ikinci şans sayısı. Şut kalkınca iki uzun ve zayıf taraf kanat potaya.'),
    ('4 · Savunma', 'Boyayı kapat, orta mesafeyi ver',
     f'ING şutlarının {T["ING"]["shot_types"]["jump shot"]}/{T["ING"]["fga"]}’i sıçrayarak şut; orta mesafe 2’likte {T["ING"]["zones"]["mid"]["fgm"]}/{T["ING"]["zones"]["mid"]["fga"]}, üçlükte {T["ING"]["zones"]["3"]["fgm"]}/{T["ING"]["zones"]["3"]["fga"]}. Boyada ise {T["ING"]["zones"]["paint"]["fgm"]}/{T["ING"]["zones"]["paint"]["fga"]}. Potaya sürüşü kes, şutu faulsüz karşıla, ERGUN’u kutula.')))
def clip(src, poster, dur, cap):
    return (f'<div class="panel"><figure class="vclip"><video src="clips/{src}" poster="clips/{poster}" preload="none" playsinline controls></video>'
            f'<button class="vplay" type="button" aria-label="Videoyu oynat"></button><span class="vbadge">Video · {dur} sn</span></figure><p class="cap">{cap}</p></div>')
clips = ('<div class="grid2">' +
         clip('r1.mp4', 'r1.jpg', 28, '<b>1. çeyrek, 1:56 → 1:33 (4–23).</b> ING (kırmızı) 2-3 bölgede; Baro topu dışarıda dolaştırıyor, şut kaçıyor ama iki hücum ribaunduyla hücum 3 kez uzuyor.') +
         clip('r2.mp4', 'r2.jpg', 18, '<b>4. çeyrek, 2:14 → 2:00 (39–76 → 39–78).</b> Bölgeye karşı dış şut kaçıyor, arkadan gelen Baro oyuncusu (#72 İSEN) hücum ribaundunu alıp sayıya çeviriyor.') + '</div>')
ERG = IP[11]
OFF = [('Bölge kurulmadan bitir', f'Savunma ribaundunda topu KÖPRÜLÜ’ye çıkar; İPEK ve TÜRK kanatlardan koşar, ikinci uzun potaya. ING savunma ribaundundan sonra koşmuyor ({PS["ING"]["start_dreb"]["n"]} hücumda ilk 8 saniyede {PS["ING"]["start_dreb"]["quick"]} sayı, tüm maçta {FIBA["ING"]["fb"]} hızlı hücum sayısı) ama kendisi geri dönmekte yavaş.'),
       ('Bölgeye karşı: orta direk', 'Bölge kurulduysa top 1-2 pasla serbest atış çizgisine (AKTAŞ ya da TÜRK). Oradan üç seçenek: boşsa şut, dip çizgiden potaya dalan uzuna (KIŞLA/MAY) pas, ya da kısa köşeye pas. Uzun çapraz pas yok: bölgenin üstünden atılan pas kayıp demek.'),
       ('Boşluğa sür, ikisini çek', 'İPEK iki ön savunmacının arasındaki boşluğa sürer; ikisi de ona gelince kısa pas. Üçlüğe yüklenme: iki maçta 44 üçlükte 11 isabet (%25). Üçlük ancak paslı ve ayak yerdeyken.'),
       ('Üç kişi ribaunda', f'Şut kalkınca iki uzun ve zayıf taraf kanat potaya, top taşıyıcı ve bir kanat geri. Bölge kutulamıyor; ING de koşmadığı için geride iki kişi yeterli. Hedef en az 15 hücum ribaundu.'),
       ('Temastan düdük bekleme', f'ING tüm maçta {FIBA["ING"]["pf"]} faul yaptı; Baro 9 serbest atış kullandı. Serbest atış gelmeyecek: bitirişe odaklan. Gelirse çizgide AKTAŞ (5’te 4) ve İPEK (8’de 6).')]
DEF = [('Boyayı kapat', 'Yardım savunması boyanın önünde. KANAT ve BİLİR (Baro maçında ikisi toplam 5 şut) üzerindeki savunmacılar yardıma gelebilir.'),
       ('Orta mesafeyi ver, faul yapma', f'Karşılamada el havada, zıplamadan, yan adımla. ING orta mesafeden {T["ING"]["zones"]["mid"]["fgm"]}/{T["ING"]["zones"]["mid"]["fga"]}; serbest atışa yalnızca 5 kez gitti. Faul, onlara verebileceğimiz en kolay sayı.'),
       ('ERGUN’u kutula', f'Kaptan: {ERG["pts"]} sayı, {ERG["oreb"] + ERG["dreb"]} ribaund ({ERG["oreb"]} hücum), hücumların %{ERG["usage"]:.0f}’i onda bitiyor. Şut kalkınca ilk temas ona. 1. ve 3. çeyreği baştan sona oynadı; 2. çeyrekte yaklaşık 6 dakika kenardaydı.'),
       ('Pas yollarına el, kumar yok', f'ING’nin {FIBA["ING"]["to"]} kaybının {T["ING"]["to_types"]["bad pass"]}’i kötü pas, {T["ING"]["live_to"]}’si top çalınarak. Kanat pasına el uzat, top üzerinde baskı ASLAN’a. Ama arkaya atlayıp faul yok: 8 kişiyiz.'),
       ('Savunma tipi', 'Başlangıçta adam adama, top baskılı: ING Baro maçında ilk 5 dakikada 2 sayı attı, yavaş başlangıcı cezalandıralım. Bacaklar ağırlaşınca (B6, B7) ya da uzunlar faul sorununa girince 2-3 bölge: ING’nin şut profili bölgeyi cezalandıramaz (üçlük %20), bize enerji kazandırır. Bölgede kutulama sorumluluğu: her şutta en yakın adama temas.')]
lst = lambda L: ''.join(f'<div class="rec"><span class="pri">{k + 1}</span><div><h3>{a}</h3><p>{b}</p></div></div>' for k, (a, b) in enumerate(L))
SCEN = [
 ('İlk 5 dakikada 8+ öndeysek', 'Plan bozulmaz', ['B2 rotasyonu aynen uygulanır; kimse “sıcak” diye fazla tutulmaz.', 'ING koçu erken mola alıyor (Baro maçında 0–7’de, 1:06’da). Moladan sonraki ilk savunma için bölge/adam kararı molada verilir.', 'Fark 15 olana kadar tempo düşmez.']),
 ('3. çeyrekte fark 15+', 'Rahatlama riski', ['İPEK, KÖPRÜLÜ, AKTAŞ 25 dakikada kalır; EKEMEN ve ŞAHİN’e süre.', '2-3 bölgeye geç, faul yok.', 'ING Baro’ya 4. çeyreği 22–15 kazandı: maç bittiğinde bile sayı buluyorlar. Hedefleri (top kaybı, faul) son düdüğe kadar say.']),
 ('Devre ±5', 'Maç 3. çeyrekte kopar', ['3. çeyreğe ilk beşle (B5) başla. İki maçta da 3. çeyreği 11 farkla kaybettik (Baro 16–27, Roketsan 14–25).', 'İlk 3 dakika her sayıdan sonra top taşıyıcıya baskı. ING Baro’ya karşı 3. çeyrekte 20 hücumda 5 sayı attı.', 'Son 5 dakika kapanış beşlisi; set hücum İPEK’in sürüşü ve AKTAŞ’ın orta direği.']),
 ('Devrede 8+ geride', 'Yerleşik hücumla kapanmaz', ['ING’nin bölgesi kurulunca sayı zor (Baro 21 hücumda 9). Fark tempo ve ribaundla kapanır.', 'Her savunma ribaundunda koş; sayıdan sonra 2-3 dakikalık dilimlerde 3/4 saha baskı.', 'Hücum ribaunduna üç kişi. Üçlük yarışına girme (bizde %25).']),
 ('Bir uzun devreden önce 3 faul', 'TÜRK 4 numaraya', ['Faulü olan uzun 3. çeyreğe kadar kenarda. TÜRK (190, 0 faul) 4 numara oynar.', '2-3 bölgeye geç: uzun, adam takibinde faul yapmaz.', 'Kalan iki uzun 30 dakikaya çıkabilir; mola dinlenme için kullanılır.']),
 ('ERGUN ya da ASLAN ısınırsa', '3 isabet üst üste', ['Bölgedeysek adam adamaya dön, ısınan oyuncuya en iyi savunmacı, topu almasını zorlaştır.', 'KILIÇARSLAN, DÖNER gibi düşük isabetlilere şut alanı bırak.', 'Mola harcamadan değişiklikle düzelt; molayı seri için sakla.']),
 ('Yorgunluk (3. çeyrek ortası)', 'Bacaklar gidince kayıp artar', ['B6/B7’de 2-3 bölge; hücumda sabır, ilk 8 saniye yoksa set hücum.', 'Serbest atışlarda ve ölü toplarda planlı değişiklik.', 'Dinlenme molası 3. çeyrek ~4:00 ya da 4. çeyrek ~5:00.']),
 ('Son 2 dakika, fark ≤ 4', 'Sahada en güvenilir eller', ['Sahada AKTAŞ ve İPEK (serbest atış), KÖPRÜLÜ (top), MAY (ribaund) + TÜRK ya da ŞAHİN.', 'Öndeysek: faul yok, üçlüğü kapat, ribaundu kutula; top AKTAŞ/İPEK’te kalsın.', 'Gerideysek: hızlı iki sayı, faulle saat durdurma yalnızca son 1 dakikada ve iki hücumdan fazla fark varsa. ING’nin serbest atış verisi yok denecek kadar az (5’te 3).'])]
scen = ''.join(f'<article class="sc"><span class="if">Eğer · {a}</span><h3>{b}</h3><ul>' + ''.join(f'<li>{x}</li>' for x in L) + '</ul></article>' for a, b, L in SCEN)
FOUL = tbl(['Durum', 'Kural'], [
    ['1. çeyrekte 2. faul', 'Oyuncu bloğun sonunda çıkar; devreye kadar en fazla bir blok daha.'],
    ['Devreden önce 3. faul', '3. çeyreğe kadar kenarda.'],
    ['4. faul', 'B8’e (son 5 dakika) kadar kenarda. Uzunsa TÜRK 4 numaraya geçer.'],
    ['Takım faulü çeyrekte 4', 'Sonraki her faul 2 serbest atış: eller geri, 2-3 bölge.'],
    ['MAY', 'İki maçta 10 dakikada 2,2 faul. İlk yarı planı 10 dakika (B2, B3); 2. yarıda B6’dan sona kadar sahada.']], cls='tstack txt')
CONT = tbl(['Kim düşerse', 'Ne yaparız'], [
    ['Bir uzun (KIŞLA, AKTAŞ, MAY)', 'Kalan iki uzun 30–32 dakika, TÜRK 4 numarada. Enerji için daha çok 2-3 bölge.'],
    ['İPEK', 'Sayı yükü AKTAŞ (orta direk, boya) ve KÖPRÜLÜ’de. TÜRK kanatta daha çok; set hücum, sabır.'],
    ['Bir guard (KÖPRÜLÜ, ŞAHİN, EKEMEN)', 'Kalan iki guard 30+ dakika; İPEK ikinci top taşıyıcı.']], cls='tstack txt')
KPI = tbl(['Ölçü', 'Hedef', 'Neden', 'Baro maçı', 'Roketsan maçı'], [
    ['Top kaybı', '≤ 14', f'ING {FIBA["ING"]["stl"]} top çaldı', M1['to'], M2['to']],
    ['Hücum ribaundu', '≥ 15', f'Baro ING’ye {FIBA["BAR"]["oreb"]} aldı', M1['oreb'], M2['oreb']],
    ['Hızlı hücum sayısı', '≥ 12', f'Baro ING’ye {FIBA["BAR"]["fb"]} attı', '–', '–'],
    ['Rakibe hücum ribaundu', '≤ 9', 'ING 11 aldı, ERGUN 4', M1o['oreb'], M2o['oreb']],
    ['Takım faulü', '≤ 16 (çeyrekte ≤ 4)', 'ING faulden sayı bulmuyor, biz 8 kişiyiz', '–', '–'],
    ['10 hücumda sayımız', '≥ 8,5', f'Baro ING’ye {p10(BvI["ppp"])}', p10(M1['ppp']), p10(M2['ppp'])],
    ['Rakibe 10 hücumda', '≤ 7,0', f'ING Baro’ya {p10(ING["ppp"])}', p10(M1o['ppp']), p10(M2o['ppp'])]], cls='tstack',
    cap='Çeyrek aralarında kenardan sayılabilecek ölçüler seçildi. Hızlı hücum ve faul önceki maçlarımızın resmi sayfasında ayrı verilmediği için boş.')
check = ''.join(f'<li>{x}</li>' for x in (
    'Takım faulü bu çeyrekte kaç? 4’e geldiysek eller geri.', 'Uzunların faulü (KIŞLA, AKTAŞ, MAY): kural tablosuna göre kim çıkıyor?',
    'Top kaybı bu çeyrekte 4’ü geçti mi? Geçtiyse sonraki çeyrekte uzun pas yasak, iki guard sahada.', 'Hücum ribaundu: üç kişi potaya gidiyor mu?',
    'ERGUN kaç ribaund aldı? 2’yi geçtiyse kutulama ataması değişir.', 'Kim yoruldu? Sıradaki blok değişikliği ilk ölü topta.'))
TOUT = [('Rakip 8–0 seri', 'Mola. Baro ING’ye 5 kez 9–15 sayılık seri yaptı; ING bunları durduramadı. Biz 8–0’da keselim.'),
        ('Dinlenme', '3. çeyrek ~4:00 ya da 4. çeyrek ~5:00. Ölü topta değişiklik yetmiyorsa mola bacak kazandırır.'),
        ('Son 2 dakika', 'FIBA: 2. yarıda 3 mola, son 2 dakikada en fazla 2. En az bir molayı son 2 dakikaya sakla.'),
        ('ING’nin molası', 'ING koçu seriye hızlı tepki veriyor (1. çeyrekte 0–7 ve 2–23’te mola). Her ING molasında bizim için de bir set kararı: bölge mi adam mı, ilk hücum kimde.')]
VALID = tbl(['Kontrol', 'Sonuç'], [
    ['Olay kaydından hesaplanan oyuncu istatistikleri = FIBA kutu skoru', '<span class="ok">Birebir</span> (her iki takım, tüm oyuncular)'],
    ['Olay kaydından son skor', f'<span class="ok">{ING["pts"]}–{BvI["pts"]}</span>'],
    ['Sahadayken artı/eksi = resmi değer', '<span class="ok">Birebir</span>'],
    ['Oyuncu dakikaları toplamı', '<span class="ok">200 dakika</span> (her takım)'],
    ['Takım ribaundu ve kayıp (FIBA toplam satırı)', f'<span class="ok">ING {FIBA["ING"]["oreb"]}/{FIBA["ING"]["dreb"]}, Baro {FIBA["BAR"]["oreb"]}/{FIBA["BAR"]["dreb"]}</span>'],
    ['Video karelerinde tabela skoru ve saati = olay kaydı', '<span class="ok">Her incelenen karede</span>'],
    ['Forma renkleri', 'Serbest atış karesinde kırmızı #8 ve #11 görüldü; Baro’da 8 numara yok → ING kırmızı']], cls='tstack txt')

nav = ''.join(f'<a href="#{a}">{b}</a>' for a, b in (('ozet', 'Özet'), ('anahtar', 'Anahtarlar'), ('ing', 'ING'), ('oyuncular', 'Oyuncular'), ('ortak', 'Ortak rakip'), ('kadro', 'Kadromuz'),
                                                      ('rotasyon', 'Dakika planı'), ('plan', 'Oyun planı'), ('senaryo', 'Senaryolar'), ('yonetim', 'Maç yönetimi'), ('hedef', 'Hedefler'), ('veri', 'Veri')))
sec = lambda id_, no, ttl, intro, body: f'<section class="sec" id="{id_}"><div class="wrap"><div class="sec-head"><span class="eyebrow">{no}</span><h2>{ttl}</h2>{f"<p>{intro}</p>" if intro else ""}</div>{body}</div></section>'
body = (
 f'<nav class="nav" aria-label="Bölümler"><div class="wrap"><span class="brand">Maç Analizi</span><div class="links">{nav}</div></div></nav>'
 '<header class="hero" id="ozet"><div class="wrap"><div class="meta"><span class="eyebrow">CBL Ankara 2026-27</span><span class="eyebrow">Maç önü analizi</span><span class="eyebrow">20 Aralık 2026, Pazar</span></div>'
 '<div class="scoreline"><div class="team"><span class="chip" style="background:var(--crit)"></span><span class="nm">ING</span><span class="tag">0–1 · Baro’ya 46–83 yenildi</span></div>'
 '<div><div class="score" style="font-size:clamp(44px,8vw,84px)"><span class="muted">vs</span></div></div>'
 '<div class="team r"><span class="chip" style="background:var(--bil)"></span><span class="nm">Bilkent Cyberpark</span><span class="tag">0–2 · 8 oyuncu hazır</span></div></div>'
 f'<p class="thesis">{thesis}</p><div class="kpis">{kpis}</div>'
 f'<details class="gloss"><summary>Terimler sözlüğü: raporda geçen ölçüler ne anlatıyor?</summary><dl class="gl">{gloss}</dl></details></div></header><main>'
 + sec('anahtar', '01 · Maçın anahtarları', 'Bu maç nasıl kazanılır?', 'Dört madde, dördü de ING’nin tek maçından ve bizim iki maçımızdan çıkan aynı tabloya dayanıyor.', f'<div class="keys">{keys}</div>')
 + sec('ing', '02 · Rakip profili', 'ING nasıl oynuyor?', 'Tek veri kaynağı ING’nin bu sezonki tek maçı: 6 Aralık, Ankara Barosu 83–46 ING. FIBA istatistik sayfası, olay kaydı ve 85 dakikalık yayın videosu birlikte okundu. ING bu maçta kırmızı formayla oynadı.',
       '<div class="grid2"><div class="panel"><h3>Maçın ölçüleri</h3>' + t_game + '</div><div class="panel"><h3>Hücum nasıl başladı, kaç sayı getirdi?</h3>' + t_start +
       '<div class="callout">ING’nin sorunu yerleşik savunma değil, geçiş ve ribaund. Bölge kurulduğunda Baro 10 hücumda 4,3 sayı buldu; kaçan şut ve top kaybından sonra 13–16.</div></div></div>'
       '<h3 class="rg-h" style="margin-top:26px"><span>V</span>Videodan: 2-3 bölge ve arkasındaki boşluk</h3>'
       f'<p style="margin:8px 0 14px">Baro’nun ING sayısından sonra başlayan {VID["n"]} hücumundan videoya eşlenebilen {VID["sampled"]}’sini başlangıçtan 9 ve 14 saniye sonra karelerle inceledik. Hepsinde ING yarı sahada <b>bölge savunması</b> kurdu; en net karelerde diziliş 2 önde, 3 arkada (2-3). Sayıdan sonra tam saha baskı görmedik; top taşıyıcıya üçlük çizgisinde baskı yok. Baro bu {VID["n"]} hücumda yalnızca {VID["pts"]} sayı buldu, ama {VID["oreb_poss"]} hücumda toplam {VID["oreb_n"]} hücum ribaundu aldı: bölgenin zayıf noktası kutulama.</p>'
       + clips +
       '<div class="grid2" style="margin-top:18px"><div class="panel"><h3>Şut haritası: ING orta mesafeye yerleşiyor</h3>' + t_zone + '</div><div class="panel"><h3>Çeyrek çeyrek</h3>' + t_q +
       f'<p class="cap">ING ilk 5 dakikada 2 sayı attı; 3. çeyrekte 20 hücumda 5 sayı. 4. çeyreği 22–15 kazandı ama 3. çeyrek 24–68 bitmişti. Top kayıpları: {T["ING"]["to_types"]["bad pass"]} kötü pas, {T["ING"]["to_types"]["ball handling"]} top sürme, 1 şut saati, 1 geri saha. ING 10 oyuncu, {S["subs"]["ING"]} değişiklik ve {S["n_lineups"]["ING"]} farklı beşli kullandı; ilk beş birlikte 8,7 dakikada 6–24.</p></div></div>')
 + sec('oyuncular', '03 · Oyuncu oyuncu', 'ING oyuncuları ve nasıl savunuruz', 'Dakikaya göre sıralı. Boy bilgisi yok; roller şut bölgesi, ribaund ve top kaybı türünden çıkarıldı. Maç günü kadro farklı olabilir: ısınmada numaraları kontrol edin. 47 Ramazan AYDIN ve 63 Ahmed Erdem YILDIRIM Baro maçında süre almadı.',
       '<div class="cards">' + ''.join(ing_card(n) for n in ing_order) + '</div>')
 + sec('ortak', '04 · Ortak rakip', 'Aynı rakip, iki farklı sonuç: Ankara Barosu',
       'Baro bizi 67–50, ING’yi 83–46 yendi. Aynı rakibe karşı aynı ölçüleri yan yana koyduk.',
       '<div class="grid2"><div class="panel">' + common + '</div><div class="panel"><h3>Ne anlatıyor?</h3><ul class="list">'
       f'<li><b>Hücumda fark yok.</b> Baro savunmasına karşı biz 10 hücumda {p10(US["ppp"])}, ING {p10(ING["ppp"])} sayı bulduk. İki takım da yarı sahada zorlandı.</li>'
       f'<li><b>Savunmada belirgin fark var.</b> Baro bize 10 hücumda {p10(BvU["ppp"])}, ING’ye {p10(BvI["ppp"])} attı. Fark iki yerden: Baro’nun şut isabeti ({pc(BvU["efg"])} – {pc(BvI["efg"])}) ve hücum ribaundu ({pc(BvU["orb"])} – {pc(BvI["orb"])}).</li>'
       f'<li><b>Ama Baro aynı Baro değildi.</b> Bize 10 oyuncuyla, ING’ye 8 oyuncuyla oynadı. AYDAŞ bize 19 sayı 12 ribaund, ING’ye 6 sayı; PUR bize 9 şutta 0, ING’ye 12 sayı. Tek maçlık karşılaştırmada şans payı büyük.</li>'
       '<li><b>Sonuç:</b> kâğıt üstünde maç dengeli ya da hafif bizim lehimize. Bunu sahaya taşımanın şartı, Baro maçındaki savunmayı tekrarlamak ve top kayıplarını yarıya indirmek.</li></ul>'
       '<p class="cap">Ayrıntı: <a href="../../2026-11-15-ankara-barosu/mac-sonu/">Ankara Barosu maç sonu raporu</a>.</p></div></div>'
       '<div class="panel" style="margin-top:18px"><h3>Baro oyuncuları: bize karşı, ING’ye karşı</h3>' + t_bar + '</div>')
 + sec('kadro', '05 · Kadromuz', 'Elimizdeki 8 oyuncu',
       'Rakamlar bu sezonki iki maçın toplamı (Baro ve Roketsan). Rol ve görevler bu maç için.',
       f'<div class="chips" style="margin-bottom:16px">{out_chips}</div><div class="cards">' + ''.join(our_card(n) for n in [7, 6, 2, 17, 48, 13, 8, 4]) + '</div>')
 + sec('rotasyon', '06 · Dakika planı', '8 kişiyle 200 dakika',
       'Maç 5’er dakikalık 8 bloğa bölündü. Her blokta en az bir guard ve üç uzundan (KIŞLA, AKTAŞ, MAY) ikisi var. En çok oynayan üçü (İPEK, KÖPRÜLÜ, AKTAŞ) her yarıda en az 5 dakika dinleniyor. Plan bir rehber: değişiklik çeyrek ortasındaki ilk ölü topta, faul ve yorgunlukta aşağıdaki kurallar geçerli.',
       '<div class="panel"><div class="g-leg"><span><i style="background:var(--bil)"></i>Uzun</span><span><i style="background:#93b4f5"></i>Guard ve kanat</span><span>Sağdaki sayı: planlanan dakika</span></div>' + gantt + '</div>'
       f'<div class="blocks" style="margin-top:16px">{blocks}</div>'
       '<div class="grid2" style="margin-top:18px"><div class="panel"><h3>Faul kuralları</h3>' + FOUL + '</div><div class="panel"><h3>7 kişi kalırsak</h3>' + CONT +
       '<p class="cap">ING Baro maçında yalnızca 6 faul aldı: potaya az giriyor. Bu maçta faul sorunu bizim için önceki iki maçtan daha düşük bir risk, ama 8 kişiyle tek faul sorunu bile planı değiştirir.</p></div></div>')
 + sec('plan', '07 · Oyun planı', 'Hücumda ve savunmada beş madde', '',
       '<div class="grid2"><div><h3 class="rg-h"><span>H</span>Hücum</h3><div class="recs" style="margin-top:12px">' + lst(OFF) + '</div></div><div><h3 class="rg-h"><span>S</span>Savunma</h3><div class="recs" style="margin-top:12px">' + lst(DEF) + '</div></div></div>')
 + sec('senaryo', '08 · Senaryolar', 'Maç nereye giderse', 'Her kart bir tetikleyici ve ona hazır cevap. Kararı maç içinde düşünmek yerine bugünden verelim.', f'<div class="scen">{scen}</div>')
 + sec('yonetim', '09 · Maç yönetimi', 'Molalar ve çeyrek arası', '',
       '<div class="grid2"><div class="panel"><h3>Mola ne zaman?</h3><ul class="list">' + ''.join(f'<li><b>{a}.</b> {b}</li>' for a, b in TOUT) + '</ul></div>'
       f'<div class="panel"><h3>Çeyrek arası kontrol listesi</h3><ul class="checklist">{check}</ul><p class="cap">Asistan ya da kaptan her çeyrek sonunda bu 6 soruyu 30 saniyede cevaplar.</p></div></div>')
 + sec('hedef', '10 · Hedefler', 'Maç içinde takip edilecek sayılar', '', KPI)
 + sec('veri', '11 · Veri ve sınırlar', 'Bu rapor neye dayanıyor?', '',
       '<div class="grid2"><div class="panel"><h3>Kaynaklar</h3><ul class="list"><li>ING – Ankara Barosu FIBA istatistik sayfası (19 sayfa: kutu skoru, çeyrek kutuları, şut haritası, olay kaydı).</li>'
       '<li>Aynı maçın 85 dakikalık yayın videosu: tabela saati her saniye okundu, hücumlar videoya eşlendi, 17 yerleşik savunma pozisyonu karelerle incelendi.</li>'
       '<li>Bizim iki maçımızın resmi istatistiği ve olay kaydı (Baro 15 Kasım, Roketsan 13 Aralık).</li></ul></div>'
       '<div class="panel"><h3>Sınırlar</h3><ul class="list"><li>ING’nin tek maçı var; tek maçlık örneklem. Özellikle oyuncu düzeyindeki yüzdeler (ör. 10’da 2) şansa açık.</li>'
       '<li>Baro iki maçta farklı kadroyla oynadı.</li><li>ING oyuncularının boy bilgisi yok.</li><li>Video 640×360 ve tek kamera: oyuncu numaraları her karede okunamıyor; savunma tipi diziliş şeklinden okundu.</li></ul></div></div>'
       '<div class="panel" style="margin-top:18px"><h3>Doğrulama</h3>' + VALID + '</div>')
 + '</main><footer><div class="wrap"><p>Maç önü analiz raporu · ING – Bilkent Cyberpark · 20 Aralık 2026. Bütün sayılar resmi istatistik, olay kaydı ve yayın videosundan yeniden hesaplandı.</p></div></footer>')
JS = """document.querySelectorAll('.vclip').forEach(function(f){var v=f.querySelector('video'),b=f.querySelector('.vplay');
b.addEventListener('click',function(){var p=v.play();if(p&&p.catch)p.catch(function(){});});
v.addEventListener('play',function(){f.classList.add('playing');});v.addEventListener('pause',function(){f.classList.remove('playing');});v.addEventListener('ended',function(){f.classList.remove('playing');});});"""
css = open(os.path.join(B, 'report', 'style.css'), encoding='utf-8').read() + open(os.path.join(B, 'report', 'extra.css'), encoding='utf-8').read()
html = ('<title>ING – Bilkent Cyberpark · Maç Önü Analizi</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap">\n'
        f'<style>{css}</style>\n{body}\n<script>{JS}</script>\n')
for bad in ('{{', '}}', 'None', '>nan', 'NaN'): assert bad not in body, bad
open(os.path.join(B, 'report', 'index.html'), 'w', encoding='utf-8').write(html)
print('ok', len(html) // 1024, 'KB', MINS)
