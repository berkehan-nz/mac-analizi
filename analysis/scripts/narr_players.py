# Player cards + opponent body (official-stat based narrative)
import json, os
B = os.path.join(os.path.dirname(__file__), '..')
cards = [
 (99, 'Serhat DERNEK', 'Yedekten · 27:57', [('13','Sayı'),('1,44','Sayı/şut'),('10','Rib'),('20','EFF')], 'good', 'Takımın en verimli oyuncusu',
  '5/9 saha, 3/6 üçlük: her şutu 1,44 sayı getirdi. 10 ribaundla takımın en yüksek verimliliği (EFF 20) ona ait ama yalnızca 9 şut kullandı ve maça yedekten başladı. İlk 5 adayı; perdeden çıkış ve köşe üçlüğü setleriyle 14+ şut.'),
 (7, 'Caner İPEK', 'İlk 5 · 36:00', [('17','Sayı'),('0,86','Sayı/şut'),('4','Kayıp'),('0','Ast')], 'warn', 'Hücum yükünü taşıyan oyuncu',
  'Takımın en çok süre alan (36 dakika) ve en çok şut kullanan oyuncusu (18 şut, 4 serbest atış). 0 asist ve 4 top kaybıyla kararları tek boyutlu kaldı. Gelişim alanı: sürüşün sonunda köşedeki ya da dipteki boş oyuncuyu görmek. Hedef: 30 dakika, en az 3 asist.'),
 (1, 'Alp BOSTANCI', 'Yedekten · 30:31', [('8','Ast'),('3','Kayıp'),('6','Sayı'),('2/8','Saha')], 'good', 'Oyun kurucu: 8 asist',
  'Takımın 13 asistinin 8\'i onun; her top kaybına 2,7 asist düşüyor. Kendi şutunda 2/8 kaldı. Maça yedekten başladı: oyun kurucu olarak ilk 5\'te olmalı.'),
 (5, 'Ethem ARKIN', 'İlk 5 · 21:59 · <span class="bad" style="font-weight:600">Sakat, kadro dışı</span>', [('12','Rib'),('10','S.Rib'),('0','Sayı'),('10','EFF')], 'good', 'Ribaundda en güvenilir isim',
  '10 savunma ribaunduyla takım lideri; 10 dakikada 5,5 ribaund. Hücumda 0/2 ile skora katkısı olmadı. Rolü net: pota altı, kutulama ve ribaund. Sakatlandı ve kadro dışı: ribaund yükü KIŞLA, MAY ve DERNEK\'e geçiyor.'),
 (48, 'Burak Can KIŞLA', 'Yedekten · 19:29', [('12','Rib'),('4','H.Rib'),('1/7','Saha'),('2','Sayı')], 'warn', 'Ribaund iyi, bitiriş zayıf',
  '19 dakikada 12 ribaund (10 dakikada 6,2: takımın en iyisi) çok değerli. Pota yakınında 1/7 bitiriş ise kaçan kolay sayılar demek. Gelişim alanı: hücum ribaundundan sonra iki elle güçlü bitiriş. ARKIN\'in yokluğunda ilk 5 pivotu: hedef 28 dakika.'),
 (6, 'İnan KÖPRÜLÜ', 'İlk 5 · 23:08', [('1/12','Saha'),('1/7','Üçlük'),('0,31','Sayı/şut'),('3','Kayıp')], 'crit', 'Şut seçimi sorunu',
  '12 şutta 1 isabet, ikilikte 0/5; takımın en düşük verimliliği (EFF −3). 3 asist ile pas tarafı olumlu. Şutunu yalnızca yakalayıp atma pozisyonunda kullanmalı; sürüş sonrası zor şut yok.'),
 (2, 'Oluş AKTAŞ', 'İlk 5 · 21:44', [('4','Sayı'),('1','Rib'),('3','Kayıp'),('3','Faul')], 'warn', 'Top güvenliği',
  '22 dakikada 4 sayı, 1 ribaund, 3 top kaybı ve 3 faul. 195 cm boyuyla takımın en uzunlarından biri; ribaund katkısı artmalı (hedef 10 dakikada 3+). Rakip baskısı altında top kaybı yapan beş oyuncudan biri.'),
 (17, 'Ahmet Taner MAY', 'İlk 5 · 13:11', [('7','Rib'),('4','Sayı'),('3','Kayıp'),('3','Faul')], 'warn', 'Kısa sürede yoğun katkı',
  '13 dakikada 7 ribaund (10 dakikada 5,3) iyi bir oran. Aynı sürede 3 top kaybı ve 3 faul fazla: faul ve top disipliniyle süresi artabilir. Plan: ilk 5\'te, 26 dakika.'),
 (13, 'Berkehan TÜRK', 'Yedekten · 6:01', [('0','Sayı'),('1','Rib'),('0/1','Saha'),('0','Kayıp')], 'neutral', 'Kısa süre',
  'Altı dakikalık süre bir değerlendirme için yetersiz. Top kaybı yok, 1 hücum ribaundu var. 190 cm ve 100 kg ile forvet rotasyonunda İPEK ve DERNEK\'in yükünü paylaşabilir.'),
]
h = []
for no, nm, role, st, cls, badge, desc in cards:
    b = f'<span class="badge {cls}">{badge}</span>' if cls != 'neutral' else f'<span class="badge" style="color:var(--muted);background:var(--surface-2)">{badge}</span>'
    h.append(f'<article class="pcard"><div class="top"><span class="no">{no}</span><div><div class="nm">{nm}</div><div class="role">{role}</div></div></div>{b}'
             f'<div class="stats">' + ''.join(f'<div><b>{v}</b><small>{k}</small></div>' for v, k in st) + f'</div><p>{desc}</p></article>')
opp = '''<div class="grid3">
<div class="panel"><span class="eyebrow">#20 Doğa Can AYDAŞ</span><h3>19 sayı · 12 ribaund · 7 hücum ribaundu</h3><p class="cap">Maçın en etkili oyuncusu (EFF 29). Bilkent'in 15 hücum ribaundunun neredeyse yarısı kadarını tek başına aldı. 5/6 serbest atışla faul çizgisinde de cezalandırdı.</p></div>
<div class="panel"><span class="eyebrow">#61 Görkem Berk BAHADIR</span><h3>17 sayı · ikilikte 5/7</h3><p class="cap">Üçlük çizgisinin içinde çok verimli (%71). Dışarıdan 2/9. Ona dış şut bırakıp içeri girişini kapatmak doğru plan.</p></div>
<div class="panel"><span class="eyebrow">Takım olarak</span><h3>Üçlükte 5/35 ama 89 şut</h3><p class="cap">Rakip çok kötü attı (%14 üçlük, %29 saha). Kaçan 63 şutun 26'sını geri aldı ve 11 top çaldı. Toplam 22 fazla şut bu iki kaynaktan geldi. Atışların %81'i asistli, top paylaşımı iyi.</p></div>
</div>'''
json.dump({'PCARDS': ''.join(h), 'OPP_BODY': opp}, open(os.path.join(B, 'data', 'narr_players.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('ok')
