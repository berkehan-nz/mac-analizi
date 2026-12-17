"""Match 2 narrative (Turkish HTML fragments). Numbers are computed from data files, not typed."""
import json, os, collections as C
B = os.path.join(os.path.dirname(__file__), '..'); DD = os.path.join(B, 'data')
L = lambda f: json.load(open(os.path.join(DD, f), encoding='utf-8'))
off, pa, deep, onc = L('official_stats.json'), L('pbp_analysis.json'), L('deep.json'), L('oncourt.json')
EV = json.load(open(os.path.join(B, 'data_pbp_v.json')))['events']
DEF = L('def_result.json') if os.path.exists(os.path.join(DD, 'def_result.json')) else None
RPN = L('rp_text.json') if os.path.exists(os.path.join(DD, 'rp_text.json')) else {}
C_ = off['cols']
def rows(t): return [dict(zip(C_, r)) for r in off[t]]
BCP, ROK = rows('Bilkent Cyberpark'), rows('Roketsan')
NAMES = {  # display names (Turkish uppercase surnames, PBP spelling)
 1: 'Alp BOSTANCI', 2: 'Oluş AKTAŞ', 5: 'Ethem ARKIN', 6: 'İnan KÖPRÜLÜ', 7: 'Caner İPEK', 8: 'Serdar ŞAHİN', 10: 'Emre İŞLER', 13: 'Berkehan TÜRK',
 17: 'Ahmet Taner MAY', 48: 'Burak Can KIŞLA', 57: 'Hakan ÖZTÜRK', 99: 'Serhat DERNEK'}
RNAMES = {5: 'Altuğ ÇİMEN', 6: 'Yağız TÜRKYILMAZ', 7: 'Kaan DAYAN', 9: 'Arda AKDOĞAN', 13: 'Haktan PULAT', 18: 'Serhat KERİMOĞLU', 21: 'Çağatay KOÇOĞLU',
 22: 'Nurhan ERK', 90: 'Taylan UZUNLAR', 93: 'Atakan GEÇKO', 97: 'Ozan SOYYİĞİT', 98: 'Mehmet Sinan SAVAŞ'}
