import json, os
import sys as _s; _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '.'))
from trsfx import sfx

B = os.path.join(os.path.dirname(__file__), '..'); DD = os.path.join(B, 'data')
A = json.load(open(os.path.join(DD, 'analysis_out.json')))
f1 = lambda v, d=1: f'{v:.{d}f}'.replace('.', ',')
def f2(v): return ('%.2f' % v).replace('.', ',') if v is not None else '–'
dB = A['defense']['BIL']; dA = A['defense']['AB']
zB, mB = dB['zone'], dB['man']; zA, mA = dA['zone'], dA['man']
totB = zB['poss'] + mB['poss']; zshare = 100 * zB['poss'] / max(totB, 1)
q = {tm: {r['q']: r for r in A['qppp'][tm]} for tm in ('BIL', 'AB')}
N = {}
R = json.load(open(os.path.join(B, 'work', 'def_feats_cls.json')))
def cnt(d, q, sch): L = [r for r in R if r['def'] == d and r['period'] == q and r['scheme'] == sch]; return len(L), sum(r['pts'] for r in L)
q3z = cnt('BIL', 3, 'zone'); q3all = sum(cnt('BIL', 3, s_)[0] for s_ in ('zone', 'man', 'na'))
man_o = [cnt('BIL', k, 'man') for k in (1, 2, 4)]; man_o_p = sum(a for a, b in man_o); man_o_pts = sum(b for a, b in man_o)
N['DEF_TITLE'] = 'Adam adama işe yaradı, alan savunması 3. çeyrekte çöktü'
N['DEF_INTRO'] = (f"Bilkent yerleşik savunma pozisyonlarının {sfx('%' + f'{zshare:.0f}', 'possloc')} 2-3 alan savunması oynadı. Alan savunmasında her 10 hücumda {f1(10 * zB['ppp'])} sayı yedi, "
                  f"adam adamada ise {f1(10 * mB['ppp'])}. Alan savunması rakibi dış şuta zorladı (üçlükte 5/35) ama 3. çeyrekte {q3all} pozisyonun {sfx(q3z[0], 'possloc')} alan oynandı ve bu pozisyonlarda {q3z[1]} sayı yenildi. "
                  "Ankara Barosu ise ağırlıkla adam adama ve topa baskılı oynadı.")
def card(title, s, team_cls, note):
    return (f'<div class="panel"><span class="eyebrow">{title}</span><div class="kpi-big"><b class="{team_cls}">{f1(10 * s["ppp"])}</b><small>10 hücumda yenen sayı</small></div>'
            f'<p class="cap">{s["poss"]} yerleşik pozisyon · {s["pts"]} sayı. {note}</p></div>')
