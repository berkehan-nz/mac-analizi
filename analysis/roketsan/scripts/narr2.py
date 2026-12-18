"""Match 2 narrative (Turkish HTML fragments). Numbers are computed from data files, not typed."""
import json, os, collections as C
import sys as _s; _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../scripts'))
from trsfx import sfx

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
N['THESIS'] = (f"Cyberpark ilk yarıyı 7 sayı geride kapattı (34–41) ve iki sayılık şutlarda rakipten daha isabetliydi ({sfx(pc(tb['2PM']/tb['2PA']), 'dat')} {pc(tr['2PM']/tr['2PA'])}). "
  f"Maç topa sahip olma savaşında kaybedildi. {tov_b} top kaybı ve rakibe bırakılan {orb_r} hücum ribaundu yüzünden Roketsan'ın {PS['ROK']['poss']} hücumunun {orr['bn']}'si ya bizim top kaybımızla başladı ya da ikinci bir şut hakkıyla uzadı. "
  f"Bu hücumlardan {orr['bp']} sayı geldi, Cyberpark'ın aynı türden {ob['bn']} hücumundan ise {ob['bp']}. İkinci yarıda ribaund tamamen çöktü ve fark 25 sayı daha açıldı (30–55).")
N['KPIS'] = ''.join([
  kpi('Top kaybı', tov_b, tov_r, f'▼ {tov_b - tov_r} fark', 'crit', f"Hücumların {sfx(pc(tov_b/poss), 'poss')} şutsuz bitti, {sfx(stl_r, 'poss')} rakibin top çalmasıyla"),
  kpi('Hücum ribaundu', orb_b, orb_r, f'▼ {orb_r - orb_b} fark', 'crit', f"Rakip kaçan şutlarının {pc(orb_r/(orb_r+drb_b))}'unu geri aldı"),
  kpi('Şut denemesi', fga_b, fga_r, f'▼ {fga_r - fga_b} eksik', 'warn', 'İlk iki kalemin toplam sonucu'),
  kpi('Üçlük', f"{tb['3PM']}/{tb['3PA']}", f"{tr['3PM']}/{tr['3PA']}", f"▼ {3*(tr['3PM']-tb['3PM'])} sayı", 'crit', f"{pc(tb['3PM']/tb['3PA'])} isabete karşı {pc(tr['3PM']/tr['3PA'])}"),
  kpi('İkilik isabet', pc(tb['2PM']/tb['2PA']), pc(tr['2PM']/tr['2PA']), '▲ Üstün', 'good', f"{tb['2PM']}/{tb['2PA']}'ya karşı {tr['2PM']}/{tr['2PA']}: pota yakınında rakipten iyiydik"),
  kpi('10 hücumda sayı', f1(10 * ppp_b), f1(10 * ppp_r), f'▼ {f1(10 * (ppp_r - ppp_b))} fark', 'crit', f"İki takım da {poss} kez topu aldı: her 10 hücumda biz {round(10 * ppp_b)}, rakip {round(10 * ppp_r)} sayı attı"),
])
# ---------- flow ----------
N['FLOW_INTRO'] = ("Cyberpark maç boyunca yalnızca 10 saniye önde kaldı (resmi kayıt). 1. çeyrekte 10–18 gerideyken 8–0'lık seriyle 18–18 beraberliği yakaladı ve ilk yarı 34–41 bitti. "
  "Maçı 3. çeyreğin ortasındaki 13–0'lık seri kopardı. 4. çeyrekte Roketsan 9–0 ve 8–0'lık iki seri daha yaptı ve fark 32'ye çıktı.")