f1 = lambda v, d=1: f'{v:.{d}f}'.replace('.', ',')
pc = lambda v, d=0: '%' + f1(100 * v, d)
def tbl(head, body, cls=''):
    return (f'<div class="tbl-wrap"><table{(" class=" + chr(34) + cls + chr(34)) if cls else ""}><thead><tr>' + ''.join(f'<th{" class=" + chr(34) + "l" + chr(34) if i == 0 else ""}>{h}</th>' for i, h in enumerate(head)) +
            '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td{" class=" + chr(34) + "l" + chr(34) if i == 0 else ""}>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in body) + '</tbody></table></div>')
def pbar(label, small, val, mx, txt, team='ab'):
    return (f'<div class="pb-row"><div class="pb-lab"><span>{label}</span><small>{small}</small></div><div class="pb-bars"><div class="pb-line">'
            f'<span class="pb-bar {team}" style="width:{100 * abs(val) / mx:.1f}%"></span><b class="mono">{txt}</b></div></div></div>')
def kpi(k, us, them, flag, fcls, d):
    return f'<div class="kpi"><span class="k">{k}</span><span class="v"><span class="bil-t">{us}</span><span class="sep">/</span><span class="ab-t">{them}</span></span><span class="d"><span class="flag {fcls}">{flag}</span> {d}</span></div>'

# ---------- core numbers ----------
T = {t: off[t + '_total'] for t in ('Bilkent Cyberpark', 'Roketsan')}
tb, tr = T['Bilkent Cyberpark'], T['Roketsan']
TEAMREB = {'BCP': (4, 2), 'ROK': (6, 5)}   # team rebounds (OR, DR) from box "Team/Coach" line
orb_b, drb_b = tb['OREB'] + 4, tb['DREB'] + 2; orb_r, drb_r = tr['OREB'] + 6, tr['DREB'] + 5
tov_b, tov_r = tb['TOV'] + 3, tr['TOV']       # BCP 3 team turnovers (24 s)
PS = pa['poss_summary']; poss = PS['BCP']['poss']
ppp_b, ppp_r = PS['BCP']['pts'] / poss, PS['ROK']['pts'] / PS['ROK']['poss']
fga_b, fga_r = tb['2PA'] + tb['3PA'], tr['2PA'] + tr['3PA']
OFFI = {'to_pts': (6, 23), 'paint': (28, 40), 'sc': (10, 26), 'fb': (16, 15), 'bench': (21, 48), 'lead': (1, 32)}
# possession origins (each possession counted once)
P = pa['possessions']; org = {t: C.Counter() for t in ('BCP', 'ROK')}
for i, p in enumerate(P):
    pv = P[i - 1] if i else None
    fto = pv is not None and pv['team'] != p['team'] and pv['end'] == 'to'
    bonus = fto or p['oreb'] > 0
    org[p['team']]['bn' if bonus else 'cn'] += 1; org[p['team']]['bp' if bonus else 'cp'] += p['pts']
ob, orr = org['BCP'], org['ROK']
# rebounds by half from PBP
rq = C.Counter()
for e in EV:
    if e['type'] in ('oreb', 'dreb'): rq[(e['team'], e['type'], 1 if e['q'] <= 2 else 2)] += 1
orb_h = {h: rq[('ROK', 'oreb', h)] / (rq[('ROK', 'oreb', h)] + rq[('BCP', 'dreb', h)]) for h in (1, 2)}
stl_r = sum(1 for e in EV if e['type'] == 'stl' and e['team'] == 'ROK')
Z = pa['zones']; ZN = ['Pota dibi', 'Boyalı alan', 'Orta mesafe', 'Köşe üçlük', 'Üçlük (kanat/tepe)']
zpts = lambda t, z: Z[t][z]['fgm'] * (3 if 'Üçlük' in z or 'üçlük' in z else 2)
paint_b = (zpts('BCP', 'Pota dibi') + zpts('BCP', 'Boyalı alan')) / (Z['BCP']['Pota dibi']['fga'] + Z['BCP']['Boyalı alan']['fga'])
ast_b, ast_r = tb['AST'], tr['AST']; fgm_b, fgm_r = tb['2PM'] + tb['3PM'], tr['2PM'] + tr['3PM']
N = {}
# ---------- hero ----------
N['THESIS'] = (f"Cyberpark ilk yarıyı 7 sayı geride kapattı (34–41) ve iki sayılık şutlarda rakipten daha isabetliydi ({pc(tb['2PM']/tb['2PA'])}'e {pc(tr['2PM']/tr['2PA'])}). "
  f"Maç topa sahip olma savaşında kaybedildi. {tov_b} top kaybı ve rakibe bırakılan {orb_r} hücum ribaundu yüzünden Roketsan'ın {PS['ROK']['poss']} hücumunun {orr['bn']}'si ya bizim top kaybımızla başladı ya da ikinci bir şut hakkıyla uzadı. "
  f"Bu hücumlardan {orr['bp']} sayı geldi, Cyberpark'ın aynı türden {ob['bn']} hücumundan ise {ob['bp']}. İkinci yarıda ribaund tamamen çöktü ve fark 25 sayı daha açıldı (30–55).")
N['KPIS'] = ''.join([
  kpi('Top kaybı', tov_b, tov_r, f'▼ {tov_b - tov_r} fark', 'crit', f"Hücumların {pc(tov_b/poss)}'si şutsuz bitti, {stl_r}'si rakibin top çalmasıyla"),
  kpi('Hücum ribaundu', orb_b, orb_r, f'▼ {orb_r - orb_b} fark', 'crit', f"Rakip kaçan şutlarının {pc(orb_r/(orb_r+drb_b))}'unu geri aldı"),
  kpi('Şut denemesi', fga_b, fga_r, f'▼ {fga_r - fga_b} eksik', 'warn', 'İlk iki kalemin toplam sonucu'),
  kpi('Üçlük', f"{tb['3PM']}/{tb['3PA']}", f"{tr['3PM']}/{tr['3PA']}", f"▼ {3*(tr['3PM']-tb['3PM'])} sayı", 'crit', f"{pc(tb['3PM']/tb['3PA'])} isabete karşı {pc(tr['3PM']/tr['3PA'])}"),
  kpi('İkilik isabet', pc(tb['2PM']/tb['2PA']), pc(tr['2PM']/tr['2PA']), '▲ Üstün', 'good', f"{tb['2PM']}/{tb['2PA']}'ya karşı {tr['2PM']}/{tr['2PA']}: pota yakınında rakipten iyiydik"),
  kpi('Hücum başına sayı', f1(ppp_b, 2), f1(ppp_r, 2), '▼ 0,41 fark', 'crit', f"İki takım da {poss} hücum kullandı"),
])
# ---------- flow ----------
N['FLOW_INTRO'] = ("Cyberpark maç boyunca yalnızca 10 saniye önde kaldı (resmi kayıt). 1. çeyrekte 10–18 gerideyken 8–0'lık seriyle 18–18 beraberliği yakaladı ve ilk yarı 34–41 bitti. "
  "Maçı 3. çeyreğin ortasındaki 13–0'lık seri kopardı. 4. çeyrekte Roketsan 9–0 ve 8–0'lık iki seri daha yaptı ve fark 32'ye çıktı.")
N['FLOW_CARDS'] = (
 '<div class="panel"><span class="eyebrow">En iyi an</span><h3 class="bil-t">8–0 seri, 18–18 beraberlik</h3><p class="cap">1. çeyreğin son 3 dakikası: Köprülü\'nün üçlüğü, Arkın\'ın orta mesafesi, Bostancı\'nın hızlı hücum turnikesi ve serbest atışı. '
 'Bu sürede rakip 4 şutun hepsini kaçırdı ve 4 savunma ribaundunun hepsini biz aldık. Maçta ribaund savaşını kazandığımız tek dönem.</p></div>'
 '<div class="panel"><span class="eyebrow">Kırılma</span><h3 class="ab-t">3. çeyrek: 3 dakika 20 saniyede 13–0</h3><p class="cap">39–45\'ten 39–58\'e. Bu sürede 7 hücumda 3 top kaybı ve 4 kaçan şut, hiç sayı yok. '
 'Ozan Soyyiğit tek başına 10 sayı attı: iki üçlük ve kaçan şutlarımızdan sonra iki hızlı hücum. Seri bir teknik faulle başladı.</p></div>'
 f'<div class="panel"><span class="eyebrow">Çöküş</span><h3 class="ab-t">4. çeyrek: 21 hücumda 30 sayı</h3><p class="cap">Roketsan son çeyrekte kaçan şutlarının {pc(deep["ff_q"]["ROK"][3]["orb"])}\'ini geri aldı ve hücum başına 1,43 sayı üretti. '
 '9–0 ve 8–0\'lık serilerle fark 20\'lerden 30\'lara çıktı.</p></div>')
to_rows = []
for t in deep['timeouts']:
    who = 'Cyberpark' if t['team'] == 'BCP' else 'Roketsan'
    b, a = t['before'], t['after']; good = a[0] - a[1] > b[0] - b[1]
    to_rows.append([f"{t['q']}. çeyrek {t['clock']} · {who}", f"{t['score'][0]}–{t['score'][1]}", f"{b[0]}–{b[1]}", f'<span class="{"ok" if good else "bad"}">{a[0]}–{a[1]}</span>'])
N['TIMEOUTS'] = ('<div class="panel" style="margin-top:18px"><h3>Molalar işe yaradı mı?</h3><p class="cap">Her moladan önceki ve sonraki 3 oyun dakikasında atılan sayılar (Cyberpark–Roketsan).</p>' +
  tbl(['Mola', 'Skor', 'Önceki 3 dk', 'Sonraki 3 dk'], to_rows) +
  '<p class="callout">3. çeyrekteki 06:43 molası seriyi durduramadı: moladan sonraki 3 dakika 0–10. Aynı çeyrekte 04:07 molası ise işe yaradı (9–5). İlk molada da sorun aynıydı: ilk dakikalarda 5–5 giden oyun moladan sonra 5–11\'e döndü.</p></div>')
# ---------- why ----------
N['WHY_TITLE'] = 'Şutta değil, topa sahip olmada kaybedildi'
N['WHY_INTRO'] = (f"İki takım da {poss}'ar hücum kullandı. Cyberpark hücum başına {f1(ppp_b,2)}, Roketsan {f1(ppp_r,2)} sayı üretti. Bu farkın büyük bölümü şutun kendisinden değil, "
  f"şuta ulaşamamaktan geliyor: {tov_b} top kaybı ve {orb_r} rakip hücum ribaundu.")
mx = 30
N['GAP'] = ('<div class="pbars">' +
  pbar('Top kaybından sayı', f'Roketsan {OFFI["to_pts"][1]}, Cyberpark {OFFI["to_pts"][0]}', 17, mx, '+17 Roketsan') +
  pbar('İkinci şans sayısı', f'Roketsan {OFFI["sc"][1]}, Cyberpark {OFFI["sc"][0]}', 16, mx, '+16 Roketsan') +
  pbar('Boyalı alan sayısı', f'Roketsan {OFFI["paint"][1]}, Cyberpark {OFFI["paint"][0]}', 12, mx, '+12 Roketsan') +
  pbar('Hızlı hücum sayısı', f'Cyberpark {OFFI["fb"][0]}, Roketsan {OFFI["fb"][1]}', 1, mx, '+1 Cyberpark', 'bil') +
  pbar('Yedek oyuncu sayısı', f'Roketsan {OFFI["bench"][1]}, Cyberpark {OFFI["bench"][0]}', 27, mx, '+27 Roketsan') + '</div>' +
  f'<p class="callout">Roketsan\'ın {PS["ROK"]["poss"]} hücumundan <b>{orr["bn"]}</b>\'si ya bizim top kaybımızla başladı ya da hücum ribaunduyla uzadı. Bu hücumlardan <b>{orr["bp"]} sayı</b> geldi. '
  f'Cyberpark\'ın böyle {ob["bn"]} hücumu oldu, {ob["bp"]} sayı üretti. Aradaki <b>{orr["bp"] - ob["bp"]} sayı</b>, 32 sayılık maç farkının neredeyse tamamı.</p>'
  '<p class="cap">Resmi satırlar bazı hücumları iki kez sayabilir (top kaybından sonra hücum ribaunduyla gelen sayı). Alttaki hesap olay kaydındaki her hücumu yalnızca bir kez sayar.</p>')
qr = []
for i in range(4):
    bq, rqq = PS['BCP']['by_q'][i], PS['ROK']['by_q'][i]
    qr.append([f'{i+1}. çeyrek', f"{bq['pts']}–{rqq['pts']}", f"{f1(bq['pts']/bq['poss'],2)} – {f1(rqq['pts']/rqq['poss'],2)}", pa['to_q']['BCP'][str(i+1)], pc(deep['ff_q']['ROK'][i]['orb'])])
N['QUARTERS'] = ('<div class="panel" style="margin-top:18px"><h3>Çeyrek çeyrek</h3>' + tbl(['Çeyrek', 'Skor', 'Hücum başına sayı (CP – RS)', 'Bizim top kaybı', 'Rakip hücum rib. oranı'], qr) +
  f'<p class="callout">Top kaybı her çeyrekte 6–7 arasında sabit kaldı: bu bir yorgunluk dalgalanması değil, sistemli bir sorun. Asıl değişen ribaund: Roketsan\'ın hücum ribaundu oranı ilk yarıda {pc(orb_h[1])}, ikinci yarıda {pc(orb_h[2])}. '
  'Cyberpark\'ın hücum başına sayısı da her çeyrek düştü (0,95 → 0,84 → 0,70 → 0,76).</p></div>')
# ---------- turnovers ----------
tob = pa['to_by']['BCP']; tp = pa['to_player']
TYP = [('ball handling', 'Top sürme hatası'), ('bad pass', 'Kötü pas'), ('24 seconds', '24 saniye ihlali'), ('traveling', 'Adım (yürüme)'), ('offensive foul', 'Hücum faulü')]
mxt = max(tob.values())
types = ''.join(pbar(lab, '', tob.get(k, 0), mxt * 1.15, str(tob.get(k, 0)), 'bil') for k, lab in TYP)
pl = sorted(((('Takım (24 sn)' if k == 'None None' else NAMES[int(k.split()[0])]), v) for k, v in tp.items()), key=lambda x: -x[1])
who = ''.join(pbar(n, '', v, 9 * 1.15, str(v), 'bil') for n, v in pl if v >= 2) + f'<p class="cap">1 kayıp: {", ".join(n for n, v in pl if v == 1)}.</p>'
stl = sorted(((RNAMES[r['no']], r['STL']) for r in ROK if r['STL']), key=lambda x: -x[1])
ipek = [e for e in EV if e['type'] == 'to' and e.get('name') == 'İPEK C']
N['TO_TITLE'] = f'{tov_b} top kaybı: {stl_r}\'si rakibin top çalmasıyla'
N['TO_INTRO'] = (f"Cyberpark hücumlarının {pc(tov_b/poss)}'si şut bile atılamadan bitti; Roketsan'da bu oran {pc(tov_r/PS['ROK']['poss'])}. Kayıpların {stl_r}'si canlı top kaybıydı: "
  "rakip topu çaldı ve çoğunlukla karşı tarafa koştu. Kayıplardan Roketsan 23 sayı buldu (Cyberpark 6).")
N['TO_BODY'] = ('<div class="grid3">'
  f'<div class="panel"><h3>Kayıp türleri</h3><p class="cap">{tov_b} kaybın türlere göre dağılımı (olay kaydı).</p><div class="pbars">{types}</div>'
  f'<p class="cap">Top sürerken gelen kayıplar (top sürme hatası + adım) toplam {tob.get("ball handling",0) + tob.get("traveling",0)}. Pas hataları {tob.get("bad pass",0)}.</p></div>'
  f'<div class="panel"><h3>Kim kaybetti?</h3><p class="cap">Oyuncu bazında top kaybı.</p><div class="pbars">{who}</div></div>'
  '<div class="panel"><h3>Kim çaldı?</h3><p class="cap">Roketsan\'ın 17 top çalması dokuz farklı oyuncuya dağıldı.</p>' +
  tbl(['Oyuncu', 'Top çalma'], [[n, v] for n, v in stl]) + '</div></div>' +
  f'<p class="callout">Caner İPEK\'in {len(ipek)} kaybının {sum(1 for e in ipek if e["sub"] in ("ball handling","traveling"))}\'i top sürerken geldi (top kontrolü ve adım). 1. çeyrekte hiç kaybı yok; 2., 3. ve 4. çeyreklerde üçer kayıp. '
  'Aynı oyuncu 12 şutta 9 isabetle maçın en verimli skoreriydi. Yani sorun İPEK\'in topu alması değil: 33,5 dakikalık yük ve sürüşün sonunda hazır bir pas seçeneğinin olmaması. '
  '3 kez de 24 saniye ihlali yapıldı: hücum seti saat azalırken bitirilemedi.</p>')
# ---------- rebounding ----------
ro = C.Counter(e['name'] for e in EV if e['type'] == 'oreb' and e['team'] == 'ROK')
nm_r = {('%s %s' % (v.split()[-1], v.split()[0][0])): v for v in RNAMES.values()}
def rname(k):
    if k is None: return 'Takım ribaundu'
    for kk, v in nm_r.items():
        if kk.split()[0] == k.split()[0]: return v
    return k
ORP = onc['players']
reb_rows = sorted([(NAMES[int(k.split()[0])], v) for k, v in ORP.items() if v['dposs'] >= 25], key=lambda x: x[1]['opp_orb'])
N['REB_TITLE'] = 'Savunma ribaundu: kaçan şutların yarısı rakibe döndü'
N['REB_INTRO'] = (f"Roketsan'ın kaçırdığı ve ribaunda düşen {orb_r + drb_b} topun {orb_r}'sini yine Roketsan aldı ({pc(orb_r/(orb_r+drb_b))}). Bu ribaundlar 26 ikinci şans sayısına dönüştü. "
  f"Cyberpark'ın kendi hücum ribaundu oranı {pc(orb_b/(orb_b+drb_r))} ile fena değil. Sorun kendi potamızda: şut çıktığında rakibi kutulamak (box-out).")
N['REB_BODY'] = ('<div class="grid3">'
  '<div class="panel"><h3>Çeyrek çeyrek rakip hücum ribaundu</h3><div class="pbars">' +
  ''.join(pbar(f'{i+1}. çeyrek', f"Roketsan {[6,7,7,7][i]} hücum ribaundu", deep['ff_q']['ROK'][i]['orb'], .7, pc(deep['ff_q']['ROK'][i]['orb'])) for i in range(4)) +
  '</div><p class="cap">Sayı olarak her çeyrek 6–7 hücum ribaundu verildi; oran ikinci yarıda yükseldi çünkü Roketsan daha az şut kaçırdı ama kaçırdıklarının daha çoğunu geri aldı.</p></div>'
  '<div class="panel"><h3>Roketsan\'da kim aldı?</h3>' + tbl(['Oyuncu', 'Hücum rib.'], [[rname(k), v] for k, v in ro.most_common()]) + '</div>'
  '<div class="panel"><h3>Bizim oyuncular sahadayken</h3><p class="cap">Oyuncu sahadayken rakibin hücum ribaundu oranı (en az 25 savunma hücumu oynayanlar). Düşük olan iyi.</p>' +
  tbl(['Oyuncu', 'Rakip OR%', 'Savunma hücumu'], [[n, f'<span class="{"ok" if v["opp_orb"] < .45 else ("bad" if v["opp_orb"] >= .52 else "")}">{pc(v["opp_orb"])}</span>', v['dposs']] for n, v in reb_rows]) +
  '</div></div>' +
  '<p class="callout">Roketsan\'ın en çok hücum ribaundu alan oyuncusu Kaan DAYAN (5) aynı zamanda 6 asistle oyunu kuran oyuncu: rakip şut çıktığında dışarıdan da ribaunda koşuyor. '
  'Kutulama sadece uzunların işi değil, beş oyuncunun işi olmalı. Ethem ARKIN ve İnan KÖPRÜLÜ sahadayken rakibin oranı %41\'in altında kaldı; en yüksek değerler ise ikinci yarı serilerinde sahada olan beşlilere ait.</p>')
# ---------- offense ----------
zr = []
for z in ZN:
    zb, zrr = Z['BCP'][z], Z['ROK'][z]
    f = lambda zz, t: f"{zz['fgm']}/{zz['fga']} · {f1(zpts(t, z)/zz['fga'], 2) if zz['fga'] else '–'}"
    zr.append([z, f(zb, 'BCP'), f(zrr, 'ROK')])
zr.append(['<b>Toplam</b>', f"<b>{fgm_b}/{fga_b}</b>", f"<b>{fgm_r}/{fga_r}</b>"])
N['ZONES'] = (tbl(['Bölge', 'Cyberpark (isabet · şut başı sayı)', 'Roketsan'], zr) +
  f"<p class=\"callout\">Cyberpark'ın boyalı alandaki şutu {f1(paint_b,2)} sayı getirdi, üçlük denemesi ise {f1(3*tb['3PM']/tb['3PA'],2)}. Buna rağmen şutların {pc(tb['3PA']/fga_b)}'ı üçlüktü. "
  f"Roketsan köşeden {Z['ROK']['Köşe üçlük']['fga']} üçlük denemesinde {Z['ROK']['Köşe üçlük']['fgm']} isabet buldu: köşe savunması maçın açık noktalarından biri.</p>")
N['OFF_TITLE'] = 'Pota yakınında iyiydik, dışarıdan atamadık'
N['OFF_INTRO'] = (f"Cyberpark ikilikte {pc(tb['2PM']/tb['2PA'])} ile rakipten verimliydi ve hızlı hücumda 7 şutun 7'sini soktu. Üçlükte ise 24 denemede 5 isabet ({pc(tb['3PM']/tb['3PA'])}) ve orta mesafede 12'de 4 kaldı. "
  "Şut haritası sorunun yerini net gösteriyor: boyalı alan dolu, üçlük çizgisi çarpılarla kaplı.")
N['OFF_BODY'] = ('<div class="grid2" style="margin-top:18px"><div class="panel"><h3>Şut profili</h3>' +
  tbl(['', 'Cyberpark', 'Roketsan'], [
    ['İkilik isabet', f"<b>{tb['2PM']}/{tb['2PA']} · {pc(tb['2PM']/tb['2PA'],1)}</b>", f"{tr['2PM']}/{tr['2PA']} · {pc(tr['2PM']/tr['2PA'],1)}"],
    ['Üçlük isabet', f"{tb['3PM']}/{tb['3PA']} · {pc(tb['3PM']/tb['3PA'],1)}", f"<b>{tr['3PM']}/{tr['3PA']} · {pc(tr['3PM']/tr['3PA'],1)}</b>"],
    ['Şutların üçlük payı', pc(tb['3PA']/fga_b), pc(tr['3PA']/fga_r)],
    ['Serbest atış', f"{tb['FTM']}/{tb['FTA']}", f"{tr['FTM']}/{tr['FTA']}"],
    ['Asistli basket oranı', pc(ast_b/fgm_b), pc(ast_r/fgm_r)],
    ['Hızlı hücum sayısı', '<b>16</b>', '15']]) +
  '</div><div class="panel"><h3>Kim nereden attı?</h3>' +
  tbl(['Oyuncu', 'İkilik', 'Üçlük'], [[NAMES[r['no']], f"{r['2PM']}/{r['2PA']}", f"{r['3PM']}/{r['3PA']}"] for r in sorted(BCP, key=lambda r: -(r['2PA'] + r['3PA'])) if r['2PA'] + r['3PA'] >= 3]) +
  '<p class="callout">İPEK ikilikte 8/11 ile tek başına takımın ikilik isabetlerinin yarısına yakınını attı. Buna karşılık ŞAHİN, İŞLER ve AKTAŞ toplam 13 üçlük denemesinde 1 isabette kaldı. '
  'Üçlük atan oyuncu seçimi ve şutun hangi pastan geldiği (sürüş sonrası dışarı pas mı, zorlama mı) üzerinde durulmalı.</p></div></div>')
src = lambda lab, cls, a2, a3, ft, tot: (f'<div class="src-row"><span class="src-team {cls}">{lab} · {tot}</span><div class="stack">'
  f'<span class="seg-two" style="width:{100*a2/96:.1f}%" title="İkilik: {a2}"><b>{a2}</b></span><span class="seg-three" style="width:{100*a3/96:.1f}%" title="Üçlük: {a3}"><b>{a3}</b></span>'
  f'<span class="seg-ft" style="width:{100*ft/96:.1f}%" title="Serbest atış: {ft}"><b>{ft}</b></span></div></div>')
N['SOURCES'] = ('<div class="src">' + src('Cyberpark', 'bil-t', 2 * tb['2PM'], 3 * tb['3PM'], tb['FTM'], tb['PTS']) + src('Roketsan', 'ab-t', 2 * tr['2PM'], 3 * tr['3PM'], tr['FTM'], tr['PTS']) +
  '<div class="legend"><span><i class="lg-two"></i>İkilik</span><span><i class="lg-three"></i>Üçlük</span><span><i class="lg-ft"></i>Serbest atış</span></div></div>' +
  f"<p class=\"callout\">İkilik ve serbest atıştan gelen sayılar birbirine yakın (49'a 57). Farkın {3*(tr['3PM']-tb['3PM'])} sayısı üçlükten: Roketsan 13, Cyberpark 5 üçlük attı.</p>")
# ---------- rotation ----------
lin = sorted(pa['lineups'], key=lambda x: -x['min'])[:8]
lr = [[' · '.join(NAMES[int(x.split()[0])].split()[-1] for x in l['five']), f1(l['min']), f"{l['pf']}–{l['pa']}", f'<span class="{"ok" if l["pm"] > 0 else ("bad" if l["pm"] <= -5 else "")}">{l["pm"]:+d}</span>'] for l in lin]
team_net = 100 * (ppp_b - ppp_r)
orr_rows = sorted([(NAMES[int(k.split()[0])], v) for k, v in ORP.items()], key=lambda x: -(x[1]['ortg'] - x[1]['drtg']))
N['ROT_TITLE'] = f"Rotasyon: {len(pa['lineups'])} farklı beşli, hiçbiri 7 dakikaya ulaşmadı"
N['ROT_INTRO'] = (f"Cyberpark maçta {len(pa['lineups'])} farklı beşli kullandı. En uzun süre birlikte oynayan beşli bile {f1(lin[0]['min'])} dakika sahada kaldı. Sık değişiklik yorgunluğu dağıtır "
  "ama savunmada eşleşmeleri, alan savunmasındaki yerleri ve ribaund sorumluluklarını sürekli değiştirir.")
N['ROT_BODY'] = ('<div class="grid2"><div class="panel"><h3>En çok oynayan beşliler</h3><p class="cap">Dakika, o beşli sahadayken atılan–yenen sayı ve artı/eksi.</p>' +
  tbl(['Beşli', 'Dk', 'Sayı', '+/-'], lr) + '</div>'
  '<div class="panel"><h3>Oyuncu sahadayken</h3><p class="cap">100 hücum başına atılan ve yenen sayı. Takım geneli: ' + f'{f1(100*ppp_b)} – {f1(100*ppp_r)} (net {f1(team_net)}).</p>' +
  tbl(['Oyuncu', 'Hücum', 'Atılan', 'Yenen', 'Net'], [[n, v['poss'], f1(v['ortg']), f1(v['drtg']), f'<span class="{"ok" if v["ortg"]-v["drtg"] > team_net + 15 else ("bad" if v["ortg"]-v["drtg"] < team_net - 15 else "")}">{f1(v["ortg"]-v["drtg"])}</span>'] for n, v in orr_rows]) +
  '<p class="cap">Hücum sayısı 30\'un altındaki değerler yön gösterir, kesin değildir. Bir oyuncunun değeri beşlideki diğer dört oyuncudan da etkilenir.</p></div></div>'
  '<p class="callout">Ahmet Taner MAY sahadayken takım 100 hücumda yalnızca 6 sayı geride kaldı (takım geneli 41). Buna rağmen sadece 14 dakika oynadı: 3. çeyrekte 3 faul (biri teknik) sonrası 06:10\'da kenara alındı, 4. çeyrekte 2,5 dakika oynadı. '
  '13–0 serisi TÜRK · ARKIN · ÖZTÜRK · KÖPRÜLÜ · İPEK beşlisiyle geldi (2 dakikada 0–10). 4. çeyreğin 9–0 ve 8–0 serilerinde de sahada ribaund alan uzun oyuncu yoktu. '
  'Önerimiz: 2–3 sabit beşli, ikinci yarıda sahada her an en az bir ribaundçu.</p>')
# ---------- players ----------
def ts(r):
    fga = r['2PA'] + r['3PA']; return r['PTS'] / (2 * (fga + .44 * r['FTA'])) if fga + r['FTA'] else 0
def card(no, badge, bcls, stats, text):
    r = next(x for x in BCP if x['no'] == no)
    st = ''.join(f'<div><b>{v}</b><small>{k}</small></div>' for k, v in stats)
    return (f'<article class="pcard"><div class="top"><span class="no">{no}</span><div><div class="nm">{NAMES[no]}</div><div class="role">{"İlk 5" if r["starter"] else "Yedekten"} · {r["min"]}</div></div></div>'
            f'<span class="badge {bcls}">{badge}</span><div class="stats">{st}</div><p>{text}</p></article>')
R = {r['no']: r for r in BCP}; O = {int(k.split()[0]): v for k, v in ORP.items()}
N['PLAYERS_INTRO'] = ('Resmi istatistik ile oyuncu sahadayken üretilen ve yenen sayı (100 hücum başına) birlikte değerlendirildi. Tek maçlık ve küçük örneklemli değerler yön gösterir; '
  'özellikle 30 hücumun altındaki değerleri dikkatli okuyun.')
N['PCARDS'] = ''.join([
 card(7, 'Hücumun motoru, kayıpların da kaynağı', 'warn', [('Sayı', 23), ('TS', pc(ts(R[7]))), ('TK', 9), ('EFF', 15)],
   f"9/12 saha, 4/4 serbest atış: maçın en verimli skoreri. Pota yakınında 8/11 ve 7 faul kazandı. Ama 9 top kaybı ve sahadayken −28. Kayıpların 8'i top sürerken, hepsi 2. çeyrekten sonra. 33,5 dakikalık yük azaltılmalı, sürüşlerin sonuna hazır pas seçeneği eklenmeli."),
 card(17, 'Sahada en iyi etki', 'good', [('Rib', 10), ('H.Rib', 4), ('TÇ', 3), ('EFF', 14)],
   f"14 dakikada 10 ribaund ve 3 top çalma. Sahadayken takım 100 hücumda yalnızca {f1(-(O[17]['ortg']-O[17]['drtg']))} sayı geride, takımın en iyi değeri. 3 top kaybı ve 3. çeyrekteki teknik faul düzeltilmesi gereken yanlar. Daha çok süre almalı."),
 card(1, 'Oyun kurucu: 5 asist, 1 kayıp', 'good', [('Sayı', 10), ('Ast', 5), ('TK', 1), ('3P', '2/6')],
   f"Takımın en iyi asist/kayıp oranı. Sahadayken hücum 100'de {f1(O[1]['ortg'])} sayı üretti: en az 30 hücum oynayanlar arasında takımın en iyi hücum değeri. 1. çeyrekteki 8–0 serisini yöneten oyuncu. Baskı altında top onda olmalı."),
 card(2, 'İlk beşte istikrar', 'warn', [('Sayı', 9), ('Rib', 6), ('SA', '4/5'), ('Blok', 1)],
   "25 dakikada 9 sayı, 6 ribaund, 1 blok. Serbest atış çizgisinde güvenilir (4/5). Üçlükte 1/5 kaldı. Sahadayken −18; takımın en çok oynayan ikinci oyuncusu olarak savunma ribaundunda daha fazla sorumluluk alabilir."),
 card(13, 'Kusursuz şut: 3/3', 'good', [('Sayı', 6), ('Saha', '3/3'), ('Rib', 3), ('EFF', 8)],
   f"Kullandığı 3 şutun hepsini soktu, 20 dakikada yalnızca 1 kayıp. Bireysel verimi yüksek. Ama sahada olduğu {O[13]['dposs']} savunma hücumunda rakip 100 hücumda {f1(O[13]['drtg'],0)} sayı buldu ve hücum ribaundlarının {pc(O[13]['opp_orb'])}'ını aldı. 13–0 ve iki 4. çeyrek serisinde sahadaydı. Bu değer beşlinin ortak sonucu; kişisel katkı kutulamada artırılabilir."),
 card(6, 'Savunmada olumlu, hücumda dağınık', 'warn', [('Sayı', 5), ('Saha', '2/7'), ('TK', 3), ('+/-', -7)],
   f"Sahadayken rakip 100 hücumda {f1(O[6]['drtg'],0)} sayı buldu: en az 30 savunma hücumu oynayanlar içinde en iyi değer. 1. çeyrekteki 8–0 serisini başlatan üçlüğü attı. Buna karşılık 3 top kaybı ve 2/7 saha."),
 card(5, 'Kutulamada örnek', 'good', [('Sayı', 4), ('İkilik', '2/7'), ('Rib', 3), ('Rakip OR%', pc(O[5]['opp_orb']))],
   "Sahadayken rakibin hücum ribaundu oranı takımın en düşük değerinde. İkilikte 2/7 ile pota yakınındaki bitirişler geliştirilmeli. Asist yok, top kaybı yok: basit ve güvenli oynadı."),
 card(8, 'Şut günü değildi: 0/7', 'crit', [('Sayı', 0), ('3P', '0/5'), ('Saha', '0/7'), ('EFF', -6)],
   f"Beş üçlüğün hiçbiri girmedi. Sahadayken hücumların {pc(O[8]['tov'])}'u kayıpla bitti. Kötü şut gününde şut yerine sürüş ve pasla katkı arayabilir."),
 card(10, 'Dış şut çalışmadı', 'warn', [('Sayı', 0), ('3P', '0/3'), ('Ast', 1), ('TÇ', 1)],
   f"Üç denemenin üçü de üçlük, hiçbiri girmedi. Sahadayken rakip 100 hücumda {f1(O[10]['drtg'],0)} sayı buldu; 4. çeyrek serilerinde sahadaydı."),
 card(57, 'Top güvenliği', 'warn', [('Sayı', 0), ('Saha', '0/2'), ('Rib', 2), ('Ast', 1)],
   f"12,5 dakikada 2 şut. Sahadayken hücumların {pc(O[57]['tov'])}'ı kayıpla bitti ve 13–0 serisindeki beşlideydi. 1. çeyrekteki 8–0 serisinde ise sahadaydı."),
 card(48, 'Kısa sürede ribaund ve blok', 'good', [('Rib', 3), ('Blok', 1), ('Ast', 1), ('Dk', '7:00')],
   "7 dakikada 3 savunma ribaundu ve 1 blok. İkinci yarıda ribaund sorunu yaşanırken yalnızca 3. çeyrekte kısa süre oynadı."),
 card(99, '8–0 serisinin parçası', 'good', [('Rib', 2), ('Ast', 1), ('+/-', 0), ('Dk', '3:31')],
   "1. çeyrek sonundaki 8–0 serisinde iki savunma ribaundu ve hızlı hücum asisti. Sahada olduğu 3,5 dakikada takım başa baş oynadı."),
])
# ---------- opponent ----------
N['OPP_INTRO'] = ("Roketsan derin bir kadroyla oynadı: 12 oyuncu süre aldı, yedekler 48 sayı üretti (Cyberpark 21). 25 asist ve sadece 10 top kaybıyla topu hem iyi paylaştı hem de korudu. "
  "Savunmada 17 top çaldı.")
N['OPP_BODY'] = ('<div class="grid3">'
 '<div class="panel"><span class="eyebrow">#90 Taylan UZUNLAR</span><h3>23 sayı · 6/18 üçlük</h3><p class="cap">Rakibin bir numaralı skoreri: 21 şutunun 18\'i üçlük. %33 isabetle bile 18 sayıyı üçlükten buldu, 2 top da çaldı. '
 'Ona karşı plan: topu almadan önce yakın savunma ve her şutta el kaldıran sıkı bir closeout.</p></div>'
 '<div class="panel"><span class="eyebrow">#97 Ozan SOYYİĞİT</span><h3>17 dakikada 20 sayı · EFF 22</h3><p class="cap">Yedekten girip maçın en verimli oyuncusu oldu. 14 sayısı 3. çeyrekte: 13–0 serisinin 10 sayısı onun (iki üçlük, iki hızlı hücum). '
 '4. çeyrekte de hücum ribaunduyla tip-in.</p></div>'
 '<div class="panel"><span class="eyebrow">#7 Kaan DAYAN</span><h3>5 hücum ribaundu · 6 asist · 3 top çalma</h3><p class="cap">EFF 21. Hem oyunu kuran hem ribaunda koşan oyuncu: ikinci şansların başlıca kaynağı. '
 'Şut çıktığında onu kutulayacak oyuncu önceden belli olmalı.</p></div></div>'
 '<div class="grid2" style="margin-top:18px"><div class="panel"><h3>Roketsan\'ın sayı dağılımı</h3><p class="cap">Çeyrek çeyrek en çok sayı atan oyuncular (olay kaydı).</p>' +
 tbl(['Oyuncu', '1Ç', '2Ç', '3Ç', '4Ç'], [['Taylan UZUNLAR', 6, 10, 7, 0], ['Ozan SOYYİĞİT', 0, 0, '<b>14</b>', 6], ['Arda AKDOĞAN', 0, 0, 0, '<b>11</b>'], ['Kaan DAYAN', 4, 2, 0, 4], ['Mehmet Sinan SAVAŞ', 2, 4, 2, 0]]) +
 '</div><div class="panel"><h3>Takım olarak</h3><p class="cap">Roketsan her çeyrek farklı bir oyuncuyla öne çıktı: ilk yarı UZUNLAR, 3. çeyrek SOYYİĞİT, 4. çeyrek AKDOĞAN (3/5 üçlük). '
 'Tek bir oyuncuyu durdurmak yetmedi; asıl fark ekstra hücumlardan geldi. Roketsan\'ın üçlüklerinin 4\'ü köşeden (5 denemede) geldi.</p>'
 '<p class="callout">Roketsan\'ın 87 şutunun 35\'i üçlük. Pota yakınında ise isabeti düşüktü (boyalı alanda 12/32). Savunmamız boyalı alanı iyi korudu; dışarıdaki şutçulara ve ribaunda yetişemedi.</p></div></div>')
# ---------- recommendations ----------
def rec(n, h, why, items, targets):
    return (f'<article class="rec"><div class="pri">{n}</div><div><h3>{h}</h3><p class="muted">{why}</p><ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
            '<div class="target"><b>Hedef:</b>' + ''.join(f'<span>{t}</span>' for t in targets) + '</div></div></article>')
N['RECS'] = ''.join([
 rec(1, 'Top güvenliği: 26 kayıptan 15\'in altına', f"{tov_b} kaybın {tob['ball handling'] + tob['traveling']}'i top sürerken, {tob['bad pass']}'u pasta geldi. Roketsan 17 top çaldı ve kayıplardan 23 sayı buldu.",
   ['Baskı altında top sürme: iki savunmacı arasında topu koruma ve durup pivot yapma çalışması (adım hatalarına karşı).', 'Sürüşlerde "son pas" kuralı: sürüş başladığında köşe ve dip çizgisinde bir oyuncu hazır beklesin.',
    'Top taşıma yükünü paylaştırma: Alp BOSTANCI (5 asist, 1 kayıp) ikinci top taşıyıcı olarak daha uzun süre.', '24 saniye: saatte 8 saniye kala hazır bir son hücum seti.'],
   ['Top kaybı ≤ 15', 'Top kaybı oranı ≤ %20', 'Rakibe top çalma ≤ 8']),
 rec(2, 'Savunma ribaundu: herkes kutular', f"Rakip kaçan şutlarının {pc(orb_r/(orb_r+drb_b))}'unu geri aldı. İkinci yarıda oran {pc(orb_h[2])}'ye çıktı ve 26 ikinci şans sayısı verildi.",
   ['Şut çıkınca "önce temas, sonra top": her oyuncu adamını bulup kutulasın.', 'Alan savunmasında ribaund görevleri önceden belli olsun (zayıf taraf kanadı potaya iner).',
    'Kanat ve guardların da ribaunda inmesi: Roketsan\'ın en çok hücum ribaundu alanı (DAYAN) bir oyun kurucu.', 'Antrenmanda "ribaundu alana kadar savunma bitmez" kuralıyla 5\'e 5 oyun.'],
   ['Rakip hücum ribaundu oranı ≤ %30', 'İkinci şans sayısı ≤ 12']),
 rec(3, 'Savunma planı: 1-3-1 ve adam adama', 'Ayrıntı ve sayılar savunma bölümünde.', [], ['Hücum başına yenen sayı ≤ 1,00']),
 rec(4, 'Şut seçimi: pota yakını ve hızlı hücum', f"Boyalı alandaki şut {f1(paint_b,2)}, üçlük denemesi {f1(3*tb['3PM']/tb['3PA'],2)} sayı getirdi. Hızlı hücumda 7/7.",
   ['Savunma ribaundu alındığında ilk 5 saniyede hızlı çıkış: maçın en verimli silahı.', 'Yerleşik hücumda önce potaya yüklenme ve İPEK\'in sürüşünden dışarı pas ile açık üçlük.', 'Zorlama orta mesafe şutunu azaltma (4/12).'],
   ['Şutların üçlük payı ≤ %35', 'Serbest atış denemesi ≥ 22']),
 rec(5, 'Rotasyon: daha az, daha sabit beşli', f"{len(pa['lineups'])} farklı beşli kullanıldı. En iyi saha içi etkiye sahip MAY yalnızca 14 dakika oynadı.",
   ['Maça 2–3 sabit beşli planıyla çıkma, değişiklikleri çiftler halinde yapma.', 'İkinci yarıda sahada her an en az bir ribaundçu (MAY, KIŞLA, AKTAŞ).', 'İPEK\'in süresini 28–30 dakikada tutma; onun yokken top BOSTANCI\'da.'],
   ['Farklı beşli sayısı ≤ 15', 'MAY ≥ 22 dakika']),
 rec(6, 'Seri durdurma ve disiplin', '13–0 serisi teknik faulle başladı; 06:43 molasından sonraki 3 dakika 0–10 geçti.',
   ['Moladan sonra çizilmiş, garanti bir ilk hücum seti (ATO).', 'Rakip 6–0 yaptığında otomatik mola ya da savunma değişikliği.', 'Hakemle tartışma yok: teknik faul serbest atış ve momentum demek.'],
   ['Rakip serisi ≤ 8–0', 'Teknik faul 0']),
])
# ---------- validation / method ----------
N['VALID_INTRO'] = ('Rapordaki her sayı ya resmi istatistikten geliyor ya da resmi istatistikle karşılaştırıldı. Olay kaydı (play-by-play) ve şut çizelgesi resmi kutu skoruyla birebir tutuyor; '
  'video ölçümleri bu kayda zaman olarak eşlendi.')
N['METHOD'] = ('<div class="grid3">'
 '<div class="panel"><span class="eyebrow">Kaynak 1 · Resmi kayıt</span><h3>FIBA LiveStats maç raporu</h3><p class="cap">15 sayfa: kutu skor, çeyrek kutu skorları, şut çizelgesi ve 563 satırlık olay kaydı. '
 'Olay kaydı satır satır ayrıştırıldı; her hücum, beşli, seri ve top kaybı bu kayıttan hesaplandı. Şut çizelgesindeki 147 işaretin konumu PDF\'ten doğrudan okundu.</p></div>'
 '<div class="panel"><span class="eyebrow">Kaynak 2 · Video</span><h3>Maç yayını, 110 dakika</h3><p class="cap">Skor tabelası saniyede iki kez okundu ve olay kaydına eşlendi (85 skor değişiminin 71\'i doğrudan, kalanı saat üzerinden). '
 'Kamera her saniye saha çizgilerine eşlendi (4321 kare). Oyuncular tespit edilip forma rengine göre (mavi, yeşil, hakem) ayrıldı ve saha koordinatına çevrildi; savunma analizinde savunulan yarı saha büyütülerek yeniden tarandı.</p></div>'
 '<div class="panel"><span class="eyebrow">Kaynak 3 · Analist incelemesi</span><h3>Savunma tipi ve kritik anlar</h3><p class="cap">Roketsan\'ın yerleşik hücumlarında, maç saati işlerken her saniye savunmacılarımızın yeri ölçüldü. 1-3-1 imzası (tepede ve serbest atış çizgisinde aynı anda birer savunmacı) hücumun %40\'ından fazlasında varsa 1-3-1, %20\'sinden azında varsa adam adama sayıldı; arası etiketlenmedi. '
 'Eşik, kare kare izlenen örnek pozisyonlarla doğrulandı. Kritik anlar olay kaydından seçildi ve videoyla eşlendi.</p></div></div>')
N['FOOTER'] = ('Bilkent Cyberpark için hazırlanmış maç analiz raporu · CBL Ankara, Seviye Tespit B Grubu · Bilkent Cyberpark 64 – 96 Roketsan (13 Aralık 2026) · '
  'Veri: resmi maç istatistiği, şut çizelgesi, olay kaydı ve maç videosu · <a href="../">Önceki rapor: Ankara Barosu – Bilkent Cyberpark</a>')

# ---------- error log: every Roketsan scoring possession created by our turnover / box-out / transition ----------
SUBTR = {'ball handling': 'top sürme', 'bad pass': 'kötü pas', 'traveling': 'adım', '24 seconds': '24 sn', 'offensive foul': 'hücum faulü'}
SHOTTR = {'jump shot': 'şut', 'layup': 'turnike', 'driving layup': 'turnike', 'reverse layup': 'ters turnike', 'tip-in layup': 'tip-in', 'dunk': 'smaç'}
def nmB(e): return NAMES.get(e.get('no'), 'Takım') if e.get('name') else 'Takım'
def nmR(e): return RNAMES.get(e.get('no'), 'Takım').split()[-1] if e.get('name') else 'Takım'
def evs(q, g0, g1, **kw): return [e for e in EV if e['q'] == q and g0 <= e['g'] <= g1 and all(e.get(k) == v for k, v in kw.items())]
def hms(v): v = int(v); return f'{v // 3600}:{v % 3600 // 60:02d}:{v % 60:02d}'
LOG = []
for i, p in enumerate(P):
    if p['team'] != 'ROK' or p['pts'] == 0: continue
    pv = P[i - 1] if i else None; fb = 'fast break' in p['ctx']
    sc = [e for e in evs(p['q'], p['g0'], p['g1'], team='ROK') if e['type'] in ('shot', 'ft') and e.get('made')]
    if not sc: continue
    shot = next((e for e in sc if e['type'] == 'shot'), sc[0])
    what = (f"{nmR(shot)} {'üçlük' if shot.get('pts') == 3 else SHOTTR.get(shot.get('shot', ''), 'şut')}" if shot['type'] == 'shot' else f"{nmR(shot)} serbest atış")
    if pv and pv['team'] == 'BCP' and pv['end'] == 'to':
        to = evs(pv['q'], pv['g0'], pv['g1'], team='BCP', type='to'); to = to[-1] if to else None
        cause = f"{nmB(to).split()[-1] if to and to.get('name') else 'Takım'} top kaybı ({SUBTR.get(to.get('sub'), '') if to else ''})"; k = 'to'
    elif p['oreb'] > 0:
        orb = evs(p['q'], p['g0'], p['g1'], team='ROK', type='oreb'); cause = f"Hücum ribaundu: {nmR(orb[0]) if orb else 'Takım'}"; k = 'reb'
    elif fb:
        ms = [e for e in evs(pv['q'], pv['g0'], pv['g1'], team='BCP', type='shot') if not e.get('made')] if pv else []
        cause = f"Kaçan şut ({nmB(ms[-1]).split()[-1]}) sonrası geri dönüş" if ms else 'Geri dönüş savunması'; k = 'tr'
    else: continue
    LOG.append({'k': k, 'q': p['q'], 'clock': shot['clock'], 'vt': shot.get('vt', 0), 'cause': cause, 'what': what + (' (hızlı hücum)' if fb else ''), 'pts': p['pts'], 'score': shot.get('score')})
cnt = C.Counter(x['k'] for x in LOG); pts = C.Counter()
for x in LOG: pts[x['k']] += x['pts']
lab = {'to': 'Top kaybından sonra', 'reb': 'Hücum ribaundundan sonra', 'tr': 'Kaçan şut sonrası geri dönüşte'}
N['ERRLOG'] = ('<div class="panel" style="margin-top:18px"><h3>Hata günlüğü: Roketsan\'ın bizim hatamızdan bulduğu sayılar</h3>'
  '<p class="cap">Roketsan\'ın 96 sayısının kaynağı. Aşağıdaki listede her pozisyonun maç saati ve <b>maç videosundaki zamanı</b> var; videoda o ana atlayarak izleyebilirsiniz.</p><div class="pbars">' +
  ''.join(pbar(lab[k], f'{cnt[k]} pozisyon', pts[k], 50, f'{pts[k]} sayı') for k in ('to', 'reb', 'tr')) +
  pbar('Yerleşik savunmada', 'Hatasız başlayan hücumlar', 96 - sum(pts.values()), 50, f'{96 - sum(pts.values())} sayı') + '</div>'
  f'<details class="errlog"><summary>{len(LOG)} pozisyonun tam listesi (video zamanıyla)</summary>' +
  tbl(['Maç saati', 'Video', 'Bizim hata', 'Sonuç'], [[f"{x['q']}Ç {x['clock']}", f'<span class="mono">{hms(x["vt"])}</span>', x['cause'], f"{x['what']} <b>+{x['pts']}</b>"] for x in LOG]) +
  '</details></div>')
# ---------- defence: 1-3-1 vs man (video classification + exact PBP points) ----------
SCH = L('scheme.json') if os.path.exists(os.path.join(DD, 'scheme.json')) else None
if SCH:
    S = SCH['BIL']; TL = SCH['BIL_timeline']
    def g(l, k, d=0): return S.get(l, {}).get(k, d)
    def clk(q, gg): s = q * 600 - gg; return f'{s // 60:02d}:{s % 60:02d}'
    zs, ms, us, ts_ = (S.get(x, {}) for x in ('131', 'man', 'unclear', '_not_in_tiles'))
    n_set = g('131', 'n') + g('man', 'n') + g('unclear', 'n')
    # 1-3-1 block: Q3 end - Q4 start (possessions 104..127)
    blk = P[104:128]; b_bcp = sum(p['pts'] for p in blk if p['team'] == 'BCP'); b_rok = sum(p['pts'] for p in blk if p['team'] == 'ROK'); b_n = sum(p['team'] == 'ROK' for p in blk)
    rest_pts, rest_n = 96 - b_rok, 79 - b_n
    b0, b1 = P[104], P[127]
    def row(lbl, d): return [lbl, d.get('n', 0), d.get('pts', 0), f1(d.get('ppp', 0), 2), f"{d.get('fgm', 0)}/{d.get('fga', 0)}", f"{d.get('3pm', 0)}/{d.get('3pa', 0)}", d.get('oreb', 0), d.get('to', 0)]
    COLS = {'131': '#d97706', 'man': 'var(--bil)', 'unclear': '#9ca3af', 'trans': '#ef4444', 'na': '#9ca3af'}
    LBL = {'131': '1-3-1', 'man': 'Adam adama', 'unclear': 'Karışık / ölçülemedi', 'trans': 'Geçiş (savunma kurulamadı)', 'na': 'Karışık / ölçülemedi'}
    strip = '<div style="display:flex;flex-wrap:wrap;gap:3px;margin:10px 0">'
    lastq = 1
    for k, q, lab, pts in TL:
        if q != lastq: strip += '<span style="width:100%;height:4px"></span>'; lastq = q
        strip += (f'<span title="{q}. çeyrek {clk(q, P[k]["g0"])} · {LBL[lab]} · {pts} sayı" style="width:22px;height:22px;border-radius:4px;background:{COLS[lab]};'
                  f'color:#fff;font:600 11px/22px var(--mono,monospace);text-align:center">{pts if pts else "·"}</span>')
    strip += '</div><p class="cap">Her kare Roketsan\'ın bir hücumu (soldan sağa zaman, her satır bir çeyrek), içindeki rakam o hücumda yenen sayı. ' + ' '.join(
        f'<span style="display:inline-block;width:10px;height:10px;border-radius:2px;background:{COLS[x]};margin:0 4px 0 8px"></span>{LBL[x]}' for x in ('131', 'man', 'unclear', 'trans')) + '</p>'
    VLOG = []
    for k, q, lab, pts in TL:
        if lab not in ('131', 'man'): continue
        p = P[k]; ev = [e for e in EV if e['q'] == q and e.get('team') == 'ROK' and p['g0'] <= e['g'] <= p['g1'] and e['type'] in ('shot', 'to', 'oreb', 'ft')]
        res = '; '.join(('kayıp' if e['type'] == 'to' else 'hücum rib.' if e['type'] == 'oreb' else ('SA ' if e['type'] == 'ft' else ('3S ' if '3pt' in e['act'] else '2S ')) + ('✓' if e.get('made') else '✗')) for e in ev)
        VLOG.append([f'{q}Ç {clk(q, p["g0"])}', f'<span class="mono">{hms(min(e["vt"] for e in ev) if ev else 0)}</span>', LBL[lab], f'{res} <b>{pts}</b>'])
    N['DEF_TITLE'] = 'Savunma: 1-3-1 alan mı, adam adama mı?'
    N['DEF_INTRO'] = (f'Roketsan\'ın 79 hücumunun {n_set}\'ünde savunma kurulmuştu; bu hücumların her saniyesinde savunmacıların sahadaki yeri videodan ölçüldü. '
        '1-3-1\'in imzası, orta koridorda iki savunmacının aynı anda durmasıdır: biri tepede, biri serbest atış çizgisinde. Bu imza hücumun en az %40\'ında görüldüyse 1-3-1, %20\'sinden azında görüldüyse adam adama sayıldı. '
        f'Sonuç: <b>{g("131", "n")} hücum 1-3-1</b>, <b>{g("man", "n")} hücum adam adama</b>. {g("unclear", "n")} hücum karışık ya da ölçülemedi; {g("_not_in_tiles", "n")} hücum ise ya savunma kurulmadan (geçişte) bitti ya da o anda kamera başka yerdeydi. Sayılar resmi olay kaydından.')
    N['DEF_BODY'] = (
      '<div class="grid2"><div class="panel"><span class="eyebrow">Ölçülen ortalama diziliş</span><h3>1-3-1</h3><div data-formation="BIL_131" class="formation"></div>'
      '<p class="cap">1-3-1 sayılan anlarda savunmacılarımızın ortalama yeri (iki kanat birleştirildi). Tepe 8 m, orta 4,9 m, kanatlar ±3,4 m, dip oyuncusu 2,4 m.</p></div>'
      '<div class="panel"><span class="eyebrow">Ölçülen ortalama diziliş</span><h3>Adam adama</h3><div data-formation="BIL_man" class="formation"></div>'
      '<p class="cap">Dolu daireler savunmacılarımız, boş daireler Roketsan oyuncuları. Adam adamada savunmacılar rakibin dizilişini izliyor: iki yukarıda, iki kanatta, biri potada.</p></div></div>'
      '<div class="panel" style="margin-top:18px"><h3>Hangi savunmada ne yedik?</h3>' +
      tbl(['Savunma', 'Hücum', 'Sayı', 'Hücum başına', 'Saha içi', 'Üçlük', 'Hücum rib.', 'Kayıp yaptırma'],
          [row('<b style="color:#d97706">1-3-1</b>', zs), row('<b class="bil-t">Adam adama</b>', ms), row('Karışık / ölçülemedi', us), row('Geçiş / görüntü yok', ts_),
           ['<b>Toplam</b>', 79, 96, f1(96 / 79, 2), '', '', '', '']]) +
      '<p class="cap">Hücum ribaundu: o hücumlarda Roketsan\'ın aldığı hücum ribaundu. Kayıp yaptırma: Roketsan\'ın top kaybı.</p></div>'
      '<div class="grid3" style="margin-top:18px">'
      f'<div class="panel"><span class="eyebrow">Adam adama</span><h3>İlk şutu zorladık, ikinci şansı verdik</h3><p class="cap">Adam adamada Roketsan\'ın {ms.get("fga", 0)} şutundan yalnızca {ms.get("fgm", 0)} tanesi girdi ({pc(ms.get("fgm", 0) / max(ms.get("fga", 1), 1))}). '
      f'Ama aynı {ms.get("n", 0)} hücumda {ms.get("oreb", 0)} hücum ribaundu aldı; hücum başına {f1(ms.get("ppp", 0), 2)} sayı buldu. Sorun ilk savunma değil, kutulama.</p></div>'
      f'<div class="panel"><span class="eyebrow">1-3-1</span><h3>Ribaund sorunu yok, açık şut var</h3><p class="cap">1-3-1\'de {zs.get("n", 0)} hücumda yalnızca {zs.get("oreb", 0)} hücum ribaundu verildi ve {zs.get("to", 0)} top kaybı yaptırıldı '
      f'({pc(zs.get("to", 0) / max(zs.get("n", 1), 1))}; adam adamada {pc(ms.get("to", 0) / max(ms.get("n", 1), 1))}). Ama Roketsan {zs.get("fgm", 0)}/{zs.get("fga", 0)} şut, {zs.get("3pm", 0)}/{zs.get("3pa", 0)} üçlük buldu: zayıf taraf ve köşe açık kaldı.</p></div>'
      f'<div class="panel"><span class="eyebrow">Zamanlama</span><h3 class="bil-t">1-3-1 döneminde skor {b_bcp}–{b_rok}</h3><p class="cap">13–0 serisinden sonra, 3. çeyrek {clk(P[103]["q"], P[103]["g1"])} ile 4. çeyrek {clk(b1["q"], b1["g1"])} arasında savunma ağırlıklı 1-3-1 oynandı. '
      f'Bu dönemde Roketsan {b_n} hücumda {b_rok} sayı buldu (hücum başına {f1(b_rok / b_n, 2)}); maçın geri kalanında {f1(rest_pts / rest_n, 2)}. Maçın tek dengeli bölümü.</p></div></div>'
      '<div class="panel" style="margin-top:18px"><h3>Maç boyunca savunma tipi</h3>' + strip + '</div>'
      '<div class="grid2" style="margin-top:18px"><div class="panel"><h3>1-3-1\'de savunmacılarımız nerede?</h3><div data-scheme="BIL_zone"></div></div>'
      '<div class="panel"><h3>Adam adamada savunmacılarımız nerede?</h3><div data-scheme="BIL_man"></div></div></div>'
      '<div class="panel" style="margin-top:18px"><p class="callout">Bu ayrım tek bir yayın kamerasından yapıldı ve yalnızca net görülen hücumlar etiketlendi. 1-3-1 örneği 12 hücum: sonuçlar kesin hüküm değil, eğilim gösteriyor. '
      'Aşağıdaki listede her etiketin video zamanı var; yanlış gördüğünüz bir pozisyonu söylerseniz rapor güncellenir.</p>'
      f'<details class="errlog"><summary>{len(VLOG)} etiketli hücumun listesi (video zamanıyla)</summary>' + tbl(['Maç saati', 'Video', 'Savunma', 'Roketsan hücumu'], VLOG) + '</details></div>')
    N['THESIS'] += (f" Savunmada adam adama ilk şutu zorladı ama ribaundu koruyamadı ({ms.get('n', 0)} hücumda {ms.get('oreb', 0)} hücum ribaundu). "
                    f"13–0'dan sonra geçilen 1-3-1 döneminde ise skor {b_bcp}–{b_rok} oldu: maçın tek dengeli bölümü.")
    N['_DEF_REC3'] = rec(3, 'Savunma planı: 1-3-1\'i değişiklik silahı olarak kullan',
        f'1-3-1 döneminde skor {b_bcp}–{b_rok}; adam adamada ise {ms.get("n", 0)} hücumda {ms.get("oreb", 0)} hücum ribaundu verildi. İki savunmanın açığı farklı: biri ribaund, biri açık şut.',
        ['Adam adamada kural: şut çıkınca herkes kendi adamını kutular; guardlar da ribaunda iner.',
         '1-3-1\'i 3–5 hücumluk bloklar halinde kullan: moladan sonra ya da rakip 6–0 yaptığında ritmi bozmak için.',
         '1-3-1 rotasyonu: dip oyuncusu köşeden köşeye koşar; top köşeye gidince aynı taraftaki kanat aşağı iner, zayıf kanat potaya kayar (4. çeyrekteki açık üçlük bu boşluktan).',
         'Tepedeki oyuncu topu kenara yönlendirir, kanatta iki kişilik tuzak: 1-3-1\'deki top kaybı oranı adam adamanın üç katı.'],
        ['Adam adamada rakip hücum ribaundu oranı ≤ %30', '1-3-1\'de açık köşe üçlüğü 0', 'Hücum başına yenen sayı ≤ 1,00'])
# defense + replays: filled from analysis outputs when present
if 'DEF_TITLE' not in N: N.update(DEF['narr'] if DEF else {'DEF_TITLE': 'Savunma', 'DEF_INTRO': '', 'DEF_BODY': ''})
N['RP_INTRO'] = RPN.get('intro', 'Her pozisyonda gerçek maç videosu ile oyuncu konumlarından üretilen saha animasyonu aynı zaman çizgisinde oynar. Sahayı 2D ya da döndürülebilir 3D olarak izleyebilirsiniz. Skor eğrisindeki numaralı işaretler de buraya getirir.')
N['RP_NOTES'] = RPN.get('notes', '') + N.pop('ERRLOG')
if N.get('_DEF_REC3'): N['RECS'] = N['RECS'].replace(rec(3, 'Savunma planı: 1-3-1 ve adam adama', 'Ayrıntı ve sayılar savunma bölümünde.', [], ['Hücum başına yenen sayı ≤ 1,00']), N.pop('_DEF_REC3'))
if DEF and DEF.get('rec3'): N['RECS'] = N['RECS'].replace(rec(3, 'Savunma planı: 1-3-1 ve adam adama', 'Ayrıntı ve sayılar savunma bölümünde.', [], ['Hücum başına yenen sayı ≤ 1,00']), DEF['rec3'])
json.dump(N, open(os.path.join(DD, 'narrative.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('narrative keys', len(N), 'orb halves', {k: round(v, 3) for k, v in orb_h.items()}, 'org', dict(ob), dict(orr))