N['DEF_BODY'] = (
    '<div class="grid2">'
    '<div class="panel"><h3>Bilkent savunmasının yerleşimi</h3><p class="cap">Bilkent savunmacılarının yarı sahada bulunduğu bölgeler. Sol: alan savunması anları, sağ: adam adama anları. Pota yukarıda.</p>'
    '<div class="grid2 tight"><div><div class="mini-h">Alan savunması</div><div data-scheme="BIL_zone"></div></div><div><div class="mini-h">Adam adama</div><div data-scheme="BIL_man"></div></div></div>'
    '<p class="cap">Alan savunmasında yoğunluk boyalı alanın iki yanında ve serbest atış çizgisi hizasında toplanıyor. Köşeler ve kanatlar daha boş.</p></div>'
    '<div class="panel"><h3>Hangi savunmada ne kadar sayı yedik?</h3><div class="grid2 tight">'
    + card('2-3 alan savunması', zB, 'bil-t', 'Rakip dış şuta zorlandı ama 3. çeyrekte cezalandırdı.')
    + card('Adam adama', mB, 'bil-t', 'Daha az oynandı ama daha etkiliydi.')
    + '</div><div class="tbl-wrap"><table><thead><tr><th class="l">Çeyrek</th><th>Alan: poz. / sayı</th><th>Adam adama: poz. / sayı</th></tr></thead><tbody>'
    + ''.join(f'<tr><td class="l">{k}. çeyrek</td><td class="{"bad" if k == 3 else ""}">{cnt("BIL", k, "zone")[0]} / {cnt("BIL", k, "zone")[1]}</td><td>{cnt("BIL", k, "man")[0]} / {cnt("BIL", k, "man")[1]}</td></tr>' for k in (1, 2, 3, 4))
    + '</tbody></table></div>'
    + f'<p class="callout">1., 2. ve 4. çeyreklerde adam adama oynanan {man_o_p} pozisyonda yalnızca {man_o_pts} sayı yenildi. 3. çeyrekte neredeyse tamamen alan savunmasına geçildi ve rakip bu bölümde 19 hücumda 27 sayı buldu. Ayrıca alan savunmasında kutulama sorumluluğu dağılıyor: rakip maçta 26 hücum ribaundu aldı.</p>'
    + f'<p class="cap">Not: {dB["na"]["poss"]} savunma pozisyonu geçiş anı olduğu ya da kamera yeterli oyuncu göstermediği için sınıflanmadı ({dB["na"]["pts"]} sayı). Sınıflama orta güven düzeyindedir, örnek pozisyonlarda gözle doğrulanmıştır.</p></div>'
    '</div>'
    '<div class="grid2" style="margin-top:18px"><div class="panel"><h3>Rakibin savunması: adam adama baskı</h3><p class="cap">Ankara Barosu savunmacılarının yerleşimi. Oyuncular dışarıya kadar takip ediyor, top taşıyana baskı var.</p><div data-scheme="AB_man"></div></div>'
    '<div class="panel"><h3>Baskının sonucu</h3><div class="kpi-big"><b class="ab-t">20</b><small>Bilkent top kaybı · 11\'i rakibin top çalmasıyla</small></div>'
    f'<p class="cap">Baro adam adama savunmada Bilkent\'e her 10 hücumda {f1(10 * mA["ppp"])} sayı verdi ({mA["poss"]} yerleşik pozisyon). Top kayıpları beş farklı oyuncuya yayılmış durumda (üç oyuncu 3, Caner İPEK 4). Sorun tek bir oyuncunun değil, takımın baskıya karşı top güvenliği.</p>'
    '<div class="tbl-wrap"><table><thead><tr><th class="l">Çeyrek</th><th>Bilkent hücum</th><th>Sayı</th><th>10 hücumda sayı</th></tr></thead><tbody>'
    + ''.join(f'<tr><td class="l">{k}. çeyrek</td><td>{q["BIL"][k]["poss"]}</td><td>{q["BIL"][k]["pts"]}</td><td>{f1(10 * q["BIL"][k]["ppp"])}</td></tr>' for k in (1, 2, 3, 4))
    + '</tbody></table></div></div></div>')
N['OFF_TITLE'] = 'Hücumda ne çalıştı, ne çalışmadı?'
N['OFF_INTRO'] = ('Bilkent\'in dış şutu rakipten iyiydi (%30\'a karşı %14) ve 3. çeyrekte hücum maçın en verimli dönemini yaşadı. '
                  'Kaybettiren taraf pota yakınındaki bitiriş (%29,8 ikilik), serbest atış çizgisine gidememe (7 deneme) ve baskı altında top kayıplarıydı.')
N['OFF_BODY'] = ('<div class="grid3">'
    '<div class="panel"><span class="eyebrow ok">Çalıştı</span><h3>Dış şut ve top paylaşımı</h3><ul class="cap list"><li>Üçlükte 6/20 (%30), rakibin iki katı.</li><li>Serhat DERNEK 3/6 üçlük, 5/9 saha.</li><li>Alp BOSTANCI 8 asist, 2. çeyrekteki 10-0 serisi iki üçlükle geldi.</li></ul></div>'
    '<div class="panel"><span class="eyebrow bad">Çalışmadı</span><h3>Pota yakını ve top güvenliği</h3><ul class="cap list"><li>İkilikte 14/47 (%29,8). Burak Can KIŞLA 1/7, İnan KÖPRÜLÜ ikilikte 0/5.</li><li>20 top kaybı, hücumların %27\'si.</li><li>Sadece 7 serbest atış: potaya yeterince yüklenilmedi.</li></ul></div>'
    '<div class="panel"><span class="eyebrow">10 hücumda sayı</span><h3>Çeyrek çeyrek</h3><div class="qbars">'
    + ''.join(f'<div class="qb"><span>{k}Ç</span><div><i class="bil" style="width:{min(100, 70 * q["BIL"][k]["ppp"]):.0f}%"></i><b>{f1(10 * q["BIL"][k]["ppp"])}</b></div><div><i class="ab" style="width:{min(100, 70 * q["AB"][k]["ppp"]):.0f}%"></i><b>{f1(10 * q["AB"][k]["ppp"])}</b></div></div>' for k in (1, 2, 3, 4))
    + '</div><div class="legend"><span class="bil"><i></i>Bilkent</span><span class="ab"><i></i>Baro</span></div></div>'
    '</div>')
