import json, os
B = os.path.join(os.path.dirname(__file__), '..'); DD = os.path.join(B, 'data')
A = json.load(open(os.path.join(DD, 'analysis_out.json')))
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
N['DEF_INTRO'] = (f"Bilkent yerleşik savunma pozisyonlarının %{zshare:.0f}'inde 2-3 alan savunması oynadı. Alan savunmasında hücum başına {f2(zB['ppp'])} sayı yedi, "
                  f"adam adamada ise {f2(mB['ppp'])}. Alan savunması rakibi dış şuta zorladı (üçlükte 5/35) ama 3. çeyrekte {q3all} pozisyonun {q3z[0]}'sında alan oynandı ve bu pozisyonlarda {q3z[1]} sayı yenildi. "
                  "Ankara Barosu ise ağırlıkla adam adama ve topa baskılı oynadı.")
def card(title, s, team_cls, note):
    return (f'<div class="panel"><span class="eyebrow">{title}</span><div class="kpi-big"><b class="{team_cls}">{f2(s["ppp"])}</b><small>hücum başına verilen sayı</small></div>'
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
    + f'<p class="callout">1., 2. ve 4. çeyreklerde adam adama oynanan {man_o_p} pozisyonda yalnızca {man_o_pts} sayı yenildi. 3. çeyrekte neredeyse tamamen alan savunmasına geçildi ve rakip bu bölümde 19 hücumda 27 sayı buldu. Ayrıca alan savunmasında blok-out sorumluluğu dağılıyor: rakip maçta 26 hücum ribaundu aldı.</p>'
    + f'<p class="cap">Not: {dB["na"]["poss"]} savunma pozisyonu geçiş anı olduğu ya da kamera yeterli oyuncu göstermediği için sınıflanmadı ({dB["na"]["pts"]} sayı). Sınıflama orta güven düzeyindedir, örnek pozisyonlarda gözle doğrulanmıştır.</p></div>'
    '</div>'
    '<div class="grid2" style="margin-top:18px"><div class="panel"><h3>Rakibin savunması: adam adama baskı</h3><p class="cap">Ankara Barosu savunmacılarının yerleşimi. Oyuncular dışarıya kadar takip ediyor, top taşıyana baskı var.</p><div data-scheme="AB_man"></div></div>'
    '<div class="panel"><h3>Baskının sonucu</h3><div class="kpi-big"><b class="ab-t">20</b><small>Bilkent top kaybı · 11\'i rakibin top çalmasıyla</small></div>'
    f'<p class="cap">Baro adam adama savunmada Bilkent\'e hücum başına {f2(mA["ppp"])} sayı verdi ({mA["poss"]} yerleşik pozisyon). Top kayıpları beş farklı oyuncuya yayılmış durumda (üç oyuncu 3, Caner İPEK 4). Sorun tek bir oyuncunun değil, takımın baskıya karşı top güvenliği.</p>'
    '<div class="tbl-wrap"><table><thead><tr><th class="l">Çeyrek</th><th>Bilkent hücum</th><th>Sayı</th><th>Hücum başına</th></tr></thead><tbody>'
    + ''.join(f'<tr><td class="l">{k}. çeyrek</td><td>{q["BIL"][k]["poss"]}</td><td>{q["BIL"][k]["pts"]}</td><td>{f2(q["BIL"][k]["ppp"])}</td></tr>' for k in (1, 2, 3, 4))
    + '</tbody></table></div></div></div>')
N['OFF_TITLE'] = 'Hücumda ne çalıştı, ne çalışmadı?'
N['OFF_INTRO'] = ('Bilkent\'in dış şutu rakipten iyiydi (%30\'a karşı %14) ve 3. çeyrekte hücum maçın en verimli dönemini yaşadı. '
                  'Kaybettiren taraf pota yakınındaki bitiriş (%29,8 ikilik), serbest atış çizgisine gidememe (7 deneme) ve baskı altında top kayıplarıydı.')
N['OFF_BODY'] = ('<div class="grid3">'
    '<div class="panel"><span class="eyebrow ok">Çalıştı</span><h3>Dış şut ve top paylaşımı</h3><ul class="cap list"><li>Üçlükte 6/20 (%30), rakibin iki katı.</li><li>Serhat DERNEK 3/6 üçlük, 5/9 saha.</li><li>Alp BOSTANCI 8 asist, 2. çeyrekteki 10-0 serisi iki üçlükle geldi.</li></ul></div>'
    '<div class="panel"><span class="eyebrow bad">Çalışmadı</span><h3>Pota yakını ve top güvenliği</h3><ul class="cap list"><li>İkilikte 14/47 (%29,8). Burak Can KIŞLA 1/7, İnan KÖPRÜLÜ ikilikte 0/5.</li><li>20 top kaybı, hücumların %27\'si.</li><li>Sadece 7 serbest atış: potaya yeterince yüklenilmedi.</li></ul></div>'
    '<div class="panel"><span class="eyebrow">Hücum başına sayı</span><h3>Çeyrek çeyrek</h3><div class="qbars">'
    + ''.join(f'<div class="qb"><span>{k}Ç</span><div><i class="bil" style="width:{min(100, 70 * q["BIL"][k]["ppp"]):.0f}%"></i><b>{f2(q["BIL"][k]["ppp"])}</b></div><div><i class="ab" style="width:{min(100, 70 * q["AB"][k]["ppp"]):.0f}%"></i><b>{f2(q["AB"][k]["ppp"])}</b></div></div>' for k in (1, 2, 3, 4))
    + '</div><div class="legend"><span class="bil"><i></i>Bilkent</span><span class="ab"><i></i>Baro</span></div></div>'
    '</div>')