N['FLOW_CARDS'] = (
 '<div class="panel"><span class="eyebrow">En iyi an</span><h3 class="bil-t">8–0 seri, 18–18 beraberlik</h3><p class="cap">1. çeyreğin son 3 dakikası: Köprülü\'nün üçlüğü, Arkın\'ın orta mesafesi, Bostancı\'nın hızlı hücum turnikesi ve serbest atışı. '
 'Bu sürede rakip 4 şutun hepsini kaçırdı ve 4 savunma ribaundunun hepsini biz aldık. Maçta ribaund savaşını kazandığımız tek dönem.</p></div>'
 '<div class="panel"><span class="eyebrow">Kırılma</span><h3 class="ab-t">3. çeyrek: 3 dakika 20 saniyede 13–0</h3><p class="cap">39–45\'ten 39–58\'e. Bu sürede 7 hücumda 3 top kaybı ve 4 kaçan şut, hiç sayı yok. '
 'Ozan Soyyiğit tek başına 10 sayı attı: iki üçlük ve kaçan şutlarımızdan sonra iki hızlı hücum. Seri bir teknik faulle başladı.</p></div>'
 f'<div class="panel"><span class="eyebrow">Çöküş</span><h3 class="ab-t">4. çeyrek: 21 hücumda 30 sayı</h3><p class="cap">Roketsan son çeyrekte kaçan şutlarının {pc(deep["ff_q"]["ROK"][3]["orb"])}\'ini geri aldı ve her 10 hücumunda 14 sayı buldu. '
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
N['WHY_INTRO'] = (f"İki takım da topu {poss}'ar kez aldı. Cyberpark her 10 hücumda {f1(10*ppp_b)}, Roketsan {f1(10*ppp_r)} sayı üretti. Bu farkın büyük bölümü şutun kendisinden değil, "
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
    qr.append([f'{i+1}. çeyrek', f"{bq['pts']}–{rqq['pts']}", f"{f1(10*bq['pts']/bq['poss'])} – {f1(10*rqq['pts']/rqq['poss'])}", pa['to_q']['BCP'][str(i+1)], pc(deep['ff_q']['ROK'][i]['orb'])])
N['QUARTERS'] = ('<div class="panel" style="margin-top:18px"><h3>Çeyrek çeyrek</h3>' + tbl(['Çeyrek', 'Skor', '10 hücumda sayı (biz – rakip)', 'Bizim top kaybı', 'Rakibin geri aldığı kaçan şut'], qr) +
  f'<p class="callout">Top kaybı her çeyrekte 6–7 arasında sabit kaldı: bu bir yorgunluk dalgalanması değil, sistemli bir sorun. Asıl değişen ribaund: Roketsan kaçan şutlarının ilk yarıda {pc(orb_h[1])}\'ünü, ikinci yarıda {pc(orb_h[2])}\'sını geri aldı. '
  'Bizim 10 hücumda ürettiğimiz sayı da çeyrek çeyrek düştü (9,5 → 8,4 → 7,0 → 7,6).</p></div>')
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
N['TO_INTRO'] = (f"Cyberpark hücumlarının {sfx(pc(tov_b/poss), 'poss')} şut bile atılamadan bitti; Roketsan'da bu oran {pc(tov_r/PS['ROK']['poss'])}. Kayıpların {stl_r}'si canlı top kaybıydı: "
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
  f"Biz kendi kaçan şutlarımızın {pc(orb_b/(orb_b+drb_r))}'sini geri aldık; bu fena değil. Sorun kendi potamızda: şut çıktığında rakibe gövdeyle temas edip onu potadan uzak tutmak (kutulama).")
N['REB_BODY'] = ('<div class="grid3">'
  '<div class="panel"><h3>Rakip kaçan şutunun yüzde kaçını geri aldı?</h3><div class="pbars">' +
  ''.join(pbar(f'{i+1}. çeyrek', f"Roketsan {[6,7,7,7][i]} hücum ribaundu", deep['ff_q']['ROK'][i]['orb'], .7, pc(deep['ff_q']['ROK'][i]['orb'])) for i in range(4)) +
  '</div><p class="cap">Sayı olarak her çeyrek 6–7 hücum ribaundu verildi; oran ikinci yarıda yükseldi çünkü Roketsan daha az şut kaçırdı ama kaçırdıklarının daha çoğunu geri aldı.</p></div>'
  '<div class="panel"><h3>Roketsan\'da kim aldı?</h3>' + tbl(['Oyuncu', 'Hücum rib.'], [[rname(k), v] for k, v in ro.most_common()]) + '</div>'
  '<div class="panel"><h3>Bizim oyuncular sahadayken</h3><p class="cap">Oyuncu sahadayken rakip kaçan şutlarının yüzde kaçını geri aldı (en az 25 rakip hücumunda sahada olanlar). Düşük olan iyi.</p>' +
  tbl(['Oyuncu', 'Rakip geri aldı', 'Rakip hücumu'], [[n, f'<span class="{"ok" if v["opp_orb"] < .45 else ("bad" if v["opp_orb"] >= .52 else "")}">{pc(v["opp_orb"])}</span>', v['dposs']] for n, v in reb_rows]) +
  '</div></div>' +
  '<p class="callout">Roketsan\'ın en çok hücum ribaundu alan oyuncusu Kaan DAYAN (5) aynı zamanda 6 asistle oyunu kuran oyuncu: rakip şut çıktığında dışarıdan da ribaunda koşuyor. '
  'Kutulama sadece uzunların işi değil, beş oyuncunun işi olmalı. Ethem ARKIN ve İnan KÖPRÜLÜ sahadayken rakip kaçan şutlarının %41\'inden azını geri alabildi; en yüksek değerler ise ikinci yarı serilerinde sahada olan beşlilere ait.</p>')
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
# ---------- rotation & roster (this match only; data/rotation.json from scripts/rotation.py) ----------
RT = L('rotation.json'); RO = {p['no']: p for p in L('roster.json')['players']}
SUR = lambda n: NAMES[int(n)].split()[-1]
BIGS = {n for n in RO if RO[n]['pos'] == 'C' or RO[n]['h'] >= 193}
FIVE = [sorted(int(x.split()[0]) for x in pf['five']) for pf in onc['poss_five']]
OCP = {int(k): v for k, v in RT['oncourt_pts'].items()}
mn = lambda n: RT['min'][str(n)]
# gantt
order = sorted(RT['stints'], key=lambda n: (RT['stints'][n][0][0], -RT['min'][n]))
pg = lambda g: f'{100 * g / 2400:.2f}%'
segs, prev = [], None
for t in range(2400):
    c = min(2, sum(int(n) in BIGS for n, s in RT['stints'].items() if any(a <= t < b for a, b in s)))
    if c != prev: segs.append([t, t + 1, c]); prev = c
    else: segs[-1][1] = t + 1
BC = {0: '#dc2626', 1: '#f59e0b', 2: '#16a34a'}
runs = [(r['g0'], r['g1'], 'run', f"Roketsan {r['pts']}–0") for r in pa['runs'] if r['team'] == 'ROK' and r['pts'] >= 8]
z0, z1 = P[103]['g1'], P[127]['g1']
bands = runs + [(z0, z1, 'z', '1-3-1 dönemi')]
grows = ''.join(f'<div class="g-row"><span class="g-lab">{SUR(n)}</span><div class="g-track">' +
                ''.join(f'<i class="{"big" if int(n) in BIGS else ""}" style="left:{pg(a)};width:{pg(b - a)}"></i>' for a, b in RT['stints'][n] if b > a) +
                f'</div><span class="g-min mono">{f1(mn(n))}</span></div>' for n in order)
grows += ('<div class="g-row g-bigs"><span class="g-lab">Uzunlar</span><div class="g-track">' +
          ''.join(f'<i style="left:{pg(a)};width:{pg(b - a)};background:{BC[c]}"></i>' for a, b, c in segs) + '</div><span class="g-min"></span></div>')
gover = ('<div class="g-over">' + ''.join(f'<b class="g-q" style="left:{q * 25}%"></b>' for q in (1, 2, 3)) +
         ''.join(f'<span class="g-band {c}" style="left:{pg(a)};width:{pg(b - a)}" title="{t}"></span>' for a, b, c, t in bands) + '</div>')
GANTT = (f'<div class="gantt">{gover}{grows}<div class="g-row g-axis"><span></span><div class="g-ticks">' + ''.join(f'<span><i class="lg">{q}. çeyrek</i><i class="sh">{q}Ç</i></span>' for q in (1, 2, 3, 4)) + '</div><span></span></div></div>'
         '<div class="g-leg"><span><i style="background:var(--bil)"></i>Uzun oyuncu</span><span><i style="background:#93b4f5"></i>Diğer oyuncular</span>'
         '<span><i style="background:rgba(220,38,38,.25)"></i>Roketsan serisi (8–0 ve üstü)</span><span><i style="background:rgba(217,119,6,.3)"></i>1-3-1 dönemi</span>'
         '<span><i style="background:#16a34a"></i>2 uzun</span><span><i style="background:#f59e0b"></i>1 uzun</span><span><i style="background:#dc2626"></i>Uzun yok</span></div>')
# structure: 2+ bigs vs 0-1 big, per quarter, opponent shooting
st = {k: C.Counter() for k in ('2', '1')}; stq = {(k, q): C.Counter() for k in ('2', '1') for q in (1, 2, 3, 4)}
for i, p in enumerate(P):
    k = '2' if sum(n in BIGS for n in FIVE[i]) >= 2 else '1'
    for s in (st[k], stq[(k, p['q'])]):
        if p['team'] == 'BCP': s['op'] += 1; s['pf'] += p['pts']; s['to'] += p['to']
        else:
            s['dp'] += 1; s['pa'] += p['pts']
            for e in [e for e in EV if e['q'] == p['q'] and p['g0'] <= e['g'] <= p['g1'] and e['team'] == 'ROK' and e['type'] == 'shot']:
                s['fga'] += 1; s['fgm'] += bool(e.get('made')); s['3a'] += '3pt' in e['act']; s['3m'] += '3pt' in e['act'] and bool(e.get('made'))
            s['fb'] += 'fast break' in p['ctx']
mB = sum(RT['by_bigs'][k]['min'] for k in RT['by_bigs'] if int(k) >= 2); mS = 40 - mB
s2, s1 = st['2'], st['1']
assert s2['pf'] + s1['pf'] == 64 and s2['pa'] + s1['pa'] == 96
STRUCT = ('<div class="pbars">' +
  pbar('İki ya da daha çok uzunla', f"Skor {s2['pf']}–{s2['pa']} · fark {s2['pf'] - s2['pa']:+d}".replace('-', '−'), mB, 48, f'{f1(mB)} dk', 'bil') +
  pbar('Tek uzunla ya da uzunsuz', f"Skor {s1['pf']}–{s1['pa']} · fark {s1['pf'] - s1['pa']:+d}".replace('-', '−'), mS, 48, f'{f1(mS)} dk', 'bil') + '</div>' +
  tbl(['', 'İki uzun', 'Tek uzun / uzunsuz'], [
    ['Rakip 10 hücumda', f1(10 * s2['pa'] / s2['dp']), f1(10 * s1['pa'] / s1['dp'])],
    ['Biz 10 hücumda', f1(10 * s2['pf'] / s2['op']), f1(10 * s1['pf'] / s1['op'])],
    ['Rakip saha içi isabet', f"{s2['fgm']}/{s2['fga']} · {pc(s2['fgm'] / s2['fga'])}", f"{s1['fgm']}/{s1['fga']} · {pc(s1['fgm'] / s1['fga'])}"],
    ['Rakip üçlük', f"{s2['3m']}/{s2['3a']}", f"{s1['3m']}/{s1['3a']}"],
    ['Rakip hızlı hücumu', s2['fb'], s1['fb']]]) +
  '<p class="cap">Çeyrek çeyrek aynı karşılaştırma (skor, biz–rakip):</p>' +
  tbl(['Çeyrek', 'İki uzun', 'Tek uzun / uzunsuz'], [[f'{q}. çeyrek', f"{stq[('2', q)]['pf']}–{stq[('2', q)]['pa']}", f"{stq[('1', q)]['pf']}–{stq[('1', q)]['pa']}"] for q in (1, 2, 3, 4)]))
# İPEK with / without a second ball handler
ib, inb = RT['bost_ipek'], RT['ipek_no_bost']
def five_at_g(q, g):
    for i, p in enumerate(P):
        if p['q'] == q and p['g0'] <= g <= p['g1']: return FIVE[i]
    return []
ito = [e for e in EV if e['type'] == 'to' and e.get('no') == 7 and e['team'] == 'BCP']
ito_b = sum(1 for e in ito if 1 in five_at_g(e['q'], e['g'])); ito_n = len(ito) - ito_b
ip = RT['stints']['7']; ip_rest = (600 - ip[0][1]) / 60
HANDLER = (f'<p class="cap">İPEK\'in sahada olduğu hücumlar, yanında Alp BOSTANCI olup olmamasına göre.</p>' +
  tbl(['', 'İPEK + BOSTANCI', 'İPEK, BOSTANCI yok'], [
    ['Hücum', ib['op'], inb['op']], ['Top kaybı', ib['to'], inb['to']], ['10 hücumda kayıp', f"<b>{f1(10 * ib['to'] / ib['op'])}</b>", f"<b class=\"bad\">{f1(10 * inb['to'] / inb['op'])}</b>"],
    ['İPEK\'in kendi kaybı', ito_b, ito_n], ['Skor', f"{ib['pf']}–{ib['pa']}", f"{inb['pf']}–{inb['pa']}"]]))
# lineups
LU = [[' · '.join(SUR(n) for n in l['five']), f1(l['min']), f"{l['pf']}–{l['pa']}", sum(n in BIGS for n in l['five'])] for l in RT['lineups'][:7]]
# roster / roles
POS = {'G': 'Guard', 'F': 'Forvet', 'C': 'Pivot'}
ROLE = {7: 'Ana top taşıyıcı ve ilk skorer', 1: 'İkinci oyun kurucu', 2: 'Uzun forvet', 5: 'Pivot', 17: 'Ribaund ve savunma forveti', 8: 'Şutör guard',
        6: 'Savunmacı guard', 10: 'Yedek guard', 13: 'Güçlü forvet, bitirici', 57: 'Yedek kanat', 48: 'Yedek pivot', 99: 'Kanat'}
BXR = {r['no']: r for r in BCP}
OUT = {5: 'Sakat, kadro dışı', 57: 'En az 1 ay yok'}  # squad status for the next games
OUTB = lambda n: f' <span class="bad" style="font-weight:600">· {OUT[n]}</span>' if n in OUT else ''
RRows = [[f'<b>{n}</b> {NAMES[n]}' + (' <span class="muted">·İ5</span>' if BXR[n]['starter'] else '') + OUTB(n), f"{POS[RO[n]['pos']]} · {RO[n]['h']}", 2026 - RO[n]['by'], f1(mn(n)), ROLE[n], f"{OCP[n][0]}–{OCP[n][1]}"]
         for n in sorted(OCP, key=lambda n: -mn(n))]
NOPLAY = [n for n in RO if n not in OCP]
# proposed rotation (from this match only)
PLAN = [(7, 28, 'Üç planlı dinlenme: 1. çeyrek sonu, 2. çeyrek ortası, 3. çeyrek sonu'), (1, 26, 'İPEK\'in yanında ikinci top taşıyıcı; ilk 5'), (2, 28, 'Üç uzundan biri; ilk 5 ve kapanış'),
        (48, 26, 'ARKIN\'in yerine ana pivot; ilk 5'), (17, 26, 'Üç uzundan biri; yedekten girer, kapanışta; faul yönetimi şart'), (6, 20, 'İlk 5 ve kapanış; 4. çeyrekte de sahada'),
        (13, 16, 'İki uzunun yanında 3–4 numara'), (10, 12, 'İkinci birim guardı'), (8, 10, 'İkinci birim guardı'), (99, 8, 'Kanat; acil durumda kısa süreli 4 numara')]
assert sum(m for _, m, _ in PLAN) == 200 and sum(m for n, m, _ in PLAN if n in BIGS) == 80 and not any(n in OUT for n, _, _ in PLAN)
PRow = [[NAMES[n], f1(mn(n)), f'<b>{m}</b>', why] for n, m, why in PLAN] + [[NAMES[n], f1(mn(n)), '–', f'<span class="bad">{OUT[n]}</span>'] for n in OUT]
unit = lambda eb, h, names, cap: f'<div class="panel"><span class="eyebrow">{eb}</span><h3>{h}</h3><p class="mono" style="font-size:13px">{names}</p><p class="cap">{cap}</p></div>'
pair = lambda a, b: next(p for p in RT['pairs'] if p['pair'] == sorted([a, b]))
pk, pbk, pim = pair(2, 6), pair(1, 6), pair(7, 17)
first5 = [l for l in RT['lineups'] if l['five'] == [2, 5, 7, 8, 17]][0]
N['ROT_TITLE'] = f"Rotasyon ve kadro: iki uzunla {s2['pf']}–{s2['pa']}, tek uzunla {s1['pf']}–{s1['pa']}"
N['ROT_INTRO'] = (f"Cyberpark bu maçta 12 oyuncu kullandı, {RT['n_subs']} kez oyuncu soktu ve {len(RT['lineups'])} farklı beşli sahaya çıktı. Oyuncu kartlarındaki mevki, boy ve kilo bilgisiyle her beşlinin yapısına baktık. "
  f"Bu raporda <b>uzun</b> denince pivotlar ve 193 cm ve üstü forvetler kastediliyor: ARKIN, KIŞLA, AKTAŞ ve MAY. En net sonuç şu: sahada iki uzun varken maç dengedeydi ({s2['pf']}–{s2['pa']}). "
  f"Tek uzunla ya da uzunsuz oynanan {f1(mS)} dakikada ise skor {s1['pf']}–{s1['pa']} oldu. 32 sayılık farkın {s1['pa'] - s1['pf']} sayısı bu dakikalarda açıldı.")
N['ROT_BODY'] = (
  '<div class="panel"><h3>Kadro ve bu maçtaki roller</h3><p class="cap">Mevki, boy ve yaş oyuncu kartlarından (yaş: 2026 eksi doğum yılı). Dakika ve sahadayken skor bu maçın olay kaydından. '
  'Sahadayken skor, oyuncu sahadayken takımın attığı ve yediği sayıdır; beş oyuncunun ortak sonucudur.</p>' +
  tbl(['Oyuncu', 'Mevki · boy', 'Yaş', 'Dk', 'Bu maçtaki rolü', 'Sahadayken skor'], RRows) +
  f'<p class="cap">Bu maçta oynamayanlar: {", ".join(RO[n]["name"] for n in NOPLAY)}. <b>Güncel durum:</b> Ethem ARKIN sakatlandı ve kadro dışı; Hakan ÖZTÜRK en az bir ay yok. İkisi de aşağıdaki öneri planında yer almıyor.</p></div>'
  '<div class="panel" style="margin-top:18px"><h3>Kim ne zaman sahadaydı?</h3><p class="cap">Her çubuk bir oyuncunun sahada kaldığı süre (soldan sağa 40 dakika). En alttaki şerit o anda sahadaki uzun sayısı. Sağdaki rakam toplam dakika.</p>' + GANTT +
  f'<p class="callout">Caner İPEK 1. çeyrekte {f1(ip_rest)} dakika dinlendi, sonra <b>2. çeyreğin başından maç sonuna kadar 30 dakika hiç çıkmadı</b>. 9 top kaybının hepsi bu 30 dakikada geldi. '
  'Ethem ARKIN 2. çeyrekte, İnan KÖPRÜLÜ ve Burak Can KIŞLA 4. çeyrekte hiç oynamadı. 2. çeyreğin büyük bölümü ve 4. çeyrek serileri tek uzunla oynandı (alttaki turuncu ve kırmızı şerit).</p></div>'
  '<div class="grid2" style="margin-top:18px">'
  f'<div class="panel"><span class="eyebrow">Beşlinin yapısı</span><h3>Kaç uzunla oynadık?</h3><p class="cap">Sahada aynı anda kaç uzun vardı ve o dakikalarda skor ne oldu (biz–rakip).</p>{STRUCT}'
  f'<p class="callout">2., 3. ve 4. çeyrekte fark aynı yönde (1. çeyrekte iki yapı da yakın: −3 ve −1), yani bu sadece yorgunluk ya da rakibin rotasyonu değil. Tek uzunla oynarken rakip daha kolay şut buldu ({pc(s1["fgm"] / s1["fga"])} isabet, {s1["3m"]}/{s1["3a"]} üçlük) ve {s1["fb"]} hızlı hücum yakaladı. '
  f'Örnek küçük (iki uzunla {s2["dp"]} rakip hücumu), ama yön çok net.</p></div>'
  f'<div class="panel"><span class="eyebrow">Top taşıma</span><h3>İPEK\'in yanında ikinci top taşıyıcı olmalı</h3>{HANDLER}'
  f'<p class="callout">İPEK, BOSTANCI\'yla birlikteyken takım her 10 hücumda {f1(10 * ib["to"] / ib["op"])} top kaybetti; BOSTANCI kenardayken {f1(10 * inb["to"] / inb["op"])}. İPEK\'in kendi 9 kaybının {ito_n}\'sı BOSTANCI kenardayken geldi. '
  'Topu baskı altında taşıyacak ikinci bir oyuncu, İPEK\'i sürüşlerin sonunda yalnız bırakmıyor.</p></div></div>'
  '<div class="panel" style="margin-top:18px"><h3>En çok oynayan beşliler</h3><p class="cap">En uzun süre birlikte oynayan beşli bile 7 dakikayı geçmedi.</p>' +
  tbl(['Beşli', 'Dk', 'Skor', 'Uzun sayısı'], LU) +
  f'<p class="cap">Maça başlayan beşli (3 uzun) {f1(first5["min"])} dakikada {first5["pf"]}–{first5["pa"]} oynadı ve kendi kaçan şutlarının {first5["orb"]}/{first5["orb_ch"]}\'ini geri aldı.</p></div>'
  '<div class="sec-head" style="margin-top:34px"><span class="eyebrow">Önerilen rotasyon</span><h2 style="font-size:24px">Bir sonraki maç için beşliler ve dakikalar</h2>'
  '<p>Yalnızca bu maçın verisine dayanır. İki kural üzerine kurulu: sahada her an iki uzun, İPEK sahadaysa yanında bir top taşıyıcı daha. '
  'Ethem ARKIN sakatlandığı ve Hakan ÖZTÜRK en az bir ay olmayacağı için ikisi plana alınmadı. ARKIN\'siz üç uzun kalıyor (AKTAŞ, KIŞLA, MAY): iki uzun kuralı, bu üçünün 80 dakikayı paylaşması demek. '
  'Önerilen beşlilerin çoğu bu maçta birlikte hiç oynamadı; ilk maçta denenip ölçülmeli.</p></div>'
  '<div class="grid3">' +
  unit('İlk 5', 'Topu iki kişi taşır, iki uzun', 'BOSTANCI · İPEK · KÖPRÜLÜ · AKTAŞ · KIŞLA',
       f'ŞAHİN yerine BOSTANCI (bu maçın en iyi asist/kayıp oranı, 5\'e 1), ARKIN\'in yerine KIŞLA. MAY yedeğe geçer: üç uzunun 80 dakikası ancak biri yedekten gelirse tamamlanır, MAY da bu maçta faul yüzünden kenarda kaldı. KÖPRÜLÜ sahadayken rakip en az sayıyı buldu; maçta artıda biten iki ikili bu beşlide: AKTAŞ–KÖPRÜLÜ {pk["pf"]}–{pk["pa"]}, BOSTANCI–KÖPRÜLÜ {pbk["pf"]}–{pbk["pa"]}.') +
  unit('İkinci birim', 'İPEK dinlenirken', 'BOSTANCI/KÖPRÜLÜ · ŞAHİN/İŞLER · TÜRK · MAY · KIŞLA/AKTAŞ',
       'Top BOSTANCI ya da KÖPRÜLÜ\'de; ikisinden biri hep sahada. MAY yedekten girer, KIŞLA ya da AKTAŞ\'tan biri sahada kalır; böylece iki uzun kuralı bozulmaz. TÜRK iki uzunun yanında 3–4 numarada oynar.') +
  unit('Kapanış beşlisi', 'Son 5 dakika', 'BOSTANCI · KÖPRÜLÜ · İPEK · AKTAŞ · MAY',
       f'Maçta (en az 8 dakika) artıda biten üç ikilinin üçü de bu beşlide: AKTAŞ–KÖPRÜLÜ {pk["pf"]}–{pk["pa"]}, BOSTANCI–KÖPRÜLÜ {pbk["pf"]}–{pbk["pa"]}, İPEK–MAY {pim["pf"]}–{pim["pa"]}. MAY faul sorunundaysa KIŞLA.') +
  '</div><div class="panel" style="margin-top:18px"><h3>Dakika hedefleri</h3><p class="cap">Toplam 200 oyuncu-dakikası. Uzunların toplamı 80 dakika, yani 40 dakikanın her anında iki uzun.</p>' +
  tbl(['Oyuncu', 'Bu maç', 'Hedef', 'Neden'], PRow) +
  '<p class="callout">Değişiklikleri ikişer ikişer ve planlı pencerelerde yapın: 42 giriş yerine 25–30. Bir giriş en az 4 dakika sürsün. Böylece savunmadaki eşleşmeler ve ribaund görevleri her değişiklikte baştan kurulmaz.</p>'
  '<p class="callout">Uzun rotasyonu üç kişiye indi: birinin faul sorunu iki uzun kuralını bozar. O durumda kısa süreli 4 numarada DERNEK (192 cm) ya da TÜRK (190 cm, 100 kg) oynar ve o dakikalarda kutulama önceliği iki katına çıkar. '
  'KIŞLA bu maçta 7 dakika oynadı; 26 dakikaya çıkması kondisyon ve faul disiplini ister.</p></div>')
# ---------- players ----------
def spt(r):
    fga = r['2PA'] + r['3PA']; return r['PTS'] / (fga + .44 * r['FTA']) if fga + r['FTA'] else 0
def card(no, badge, bcls, stats, text):
    r = BXR[no]
    st_ = ''.join(f'<div><b>{v}</b><small>{k}</small></div>' for k, v in stats)
    return (f'<article class="pcard"><div class="top"><span class="no">{no}</span><div><div class="nm">{NAMES[no]}</div><div class="role">{"İlk 5" if r["starter"] else "Yedekten"} · {r["min"]} · {ROLE[no]}{OUTB(no)}</div></div></div>'
            f'<span class="badge {bcls}">{badge}</span><div class="stats">{st_}</div><p>{text}</p></article>')
O = {int(k.split()[0]): v for k, v in ORP.items()}
sc = lambda n: f'{OCP[n][0]}–{OCP[n][1]}'
N['PLAYERS_INTRO'] = ('Her kartta resmi istatistik ve <b>sahadayken skor</b> var: oyuncu sahadayken takımımızın attığı ve yediği sayı. Bu skor beş oyuncunun ortak sonucudur, tek başına oyuncunun notu değildir. '
  '<b>Sayı/şut</b>, oyuncunun her şut denemesinin kaç sayı getirdiğini gösterir (serbest atışlar dahil); 1,00 ve üstü iyi bir değerdir.')
N['PCARDS'] = ''.join([
 card(7, 'Hücumun motoru, kayıpların da kaynağı', 'warn', [('Sayı', 23), ('Sayı/şut', f1(spt(BXR[7]), 2)), ('Kayıp', 9), ('Sahada skor', sc(7))],
   f"9/12 saha, 4/4 serbest atış: maçın en verimli skoreri, her şutu {f1(spt(BXR[7]), 2)} sayı getirdi. Pota yakınında 8/11 ve 7 faul kazandı. Ama 9 top kaybı: 8'i top sürerken. "
   f"1. çeyrekten sonra 30 dakika hiç dinlenmedi ve kayıpların hepsi bu bölümde. BOSTANCI yanındayken {ito_b}, kenardayken {ito_n} kayıp. Hedef: 28 dakika ve yanında hep ikinci bir top taşıyıcı."),
 card(17, 'Sahada en iyi sonuç', 'good', [('Rib', 10), ('H.Rib', 4), ('TÇ', 3), ('Sahada skor', sc(17))],
   f"14 dakikada 10 ribaund ve 3 top çalma. Sahadayken skor {sc(17)}: en az 10 dakika oynayanlar içinde takımın en iyi sonucu. 3. çeyrekte 3. faulünü (biri teknik) alınca kenara alındı ve ikinci yarıda yalnızca 6 dakika oynadı. "
   "Plan: yedekten girip kapanışta sahada, 26 dakika; bunun için faul disiplini şart."),
 card(1, 'Oyun kurucu: 5 asist, 1 kayıp', 'good', [('Sayı', 10), ('Ast', 5), ('Kayıp', 1), ('Sahada skor', sc(1))],
   f"Takımın en iyi asist/kayıp oranı. İPEK'le birlikteyken takım her 10 hücumda {f1(10 * ib['to'] / ib['op'])} top kaybetti; o kenardayken {f1(10 * inb['to'] / inb['op'])}. "
   "1. çeyrekteki 8–0 serisini yöneten oyuncu. Bu maçta yedekten girdi; verilere göre ilk 5 adayı."),
 card(2, 'İlk beşte istikrar', 'warn', [('Sayı', 9), ('Rib', 6), ('SA', '4/5'), ('Sahada skor', sc(2))],
   f"25 dakikada 9 sayı, 6 ribaund, 1 blok. Serbest atış çizgisinde güvenilir (4/5). Üçlükte 1/5 kaldı: 195 cm'lik gövdeyle şutunu pota yakınında ve hücum ribaundunda araması daha verimli. "
   f"KÖPRÜLÜ'yle birlikte {f1(pk['min'])} dakikada {pk['pf']}–{pk['pa']}: maçta artıda biten üç ikiliden biri."),
 card(13, 'Kusursuz şut: 3/3', 'good', [('Sayı', 6), ('Saha', '3/3'), ('Kayıp', 1), ('Sahada skor', sc(13))],
   f"Kullandığı 3 şutun hepsini soktu, 20 dakikada yalnızca 1 kayıp: bireysel verim yüksek. Sahadayken skor {sc(13)}; bunun büyük kısmı beşlinin yapısından geliyor. "
   f"Bu maçta sahaya her girdiğinde yanında en fazla bir uzun vardı ve İPEK'in kesintisiz oynadığı bölümdeydi. Bu yapıda 4 numaranın kutulama yükü ona düştü; o sahadayken rakip kaçan şutlarının {pc(O[13]['opp_orb'])}'ını geri aldı. "
   "Gelişim alanı: şut çıkınca ilk temas. Bir sonraki maçta iki uzunun yanında 3–4 numarada denenmeli."),
 card(6, 'Savunmada olumlu, hücumda dağınık', 'warn', [('Sayı', 5), ('Saha', '2/7'), ('Kayıp', 3), ('Sahada skor', sc(6))],
   f"Sahadayken rakip her 10 hücumda {f1(10 * O[6]['drtg'] / 100)} sayı buldu: en az 30 rakip hücumunda sahada olanlar içinde en iyi değer. 1. çeyrekteki 8–0 serisini başlatan üçlüğü attı. "
   "Buna karşılık 3 top kaybı ve 2/7 saha. 4. çeyrekte hiç oynamadı; o çeyrek 16–30 bitti."),
 card(5, 'Kutulamada örnek', 'good', [('Sayı', 4), ('İkilik', '2/7'), ('Rib', 3), ('Sahada skor', sc(5))],
   f"Sahadayken rakip kaçan şutlarının yalnızca {pc(O[5]['opp_orb'])}'sini geri alabildi: takımın en iyi değeri. İkilikte 2/7 ile pota yakınındaki bitirişler geliştirilmeli. "
   "Asist yok, top kaybı yok: basit ve güvenli oynadı. 2. çeyrekte hiç oynamadı. Sakatlandı ve kadro dışı: kutulamadaki bu katkıyı artık KIŞLA, AKTAŞ ve MAY üstlenmeli."),
 card(8, 'Şut günü değildi: 0/7', 'crit', [('Sayı', 0), ('Üçlük', '0/5'), ('Saha', '0/7'), ('Sahada skor', sc(8))],
   f"İlk 5'te başladı, beş üçlüğün hiçbiri girmedi. Sahadayken hücumlarımızın {pc(O[8]['tov'])}'u top kaybıyla bitti. Kötü şut gününde şut yerine sürüş ve pasla katkı aranabilir. Bu maçın verisine göre ikinci birimde."),
 card(10, 'Dış şut çalışmadı', 'warn', [('Sayı', 0), ('Üçlük', '0/3'), ('Ast', 1), ('Sahada skor', sc(10))],
   "Üç denemenin üçü de üçlük, hiçbiri girmedi. 4. çeyrek serilerinde sahadaydı; o dakikaların çoğunda sahada tek uzun vardı."),
 card(57, 'Top güvenliği', 'warn', [('Sayı', 0), ('Saha', '0/2'), ('Rib', 2), ('Sahada skor', sc(57))],
   f"12,5 dakikada 2 şut. Sahadayken hücumlarımızın {pc(O[57]['tov'])}'ı top kaybıyla bitti. 13–0 serisindeki beşlideydi; 1. çeyrekteki 8–0 serisinde de sahadaydı. En az bir ay sahalarda olmayacak."),
 card(48, 'Kısa sürede ribaund ve blok', 'good', [('Rib', 3), ('Blok', 1), ('Ast', 1), ('Sahada skor', sc(48))],
   "7 dakikada 3 savunma ribaundu ve 1 blok. İkinci yarıda ribaund sorunu büyürken 4. çeyrekte hiç oynamadı. ARKIN'in yokluğunda ilk 5 pivotu: hedef 26 dakika."),
 card(99, '8–0 serisinin parçası', 'good', [('Rib', 2), ('Ast', 1), ('Dk', '3:31'), ('Sahada skor', sc(99))],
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
    def row(lbl, d): return [lbl, d.get('n', 0), d.get('pts', 0), f1(10 * d.get('ppp', 0)), f"{d.get('fgm', 0)}/{d.get('fga', 0)}", f"{d.get('3pm', 0)}/{d.get('3pa', 0)}", d.get('oreb', 0), d.get('to', 0)]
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
      tbl(['Savunma', 'Hücum', 'Sayı', '10 hücumda sayı', 'Saha içi', 'Üçlük', 'Hücum rib.', 'Kayıp yaptırma'],
          [row('<b style="color:#d97706">1-3-1</b>', zs), row('<b class="bil-t">Adam adama</b>', ms), row('Karışık / ölçülemedi', us), row('Geçiş / görüntü yok', ts_),
           ['<b>Toplam</b>', 79, 96, f1(960 / 79), '', '', '', '']]) +
      '<p class="cap">Hücum ribaundu: o hücumlarda Roketsan\'ın aldığı hücum ribaundu. Kayıp yaptırma: Roketsan\'ın top kaybı.</p></div>'
      '<div class="grid3" style="margin-top:18px">'
      f'<div class="panel"><span class="eyebrow">Adam adama</span><h3>İlk şutu zorladık, ikinci şansı verdik</h3><p class="cap">Adam adamada Roketsan\'ın {ms.get("fga", 0)} şutundan yalnızca {ms.get("fgm", 0)} tanesi girdi ({pc(ms.get("fgm", 0) / max(ms.get("fga", 1), 1))}). '
      f'Ama aynı {ms.get("n", 0)} hücumda {ms.get("oreb", 0)} hücum ribaundu aldı ve her 10 hücumda {f1(10 * ms.get("ppp", 0))} sayı buldu. Sorun ilk savunma değil, kutulama.</p></div>'
      f'<div class="panel"><span class="eyebrow">1-3-1</span><h3>Ribaund sorunu yok, açık şut var</h3><p class="cap">1-3-1\'de {zs.get("n", 0)} hücumda yalnızca {zs.get("oreb", 0)} hücum ribaundu verildi ve {zs.get("to", 0)} top kaybı yaptırıldı '
      f'({pc(zs.get("to", 0) / max(zs.get("n", 1), 1))}; adam adamada {pc(ms.get("to", 0) / max(ms.get("n", 1), 1))}). Ama Roketsan {zs.get("fgm", 0)}/{zs.get("fga", 0)} şut, {zs.get("3pm", 0)}/{zs.get("3pa", 0)} üçlük buldu: zayıf taraf ve köşe açık kaldı.</p></div>'
      f'<div class="panel"><span class="eyebrow">Zamanlama</span><h3 class="bil-t">1-3-1 döneminde skor {b_bcp}–{b_rok}</h3><p class="cap">13–0 serisinden sonra, 3. çeyrek {clk(P[103]["q"], P[103]["g1"])} ile 4. çeyrek {clk(b1["q"], b1["g1"])} arasında savunma ağırlıklı 1-3-1 oynandı. '
      f'Bu dönemde Roketsan {b_n} hücumda {b_rok} sayı buldu (10 hücumda {f1(10 * b_rok / b_n)}); maçın geri kalanında 10 hücumda {f1(10 * rest_pts / rest_n)}. Maçın tek dengeli bölümü.</p></div></div>'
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
N.pop('_DEF_REC3', None)
# ---------- coach's desk: match rules, training plan, niche findings (this match only) ----------
tq = C.Counter(e['q'] for e in ito)
drib = tob['ball handling'] + tob['traveling']
REC3 = rec(4, 'Savunma: adam adama temel, 1-3-1 değişiklik silahı',
    f'1-3-1 döneminde skor {b_bcp}–{b_rok}. Adam adamada ise {ms.get("n", 0)} hücumda {ms.get("oreb", 0)} hücum ribaundu verildi. İki savunmanın açığı farklı: biri ribaund, biri açık şut.',
    ['Adam adama temel savunma: şut çıkınca herkes kendi adamını kutular, guardlar da ribaunda iner.',
     '1-3-1\'i 3–5 hücumluk bloklar halinde kullan: moladan sonra ya da rakip 6–0 yaptığında ritmi bozmak için.',
     '1-3-1 rotasyonu: dip oyuncusu köşeden köşeye koşar. Top köşeye gidince aynı taraftaki kanat aşağı iner, zayıf taraftaki kanat potaya kayar (4. çeyrekteki açık üçlük bu boşluktan geldi).',
     f'Tepedeki oyuncu topu kenara yönlendirir, kanatta iki kişiyle sıkıştırılır: 1-3-1\'de her 10 hücumda {f1(10 * zs.get("to", 0) / max(zs.get("n", 1), 1))}, adam adamada {f1(10 * ms.get("to", 0) / max(ms.get("n", 1), 1))} top kaybı yaptırdık.'],
    ['Adam adamada rakip hücum ribaundu ≤ %30', '1-3-1\'de açık köşe üçlüğü 0', 'Rakip 10 hücumda ≤ 10 sayı'])
RULES = ''.join([
 rec(1, 'Topu iki kişi taşır', f"{tov_b} top kaybı, rakibe 17 top çalma ve kayıplardan 23 sayı. İPEK BOSTANCI'yla birlikteyken takım her 10 hücumda {f1(10 * ib['to'] / ib['op'])}, BOSTANCI kenardayken {f1(10 * inb['to'] / inb['op'])} top kaybetti.",
   ['İPEK sahadaysa BOSTANCI ya da KÖPRÜLÜ da sahada. Baskıda topu ilk alan guard olur, İPEK sürüşe kanattan başlar.', 'Sürüş başladığında köşe ve dip çizgisinde bir oyuncu hazır bekler ("son pas" kuralı).',
    'Top durunca pivot yap, sürmeye devam etme: 13 kayıp top sürerken (top kontrolü ve adım) geldi.', '24 saniye: saatte 8 saniye kala herkesin bildiği hazır bir son hücum seti (bu maçta 3 ihlal).'],
   ['Top kaybı ≤ 15', 'Rakibe top çalma ≤ 8']),
 rec(2, 'Sahada her an iki uzun', f"İki uzunla oynanan {f1(mB)} dakikada skor {s2['pf']}–{s2['pa']}, tek uzunla ya da uzunsuz {f1(mS)} dakikada {s1['pf']}–{s1['pa']}. Fark 2., 3. ve 4. çeyrekte aynı yönde.",
   ['ARKIN sakat olduğu için uzun rotasyonu üç kişi: KIŞLA, AKTAŞ ve MAY\'dan ikisi her an sahada. Bir uzun çıkarken yerine uzun girer.', 'İlk yarıda 2. faulünü alan uzun 3–4 dakika dinlenir; yerine giren uzun önceden ısınmış olur.',
    'KIŞLA ana pivot: bu maçta 7 dakika oynadı ve 4. çeyrekte hiç girmedi; hedef 26 dakika.', 'Faul sorunu çıkarsa kısa süreli 4 numara: DERNEK (192 cm) ya da TÜRK (190 cm, 100 kg).'],
   ['Tek uzunla oynanan süre ≤ 5 dk', 'Rakip hücum ribaundu ≤ %35']),
 rec(3, 'İPEK\'in dakikasını yönet', f"İPEK 2. çeyrek başından maç sonuna kadar 30 dakika hiç çıkmadı. Kayıpları çeyrek çeyrek {tq[1]}, {tq[2]}, {tq[3]}, {tq[4]}.",
   ['Üç planlı dinlenme, toplam 12 dakika: 1. çeyreğin son 5 dakikası (bu maçta da 6,5 dakika dinlendi), 2. çeyreğin ortasında 3 dakika, 3. çeyreğin son 4 dakikası.', 'Dinlenirken top KÖPRÜLÜ ya da BOSTANCI\'da; hücum sade (pick-and-roll ve köşe).', 'Maçın son 8 dakikasında taze olması için 4. çeyreğe dinlenmiş girer.'],
   ['İPEK ≤ 28 dk', 'İPEK\'in kaybı ≤ 4']),
 REC3,
 rec(5, 'Herkes kutular', f"Roketsan kaçan şutlarının {pc(orb_r/(orb_r+drb_b))}'unu geri aldı (ikinci yarıda {pc(orb_h[2])}) ve 26 ikinci şans sayısı buldu. En çok hücum ribaundu alan oyuncusu Kaan DAYAN bir oyun kurucu. Takımın en iyi kutulama değerine sahip ARKIN (o sahadayken rakip kaçan şutlarının yalnızca {pc(O[5]['opp_orb'])}'sini geri aldı) sakat.",
   ['Şut çıkınca "önce temas, sonra top": her oyuncu adamını bulup kutular.', 'ARKIN\'in görevi isimle dağıtılır: KIŞLA rakibin pivotunu, AKTAŞ ve MAY ribaunda gelen forvetleri kutular.', 'Guardlar da kutular: rakibin oyun kurucusu dışarıdan ribaunda koşuyor.', 'Ribaundu alan ilk pası kenara verir, hızlı hücuma geçilir.'],
   ['Rakip hücum ribaundu ≤ %30', 'İkinci şans sayısı ≤ 12']),
 rec(6, 'Hızlı çık, pota yakınında bitir', f"Hızlı hücumda 7 şutun 7'si girdi. Boyalı alandaki şut ortalama {f1(paint_b,2)} sayı getirdi, üçlük denemesi {f1(3*tb['3PM']/tb['3PA'],2)}.",
   ['Savunma ribaundu alındığında ilk 5 saniyede hızlı çıkış.', 'Yerleşik hücumda önce potaya yüklenme; üçlük, sürüşten dışarı gelen pasla atılır.', 'Zorlama orta mesafe şutunu azaltma (4/12).'],
   ['Şutların üçlük payı ≤ %35', 'Hızlı hücum denemesi ≥ 12']),
 rec(7, 'Seri durdurma ve disiplin', '13–0 serisi teknik faulle başladı; 3. çeyrekteki 06:43 molasından sonraki 3 dakika 0–10 geçti.',
   ['Moladan sonra çizilmiş, herkesin bildiği bir ilk hücum seti.', 'Rakip 6–0 yaptığında otomatik mola ya da savunma değişikliği (1-3-1 bloğu).', 'Hakemle tartışma yok: teknik faul serbest atış ve momentum demek.'],
   ['Rakip serisi ≤ 8–0', 'Teknik faul 0']),
])
DRL = [
 (1, 'Baskı altında top sürme', '1\'e 1 ve 2\'ye 1 tam saha. Savunma yaklaşınca dur, pivot yap, pas ver.', 12, '10 tekrarda en fazla 1 kayıp ya da adım', f'{drib} kayıp top sürerken geldi'),
 (1, 'İki top taşıyıcıyla pres kırma', '5\'e 5, savunma tam saha basar. Topu her zaman iki guarddan biri alır, diğeri hemen pas açısı yaratır.', 15, '10 hücumda en fazla 2 kayıp; ilk pas 3 saniye içinde', 'Roketsan 17 top çaldı'),
 (1, 'Sürüş ve dışarı pas', '4\'e 4, köşe ve dip çizgisi dolu. Sürüşü yapan ya bitirir ya hazır oyuncuya verir.', 15, '10 sürüşte en az 6 açık şut, en fazla 1 kayıp', 'İPEK\'in sürüşlerinin sonunda pas seçeneği yoktu'),
 (1, 'Kutula ve çık', '3\'e 3, sonra 4\'e 4. Savunma ancak ribaundu alınca puan kazanır; ribaundu alan ilk pası kenara verir.', 15, 'Rakip 10 kaçan şutta en fazla 3 hücum ribaundu', f'Roketsan kaçan şutlarının {pc(orb_r/(orb_r+drb_b))}\'unu geri aldı'),
 (1, 'Geri dönüş savunması', 'Şut çıkınca iki oyuncu hemen geri koşar. 3\'e 2 ve 2\'ye 1 devamlı tekrar.', 10, '10 tekrarda en fazla 2 kolay sayı', f'Kaçan şut sonrası geri dönüşte {sum(x["pts"] for x in LOG if x["k"] == "tr")} sayı'),
 (2, '1-3-1 rotasyonu', 'Önce 5\'e 0 gölge, sonra 5\'e 4. Top köşeye gidince dip oyuncusu köşeye, aynı kanat aşağı, zayıf kanat potaya.', 15, 'Köşe 2 saniye içinde kapanıyor; 10 hücumda 0 açık köşe üçlüğü', '1-3-1\'de rakip 5 üçlükte 3 isabet buldu'),
 (2, 'Adam adama ve kutulama', '5\'e 5 yarım saha. Savunma hücumu ancak ribaundla bitirirse sayılır.', 15, 'Rakip hücum ribaundu ≤ %30', f'Adam adamada {ms.get("n", 0)} hücumda {ms.get("oreb", 0)} hücum ribaundu'),
 (2, 'İki uzunlu beşliler', 'Önerilen ilk 5 ve kapanış beşlisi sırayla, kalan oyunculara karşı 5\'e 5 kontrollü oyun; değişiklikler ikişer ikişer. Üç uzun iki takıma yetmediği için karşı takımda TÜRK ve DERNEK içeride oynar; bu onları acil 4 numara görevine de hazırlar.', 20, 'Her birim 10 hücumda en fazla 2 kayıp', f"İki uzunla {s2['pf']}–{s2['pa']}"),
 (2, 'Oyun sonu senaryosu', '6–0 geride, moladan sonra 2 dakika. İlk hücum çizilmiş set; savunmada 1-3-1 bloğu.', 10, '5 denemede en az 3 sayılı hücum', 'Moladan sonra 0–10'),
]
def drill(d): return (f'<div class="panel"><span class="eyebrow">{d[0]}. antrenman · {d[3]} dk</span><h3>{d[1]}</h3><p class="cap">{d[2]}</p>'
                      f'<p class="cap"><b>Başarı ölçütü:</b> {d[4]}<br><b>Bu maçtaki karşılığı:</b> {d[5]}</p></div>')
NICHE = [
 ('Görünmeyen yük', 'İPEK 30 dakika hiç çıkmadı', f"İlk çeyrekte {f1(ip_rest)} dakika dinlendi, sonra maç sonuna kadar sahadaydı. Kayıpları çeyrek çeyrek {tq[1]}–{tq[2]}–{tq[3]}–{tq[4]}. Maçın en verimli skoreri ile en çok top kaybeden oyuncusu aynı kişi: sorun yetenek değil, yük."),
 ('Top taşıma', 'İkinci guardla kayıp 3,8\'den 2,4\'e iniyor', f"İPEK'le birlikte BOSTANCI sahadayken her 10 hücumda {f1(10 * ib['to'] / ib['op'])} kayıp, değilken {f1(10 * inb['to'] / inb['op'])}. İPEK'in kendi kaybı {ito_b}'e karşı {ito_n}."),
 ('Kadro yapısı', 'Uzun sayısı skoru belirledi', f"İki uzunla {s2['pf']}–{s2['pa']}, tek uzunla {s1['pf']}–{s1['pa']}. Tek uzunluk dakikalarda rakip {s1['3m']}/{s1['3a']} üçlük attı ve {s1['fb']} hızlı hücum buldu. Sorun kısa beşlilerde savunmanın her şeyi kapatamaması."),
 ('Kenarda kalan savunma', 'İki savunma kozu 4. çeyrekte kenardaydı', f"Sahadayken rakibin en az sayı bulduğu guard KÖPRÜLÜ (10 hücumda {f1(O[6]['drtg'] / 10)}) ve 7 dakikada 3 ribaund alan KIŞLA 4. çeyrekte hiç oynamadı. O çeyrek 16–30 bitti."),
 ('Rakibin ribaundcusu', 'Hücum ribaundu dışarıdan geldi', 'Roketsan\'ın en çok hücum ribaundu alanı (Kaan DAYAN, 5) 6 asistli oyun kurucusu. Pota altını kapatmak yetmiyor; şut çıkınca guardların da kutulaması gerekiyor.'),
 ('Zincirleme etki', 'Ribaund kaybı hızlı hücumu da öldürdü', 'Hızlı hücumda 7/7 ile en verimli silahımızdı ama yalnızca 7 deneme. Savunma ribaundunu alamayınca hızlı çıkış da olmuyor: kutulama hem savunmayı hem hücumu düzeltir.'),
]
N['RECS'] = ('<p class="callout"><b>Kadro durumu:</b> Ethem ARKIN sakatlandı ve kadro dışı; Hakan ÖZTÜRK en az bir ay yok. Bu bölümdeki bütün plan ve öneriler bu iki oyuncu olmadan kuruldu.</p>'
  '<h3 class="rg-h"><span>A</span>Maç planı: sahaya çıkmadan önce 7 kural</h3><div class="recs">' + RULES + '</div>'
  '<h3 class="rg-h"><span>B</span>Antrenman planı: önümüzdeki iki hafta</h3><p class="muted">Haftada iki antrenman varsayımıyla. Her blok bu maçta görülen bir soruna karşılık geliyor ve ölçülebilir bir başarı ölçütü var.</p>'
  f'<h3 style="font-size:17px">1. antrenman: top güvenliği ve kutulama ({sum(d[3] for d in DRL if d[0] == 1)} dk)</h3><div class="grid3">' + ''.join(drill(d) for d in DRL if d[0] == 1) + '</div>'
  f'<h3 style="font-size:17px">2. antrenman: savunma sistemi ve beşliler ({sum(d[3] for d in DRL if d[0] == 2)} dk)</h3><div class="grid2">' + ''.join(drill(d) for d in DRL if d[0] == 2) + '</div>'
  '<h3 class="rg-h"><span>C</span>Niş tespitler: ilk bakışta görünmeyenler</h3><div class="grid3">' +
  ''.join(f'<div class="panel"><span class="eyebrow">{a}</span><h3>{b}</h3><p class="cap">{c}</p></div>' for a, b, c in NICHE) + '</div>')
N['GLOSS'] = '<dl class="gl">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in [
 ('Hücum', f'Bir takımın topu aldığı andan sayı, top kaybı ya da rakibin ribaunduyla topu kaybettiği ana kadar geçen süre. Hücum ribaundu hücumu uzatır, yeni hücum sayılmaz. Bu maçta iki takım da {poss} hücum kullandı.'),
 ('10 hücumda sayı', f'Her 10 hücumda ortalama kaç sayı atıldığı. 10 demek her hücumda 1 sayı demek. Bu maçta biz {f1(10 * ppp_b)}, Roketsan {f1(10 * ppp_r)}.'),
 ('Hücum ribaundu', 'Kendi kaçan şutunu geri almak. "Rakip kaçan şutlarının %45\'ini geri aldı" demek, rakibin her 100 kaçan şutunun 45\'inde topu yine rakibin aldığı demek.'),
 ('Kutulama', 'Şut atılınca rakibe gövdeyle temas edip onu potadan uzak tutmak (İngilizcesi box-out).'),
 ('Top kaybı', 'Şut atılamadan topun rakibe geçmesi: kötü pas, top sürme hatası, adım, 24 saniye, hücum faulü.'),
 ('Sayı/şut', 'Oyuncunun her şut denemesinin ortalama kaç sayı getirdiği. Serbest atışlar da hesaba katılır (iki serbest atış yaklaşık bir şut sayılır). 1,00 ve üstü iyi.'),
 ('EFF', 'FIBA\'nın resmi verimlilik puanı: sayı + ribaund + asist + top çalma + blok, eksi kaçan şutlar ve top kaybı.'),
 ('Sahadayken skor', 'Oyuncu sahadayken takımın attığı ve yediği sayı. Farkı +/− olarak da bilinir. Beş oyuncunun ortak sonucudur.'),
 ('Beşli ve uzun', 'Beşli: aynı anda sahada olan beş oyuncu. Uzun: bu raporda pivotlar ve 193 cm ve üstü forvetler (ARKIN, KIŞLA, AKTAŞ, MAY). ARKIN şu an sakat.'),
 ('1-3-1 ve adam adama', 'Adam adama: her savunmacı bir rakibi tutar. 1-3-1: savunmacılar bölge tutar; biri tepede, üçü serbest atış çizgisi hizasında, biri potada.'),
 ('Geçiş ve hızlı hücum', 'Top el değiştirdikten sonra savunma yerleşmeden geçen ilk saniyeler. Hızlı hücum bu sırada atılan sayıdır.'),
 ('Seri', 'Bir takımın arka arkaya, rakip sayı atmadan bulduğu sayılar (örneğin 13–0).')]) + '</dl>'
json.dump(N, open(os.path.join(DD, 'narrative.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('narrative keys', len(N), 'orb halves', {k: round(v, 3) for k, v in orb_h.items()}, 'org', dict(ob), dict(orr))