N['VALID_INTRO'] = 'Videodan otomatik çıkarılan değerlerin resmi kayıtla karşılaştırması. Skor akışı, rapordaki zamanlamaların ve serilerin güvenilir olduğunu gösteriyor.'
def tbl(head, body):
    return ('<div class="tbl-wrap"><table><thead><tr>' + ''.join(f'<th{" class=" + chr(34) + "l" + chr(34) if i == 0 else ""}>{h}</th>' for i, h in enumerate(head)) +
            '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td{" class=" + chr(34) + "l" + chr(34) if i == 0 else ""}>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in body) + '</tbody></table></div>')
def pbar(label, small, val, mx, txt, team='ab'):
    return (f'<div class="pb-row"><div class="pb-lab"><span>{label}</span><small>{small}</small></div><div class="pb-bars"><div class="pb-line">'
            f'<span class="pb-bar {team}" style="width:{100 * abs(val) / mx:.1f}%"></span><b class="mono">{txt}</b></div></div></div>')
# ---------- match 1 only: roster/roles/minutes, coach's desk, glossary ----------
f1 = lambda v, d=1: f'{v:.{d}f}'.replace('.', ',')
OFF = json.load(open(os.path.join(DD, 'official_stats.json'), encoding='utf-8'))
RO = {p['no']: p for p in json.load(open(os.path.join(DD, 'roster.json'), encoding='utf-8'))['players']}
BX = [dict(zip(OFF['cols'], r)) for r in OFF['Bilkent Cyberpark']]; TB, TA = OFF['Bilkent Cyberpark_total'], OFF['Ankara Barosu_total']
mins = lambda r: int(r['min'].split(':')[0]) + int(r['min'].split(':')[1]) / 60
for r in BX: r['m'] = mins(r); r['pos'] = RO[r['no']]['pos']; r['fga'] = r['2PA'] + r['3PA']; r['fgm'] = r['2PM'] + r['3PM']
assert abs(sum(r['m'] for r in BX) - 200) < 0.2
BIG = lambda r: RO[r['no']]['pos'] == 'C' or RO[r['no']]['h'] >= 193
SN = lambda r: r['name'].split()[-1]
grp = lambda sel: {k: sum(r[k] for r in BX if sel(r)) for k in ('m', 'PTS', 'REB', 'AST', 'TOV', 'EFF', 'fgm', 'fga', 'OREB', 'DREB')}
S5, BN = grp(lambda r: r['starter']), grp(lambda r: not r['starter'])
PG = {p: grp(lambda r, p=p: r['pos'] == p) for p in ('G', 'F', 'C')}
bigm = sum(r['m'] for r in BX if BIG(r))
POSN = {'G': 'Guard', 'F': 'Forvet', 'C': 'Pivot'}
ROLE1 = {1: 'Oyun kurucu', 2: 'Uzun forvet', 5: 'Pivot, ribaund', 6: 'Guard, dış şut', 7: 'İlk skorer', 13: 'Forvet', 17: 'Ribaund forveti', 48: 'Pivot, ribaund', 99: 'Kanat, şutör'}
p10 = lambda r, k: f1(10 * r[k] / r['m'])
OUT = {5: 'Sakat, kadro dışı', 57: 'En az 1 ay yok'}  # squad status for the next games
OUTB = lambda n: f' <span class="bad" style="font-weight:600">· {OUT[n]}</span>' if n in OUT else ''
RR = [[f"<b>{r['no']}</b> {r['name']}" + (' <span class="muted">·İ5</span>' if r['starter'] else '') + OUTB(r['no']), f"{POSN[r['pos']]} · {RO[r['no']]['h']}", 2026 - RO[r['no']]['by'], f1(r['m']), ROLE1[r['no']],
       p10(r, 'PTS'), p10(r, 'REB'), p10(r, 'AST'), p10(r, 'TOV')] for r in sorted(BX, key=lambda r: -r['m'])]
NOT = [RO[n]['name'] for n in RO if n not in {r['no'] for r in BX}]
pp = lambda g: f"{f1(g['m'])} dk · {g['PTS']} sayı · {g['REB']} rib · {g['AST']} ast · {g['TOV']} kayıp"
N['ROT_TITLE'] = f"Kadro ve roller: yedekler 84 dakikada ilk 5'ten verimliydi"
N['ROT_INTRO'] = ('Bu maçın resmi olay kaydı (play-by-play) elimizde yok; yalnızca kutu skor var. Bu yüzden kimin kiminle sahada olduğu, beşli analizi ve oyuncu sahadayken skor bu maç için hesaplanamıyor. '
  'Aşağıdaki analiz oyuncu kartlarındaki mevki, boy ve yaşla bu maçtaki dakika ve üretimi birleştiriyor. Bir sonraki maçlarda olay kaydı da paylaşılırsa beşli analizi eklenebilir.')
bars = lambda lab, g, mx, cls: pbar(lab, pp(g), g['EFF'], mx, f"EFF {g['EFF']}", cls)
N['ROT_BODY'] = (
  '<div class="panel"><h3>Kadro ve bu maçtaki roller</h3><p class="cap">Mevki, boy ve yaş oyuncu kartlarından (yaş: 2026 eksi doğum yılı). Sağdaki dört sütun 10 dakikada üretim: oyuncunun süresi farklı olsa da katkısını karşılaştırmayı sağlar.</p>' +
  tbl(['Oyuncu', 'Mevki · boy', 'Yaş', 'Dk', 'Bu maçtaki rolü', 'Sayı /10 dk', 'Rib /10 dk', 'Ast /10 dk', 'Kayıp /10 dk'], RR) +
  f'<p class="cap">Bu maçta 9 oyuncu süre aldı. Kadroda olup bu maçta oynamayanlar: {", ".join(NOT)}. <b>Güncel durum:</b> Ethem ARKIN sakatlandı ve kadro dışı; Hakan ÖZTÜRK en az bir ay yok. İkisi de aşağıdaki öneri planında yer almıyor.</p></div>'
  '<div class="grid2" style="margin-top:18px">'
  '<div class="panel"><span class="eyebrow">İlk 5 ve yedekler</span><h3>Yedekler daha az sürede daha çok katkı verdi</h3><div class="pbars">' +
  bars('İlk 5 (AKTAŞ, ARKIN, KÖPRÜLÜ, İPEK, MAY)', S5, 50, 'bil') + bars('Yedekler (BOSTANCI, DERNEK, KIŞLA, TÜRK)', BN, 50, 'bil') + '</div>'
  f'<p class="callout">İlk 5 toplam {f1(S5["m"], 0)} oyuncu-dakikasında {S5["AST"]} asist ve {S5["TOV"]} top kaybı üretti. Yedekler {f1(BN["m"], 0)} dakikada {BN["AST"]} asist ve yalnızca {BN["TOV"]} kayıp. '
  'Takımın asist lideri BOSTANCI (8) ve en verimli oyuncusu DERNEK (EFF 20) maça kenardan başladı.</p></div>'
  '<div class="panel"><span class="eyebrow">Mevkiye göre</span><h3>Pas guardlardan, ribaund pivotlardan geldi</h3>' +
  tbl(['Mevki', 'Dakika', 'Sayı', 'Asist', 'Kayıp', 'Ribaund'], [[POSN[p], f1(g['m']), g['PTS'], g['AST'], g['TOV'], g['REB']] for p, g in PG.items()]) +
  f'<p class="callout">Forvetler {f1(PG["F"]["m"], 0)} dakikada {PG["F"]["AST"]} asist ve {PG["F"]["TOV"]} top kaybı yaptı: topu alan forvet ya şut attı ya kaybetti. Guardlar {f1(PG["G"]["m"], 0)} dakikada {PG["G"]["AST"]} asist yaptı. '
  f'Pivotlar ARKIN ve KIŞLA 41,5 dakikada {PG["C"]["REB"]} ribaund aldı ama saha içinde {PG["C"]["fgm"]}/{PG["C"]["fga"]} kaldı. 195 cm\'lik AKTAŞ 22 dakikada 1 ribaund aldı.</p></div></div>'
  '<div class="sec-head" style="margin-top:34px"><span class="eyebrow">Önerilen rotasyon</span><h2 style="font-size:24px">Bir sonraki maç için beşliler ve dakikalar</h2>'
  f'<p>Yalnızca bu maçın kutu skoruna dayanır ve bu maçta oynayan oyunculardan şu an sağlıklı olan 8 kişiyle kuruldu (Ethem ARKIN sakat). İki fikir üzerine: topu maçın başından iyi pas veren oyuncu taşısın, ribaund için sahada her an iki uzun olsun (bu maçta uzunlar toplam {f1(bigm, 0)} dakika, yani ortalama {f1(bigm / 40)} uzun oynadı). ARKIN\'siz üç uzun kalıyor: KIŞLA, AKTAŞ ve MAY.</p></div>'
  '<div class="grid3">'
  '<div class="panel"><span class="eyebrow">İlk 5</span><h3>Oyun kurucu ve şutör baştan</h3><p class="mono" style="font-size:13px">BOSTANCI · İPEK · DERNEK · MAY · KIŞLA</p><p class="cap">BOSTANCI (8 asist) ve DERNEK (EFF 20) ilk 5\'e. ARKIN\'in yerine KIŞLA (19 dakikada 12 ribaund); MAY (13 dakikada 7 ribaund) ile ribaundu korur. İPEK skor yükünü paylaşır.</p></div>'
  '<div class="panel"><span class="eyebrow">İkinci birim</span><h3>Top KÖPRÜLÜ\'de</h3><p class="mono" style="font-size:13px">KÖPRÜLÜ · İPEK/DERNEK · TÜRK · AKTAŞ · KIŞLA/MAY</p><p class="cap">BOSTANCI dinlenirken topu KÖPRÜLÜ taşır ve şutunu yalnızca yakalayıp atma pozisyonunda kullanır. AKTAŞ girer; KIŞLA ya da MAY\'dan biri sahada kalır, böylece hep iki uzun olur.</p></div>'
  '<div class="panel"><span class="eyebrow">Kapanış beşlisi</span><h3>Son 5 dakika</h3><p class="mono" style="font-size:13px">BOSTANCI · İPEK · DERNEK · KIŞLA · MAY</p><p class="cap">Bu maçın en iyi pasörü, iki skoreri ve sağlıklı en iyi iki ribaundçusu (10 dakikada KIŞLA 6,2, MAY 5,3 ribaund). Rakip 26 hücum ribaundu aldığı için son dakikalarda iki uzun. Bu beşli bu maçta birlikte oynadı mı bilinmiyor; denenip ölçülmeli.</p></div>'
  '</div><div class="panel" style="margin-top:18px"><h3>Dakika hedefleri</h3><p class="cap">Toplam 200 oyuncu-dakikası. Uzunların (KIŞLA, AKTAŞ, MAY) toplamı 80 dakika, yani 40 dakikanın her anında iki uzun.</p>' +
  tbl(['Oyuncu', 'Bu maç', 'Hedef', 'Neden'], [[n, f1(next(r['m'] for r in BX if SN(r) == s)), f'<b>{m}</b>', w] for n, s, m, w in [
    ('Caner İPEK', 'İPEK', 30, '36 dakikanın yükü azalsın; 0 asist ve 4 kayıp'), ('Alp BOSTANCI', 'BOSTANCI', 30, 'İlk 5\'te oyun kurucu'), ('Serhat DERNEK', 'DERNEK', 30, 'En verimli oyuncu; daha çok şut'),
    ('Burak Can KIŞLA', 'KIŞLA', 28, 'ARKIN\'in yerine ilk 5 pivotu; ribaund (12), bitiriş çalışmasıyla'), ('Oluş AKTAŞ', 'AKTAŞ', 26, 'Üç uzundan biri; ribaund katkısı artmalı'),
    ('İnan KÖPRÜLÜ', 'KÖPRÜLÜ', 18, 'İkinci birimde top taşıyıcı, yakalayıp atma şutu'), ('Ahmet Taner MAY', 'MAY', 26, 'Üç uzundan biri, ilk 5; en büyük artış, faul ve kayıp disipliniyle'),
    ('Berkehan TÜRK', 'TÜRK', 12, 'İPEK ve DERNEK dinlenirken forvet rotasyonu')]] + [['Ethem ARKIN', f1(next(r['m'] for r in BX if r['no'] == 5)), '–', '<span class="bad">Sakat, kadro dışı</span>']]) + '</div>')
assert 30 + 30 + 30 + 28 + 26 + 26 + 18 + 12 == 200 and 28 + 26 + 26 == 80
# coach's desk
def rec(n, h, why, items, targets):
    return (f'<article class="rec"><div class="pri">{n}</div><div><h3>{h}</h3><p class="muted">{why}</p><ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
            '<div class="target"><b>Hedef:</b>' + ''.join(f'<span>{t}</span>' for t in targets) + '</div></div></article>')
z10, m10 = f1(10 * zB['ppp']), f1(10 * mB['ppp'])
RULES = ''.join([
 rec(1, 'Maça oyun kurucuyla başla', f"Rakip adam adama baskıyla 11 top çaldı, Bilkent 20 top kaybı yaptı. İlk 5 {S5['TOV']} kayıp ve {S5['AST']} asist üretti; 8 asistli BOSTANCI yedekten girdi.",
   ['BOSTANCI ilk 5\'te; dinlenirken topu KÖPRÜLÜ taşır. Sahada her an bir oyun kurucu.', 'Baskıda top taşıyana her zaman iki pas seçeneği; kenar çizgisi ve köşe tuzağına girme.', 'Forvet topu aldığında üç seçenek: şut, sürüş ya da hemen pas. Durup top sürmek yok.'],
   ['Top kaybı ≤ 13', 'Rakibe top çalma ≤ 6']),
 rec(2, 'Savunma: adam adama temel, alan savunması kısa süreli', f"Adam adamada her 10 hücumda {m10}, 2-3 alan savunmasında {z10} sayı yenildi. 3. çeyrekte {q3all} pozisyonun {sfx(q3z[0], 'possloc')} alan oynandı ve {q3z[1]} sayı geldi. Adam adama örneği küçük ({mB['poss']} hücum) ama 1., 2. ve 4. çeyrekte adam adama alandan daha az sayı yedirdi (3. çeyrekte adam adama yalnızca 2 hücum oynandı).",
   ['Adam adama ana savunma; alan savunması rakibin ritmini bozmak için 3–4 hücumluk bloklar.', 'Rakip alan savunmasına karşı arka arkaya iki iyi şut bulursa adam adamaya dön.', 'Rakibin pota altı oyuncusu #20 AYDAŞ\'a ön alma ve yardım kuralı.'],
   ['Rakip 10 hücumda ≤ 7,5 sayı', 'Alan savunması payı ≤ %40']),
 rec(3, 'Herkes kutular', "Rakip 26 hücum ribaundu aldı, kaçan şutlarının %41'ini geri kazandı. #20 Doğa Can AYDAŞ tek başına 7 hücum ribaundu aldı. Savunma ribaundunda takım lideri ARKIN (10) sakat.",
   ['Şut çıkınca "önce temas, sonra top": her oyuncu en yakın rakibe döner.', 'ARKIN\'in görevi isimle dağıtılır: KIŞLA pota altını, MAY ve DERNEK uzun ribaundları alır.', 'Alan savunmasında kutulama bölgeye göre: zayıf taraf kanadı potaya iner.', 'AYDAŞ\'a isimle atanmış bir kutulama sorumlusu.'],
   ['Rakip hücum ribaundu ≤ 16', 'Savunma ribaundu ≥ %70']),
 rec(4, 'Şutu verimli oyuncuya ver', "Serhat DERNEK her şutundan 1,44 sayı çıkardı ama yalnızca 9 şut kullandı. İnan KÖPRÜLÜ 12 şutta 1 isabet buldu.",
   ['DERNEK için hazır setler: perdeden çıkış ve köşe üçlüğü.', 'KÖPRÜLÜ yalnızca yakalayıp atma şutu kullanır; sürüş sonrası zor şuttan kaçınır.', 'İPEK sürüşlerinin sonunda pas seçeneği arar (0 asist).'],
   ['DERNEK ≥ 14 şut', 'KÖPRÜLÜ zorlama şutu 0']),
 rec(5, 'Potaya yüklen, faul kazan', 'Bilkent 7, rakip 19 serbest atış kullandı. İkilikte 14/47 (%30) ile pota yakınında bitiriş zayıf kaldı.',
   ['Adam adama baskıya karşı arka kapı koşuları ve sürüşten dışarı pas.', 'Pota altında iki elle güçlü bitiriş, temasla bitirme.', 'Hücumda en az iki oyuncu boyalı alana girer.'],
   ['Serbest atış denemesi ≥ 15', 'İkilik isabeti ≥ %42']),
 rec(6, 'Sayısız dönemleri kısalt', 'Bilkent iki kez 6 dakikadan uzun süre sayı atamadı; rakip bu iki dönemde 19–0 koştu. Rakip toplam dört kez 9–0 ya da 10–0 yaptı.',
   ['Rakip 6–0 yaptığında mola ve önceden çizilmiş bir set.', 'Sayısız dönemde ilk seçenek DERNEK ya da faul kazanacak bir pota hücumu.', '3. çeyrek başı için devre arasında net bir savunma ayarı.'],
   ['En uzun sayısız dönem < 4 dk', 'Rakip serisi ≤ 6–0']),
])
DR = [
 (1, 'Baskı altında top koruma', '1\'e 1 ve 2\'ye 1 tam saha. Savunma yaklaşınca dur, pivot yap, pas ver.', 12, '10 tekrarda en fazla 1 kayıp', '20 top kaybı, 11\'i top çalma'),
 (1, 'İki guardla pres kırma', '5\'e 5 tam saha baskı. Topu BOSTANCI ya da KÖPRÜLÜ alır, diğer guard hemen pas açısı yaratır.', 15, '10 hücumda en fazla 2 kayıp', 'Rakip baskıyla 11 top çaldı'),
 (1, 'Kutula ve çık', '3\'e 3, sonra 4\'e 4. Savunma ancak ribaundu alınca puan kazanır.', 15, 'Rakip 10 kaçan şutta en fazla 3 hücum ribaundu', 'Rakip 26 hücum ribaundu aldı'),
 (1, 'Pota altı bitiriş', 'İki elle bitiriş, temasla bitirme, pivot sonrası bitiriş. Uzunlar ve forvetler.', 15, '10 denemede en az 7 isabet', 'İkilik 14/47; KIŞLA 1/7'),
 (2, 'Adam adama ve post savunması', '5\'e 5 yarım saha. Pota altı oyuncusuna ön alma, yardım ve geri dönüş.', 15, 'Rakip 10 hücumda ≤ 7 sayı', f'Adam adamada 10 hücumda {m10} sayı yenildi; AYDAŞ 19 sayı'),
 (2, 'Sürüş ve faul kazanma', '4\'e 4, köşeler dolu. Sürüş ya potada biter ya da dışarı pas.', 15, '10 sürüşte en az 3 serbest atış ya da kolay sayı', '7\'ye 19 serbest atış'),
 (2, 'Alan savunmasında kutulama', '2-3 alan savunması 5\'e 5; şut çıkınca her oyuncu bölgesindeki rakibi kutular.', 10, 'Rakip 10 kaçan şutta en fazla 3 hücum ribaundu', f'3. çeyrekte alan savunmasına karşı {q3z[0]} hücumda {q3z[1]} sayı'),
 (2, 'Sayısız dönem senaryosu', '6–0 geride, 2 dakika. Moladan sonra çizilmiş set, ilk seçenek DERNEK.', 10, '5 denemede en az 3 sayılı hücum', 'İki kez 6+ dakika sayısız'),
]
drill = lambda d: (f'<div class="panel"><span class="eyebrow">{d[0]}. antrenman · {d[3]} dk</span><h3>{d[1]}</h3><p class="cap">{d[2]}</p>'
                   f'<p class="cap"><b>Başarı ölçütü:</b> {d[4]}<br><b>Bu maçtaki karşılığı:</b> {d[5]}</p></div>')
NICHE = [
 ('Asıl kayıp', 'Şut kalitesi değil, şut sayısı', 'Üçlükleri 1,5 isabet sayan şut isabetinde Bilkent önde (%34,3\'e %32,0). Ama rakip 22 şut fazla kullandı: 11\'i bizim fazladan top kaybımızdan, 11\'i fazladan hücum ribaundundan. Bu 22 şut yaklaşık 16–17 sayı eder; maç farkı 17.'),
 ('İlk 5 ve yedekler', 'Yedekler daha verimliydi', f"İlk 5 {f1(S5['m'], 0)} dakikada {S5['AST']} asist ve {S5['TOV']} kayıp; yedekler {f1(BN['m'], 0)} dakikada {BN['AST']} asist ve {BN['TOV']} kayıp. Toplam verimlilik (EFF) {S5['EFF']}'ye {BN['EFF']}."),
 ('Top dolaşımı', 'Forvetlerden asist çıkmadı', f"Forvetler {f1(PG['F']['m'], 0)} dakikada {PG['F']['AST']} asist yaptı, {PG['F']['TOV']} top kaybetti. Pas yükü tamamen iki guarddaydı; baskı guardlara geldiğinde hücum tıkandı."),
 ('Pivotlar', 'Ribaund var, skor yok', f"ARKIN ve KIŞLA {PG['C']['REB']} ribaund aldı ama saha içinde {PG['C']['fgm']}/{PG['C']['fga']} kaldı. ARKIN sakat olduğu için bu yük artık KIŞLA\'da: hücum ribaundundan sonra bitiriş çalışması doğrudan sayıya döner."),
 ('Alan savunması', 'Rakibin kötü şutu sorunu gizledi', f"Rakip üçlükte 5/35 attı, buna rağmen alan savunmasına karşı her 10 hücumda {z10} sayı buldu (adam adamada {m10}). Olası açıklama 26 hücum ribaundu: alanda şut çıkınca kimin kimi kutulayacağı belli değil."),
 ('3. çeyrek', 'En iyi hücum, en kötü savunma', 'Bilkent hücumu maçın en iyi çeyreğini oynadı (10 hücumda 8,9 sayı). Aynı çeyrekte savunma neredeyse tamamen alana geçti ve rakip 10 hücumda 14,2 sayı buldu.'),
]
N['RECS'] = ('<p class="callout"><b>Kadro durumu:</b> Ethem ARKIN sakatlandı ve kadro dışı; Hakan ÖZTÜRK en az bir ay yok. Bu bölümdeki bütün plan ve öneriler bu iki oyuncu olmadan kuruldu.</p>'
  '<h3 class="rg-h"><span>A</span>Maç planı: sahaya çıkmadan önce 6 kural</h3><div class="recs">' + RULES + '</div>'
  '<h3 class="rg-h"><span>B</span>Antrenman planı: önümüzdeki iki hafta</h3><p class="muted">Haftada iki antrenman varsayımıyla. Her blok bu maçta görülen bir soruna karşılık geliyor ve ölçülebilir bir başarı ölçütü var.</p>'
  f'<h3 style="font-size:17px">1. antrenman: top güvenliği, kutulama ve bitiriş ({sum(d[3] for d in DR if d[0] == 1)} dk)</h3><div class="grid2">' + ''.join(drill(d) for d in DR if d[0] == 1) + '</div>'
  f'<h3 style="font-size:17px">2. antrenman: savunma ve pota hücumu ({sum(d[3] for d in DR if d[0] == 2)} dk)</h3><div class="grid2">' + ''.join(drill(d) for d in DR if d[0] == 2) + '</div>'
  '<h3 class="rg-h"><span>C</span>Niş tespitler: ilk bakışta görünmeyenler</h3><div class="grid3">' +
  ''.join(f'<div class="panel"><span class="eyebrow">{a}</span><h3>{b}</h3><p class="cap">{c}</p></div>' for a, b, c in NICHE) + '</div>')
pb, pa_ = A['possCount']['BIL'], A['possCount']['AB']
N['GLOSS'] = '<dl class="gl">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in [
 ('Hücum', f'Bir takımın topu aldığı andan sayı, top kaybı ya da rakibin ribaunduyla topu kaybettiği ana kadar geçen süre. Hücum ribaundu hücumu uzatır, yeni hücum sayılmaz. Bu maçta Bilkent {pb}, Baro {pa_} hücum kullandı (videodan sayıldı).'),
 ('10 hücumda sayı', f'Her 10 hücumda ortalama kaç sayı atıldığı. 10 demek her hücumda 1 sayı demek. Bu maçta Bilkent {f1(500 / pb)}, Baro {f1(670 / pa_)}.'),
 ('Şut isabeti (üçlük ağırlıklı)', 'Saha içi isabet yüzdesi; üçlük ikilikten değerli olduğu için 1,5 isabet sayılır. Kimin daha iyi şut attığını tek sayıda gösterir.'),
 ('Hücum ribaundu', 'Kendi kaçan şutunu geri almak. "Rakip kaçan şutlarının %41\'ini geri aldı" demek, rakibin her 100 kaçan şutunun 41\'inde topu yine rakibin aldığı demek.'),
 ('Kutulama', 'Şut atılınca rakibe gövdeyle temas edip onu potadan uzak tutmak (İngilizcesi box-out).'),
 ('Top kaybı', 'Şut atılamadan topun rakibe geçmesi: kötü pas, top sürme hatası, adım, hücum faulü.'),
 ('Sayı/şut', 'Oyuncunun her şut denemesinin ortalama kaç sayı getirdiği. Serbest atışlar da hesaba katılır (iki serbest atış yaklaşık bir şut sayılır). 1,00 ve üstü iyi.'),
 ('EFF', 'FIBA\'nın resmi verimlilik puanı: sayı + ribaund + asist + top çalma + blok, eksi kaçan şutlar ve top kaybı.'),
 ('10 dakikada üretim', 'Oyuncunun ürettiğinin (sayı, ribaund, asist, kayıp) 10 dakikalık süreye çevrilmesi. Az ve çok oynayanları karşılaştırmayı sağlar.'),
 ('2-3 alan ve adam adama', 'Adam adama: her savunmacı bir rakibi tutar. 2-3 alan: savunmacılar bölge tutar; ikisi önde, üçü pota hizasında.'),
 ('Uzun', 'Bu raporda pivotlar ve 193 cm ve üstü forvetler: ARKIN, KIŞLA, AKTAŞ, MAY. ARKIN şu an sakat.'),
 ('Seri ve sayısız dönem', 'Seri: bir takımın rakip sayı atmadan bulduğu sayılar (örneğin 10–0). Sayısız dönem: bir takımın hiç sayı atamadığı süre.')]) + '</dl>'
M = {}
for fn in ['narr_static.json', 'narr_flow.json', 'narr_players.json', 'narr_method.json', 'narr_sources.json']:
    M.update(json.load(open(os.path.join(DD, fn), encoding='utf-8')))
M.update(N)
json.dump(M, open(os.path.join(DD, 'narrative.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('narrative keys', len(M))