N['VALID_INTRO'] = 'Videodan otomatik çıkarılan değerlerin resmi kayıtla karşılaştırması. Skor akışı, rapordaki zamanlamaların ve serilerin güvenilir olduğunu gösteriyor.'
recs = [
 ('Baskıya karşı top güvenliği', 'Rakip adam adama baskıyla 11 top çaldı, Bilkent 20 top kaybı yaptı. Kayıplar beş oyuncuya yayıldığı için çözüm takım düzeyinde olmalı.',
  ['Pres kırma düzeninde iki oyun kurucu ile çıkış: top taşıyana her zaman iki pas seçeneği.', 'Baskı altında dripling yerine erken pas; çift teması ve dar alanda dönerek top korumayı içeren antrenman.', 'Kenar çizgisi ve köşe tuzaklarına girmeme kuralı.'],
  ['Top kaybı ≤ 13', 'Top kaybı oranı ≤ %17']),
 ('Savunma planı: adam adama temel, alan savunması değişiklik olarak', f"Adam adama savunmada hücum başına {f2(mB['ppp'])}, alan savunmasında {f2(zB['ppp'])} sayı yenildi. 3. çeyrekte {q3all} pozisyonun {q3z[0]}'sında alan oynandı ve {q3z[1]} sayı geldi.",
  ['Adam adamayı ana savunma yap; alan savunmasını rakibin ritmini bozmak için kısa süreli kullan.', 'Rakip alan savunmasına karşı iki üst üste dış şut bulduğunda adam adamaya dön.', 'Adam adamada rakibin pota altı oyuncusuna (#20) ön alma ve yardım kuralları.'],
  ['Alan savunması payı ≤ %40', 'Verilen sayı/hücum ≤ 0,75']),
 ('Blok-out disiplini', 'Rakip 26 hücum ribaundu aldı, kaçan şutlarının %41\'ini geri kazandı. #20 Doğa Can AYDAŞ tek başına 7 hücum ribaundu aldı.',
  ['Şut atıldığı anda her oyuncu en yakın rakibe döner ve temas kurar: önce temas, sonra top. Alan savunmasında bu kural bölge bazlı uygulanır.', 'Uzun üçlük kaçışlarında uzun ribaundlar için kanat oyuncuları serbest atış hizasına çöker.', 'Rakibin en iyi ribaundçusuna isimle atanmış blok-out sorumlusu.'],
  ['Rakip hücum ribaundu ≤ 16', 'Savunma ribaundu oranı ≥ %70']),
 ('Şut dağılımını verimliliğe göre ayarlama', 'Serhat DERNEK (TS %72) yalnızca 9 şut kullandı. İnan KÖPRÜLÜ 12 şutta 1 isabet buldu (TS %16).',
  ['Serhat için hazır setler: perdeden çıkış ve köşe üçlüğü.', 'İnan için yalnızca yakalayıp atma şutları; dripling sonrası zor şutlardan kaçınma.', 'Caner İPEK\'in hücum yükü (takımın en çok şutu) korunsun ama pas seçenekleri artırılsın: 0 asist.'],
  ['Serhat ≥ 14 şut', 'Takım eFG% ≥ %40']),
 ('Potaya yüklenme ve serbest atış çizgisi', 'Bilkent maç boyunca 7 serbest atış kullandı, rakip 19. İkilikte %29,8 ile pota yakınında bitiriş zayıf kaldı.',
  ['Adam adama baskıya karşı arka kapı koşuları ve sürüş-pas (drive & kick) kuralları.', 'Pota altı bitiriş çalışması: iki elle güçlü bitiriş, temasla bitirme.', 'Hücumda en az iki oyuncu boyalı alana girsin.'],
  ['Serbest atış denemesi ≥ 15', 'İkilik isabeti ≥ %42']),
 ('Seri anlarında oyun yönetimi', 'Rakip beş ayrı seri yaptı (9-0, 10-0, 10-0, 9-0). Bilkent iki kez 6 dakikadan uzun süre sayı atamadı.',
  ['Rakip 6-0 yaptığında mola ve önceden hazır bir set hücumu.', 'Sayısız dönemlerde ilk hücum seçeneği en verimli oyuncu (Serhat) ya da serbest atış kazanacak pota hücumu.', '3. çeyrek başlangıcı için devre arasında net bir savunma ayarı.'],
  ['En uzun sayısız dönem < 4 dk', 'Rakip serisi ≤ 6-0']),
]
N['RECS'] = ''.join(f'<article class="rec"><div class="pri">{i + 1}</div><div><h3>{t}</h3><p class="muted">{w}</p><ul>' + ''.join(f'<li>{x}</li>' for x in L) + '</ul><div class="target"><b>Hedef:</b>' + ''.join(f'<span>{x}</span>' for x in tg) + '</div></div></article>' for i, (t, w, L, tg) in enumerate(recs))
M = {}
for fn in ['narr_static.json', 'narr_flow.json', 'narr_players.json', 'narr_method.json', 'narr_sources.json']:
    M.update(json.load(open(os.path.join(DD, fn), encoding='utf-8')))
M.update(N)
json.dump(M, open(os.path.join(DD, 'narrative.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('narrative keys', len(M))
