# Maç Analizi

Bilkent Cyberpark (CBL Ankara) için video ve resmi istatistiğe dayalı maç raporları. Her maç için iki rapor: **maç önü** (rakip scouting, oyun planı, rotasyon) ve **maç sonu** (video + istatistik analizi). Sezon merkezi bütün raporları ve birikimli sezon özetini toplar.

**Sezon merkezi:** https://berkehan-nz.github.io/mac-analizi/

## Adres düzeni

```
/                                   sezon merkezi (maç listesi, sıradaki maç, sezon özeti)
/<YYYY-AA-GG>-<rakip>/              o maçın en güncel raporuna yönlendirir (maç sonu varsa o, yoksa maç önü)
/<YYYY-AA-GG>-<rakip>/mac-onu/      maç önü analizi
/<YYYY-AA-GG>-<rakip>/mac-sonu/     maç sonu analizi
/cyberpark-roketsan/                eski adres → /2026-12-13-roketsan/mac-sonu/
```

Sayfalar arama motorlarına kapalıdır (`noindex`, `robots.txt`); yalnızca linki olanlar açar.

## Sezon kaydı

Tek doğruluk kaynağı `season/2026-27/season.json`: maçlar (tarih, rakip, skor, rapor kaynak klasörleri, eski adresler), resmi istatistik dosyaları (sezon özeti için) ve maç bazında kadro durumu (hazır / sakat / mücbir sebep / kadroda yok). Kadro kartları `season/2026-27/roster.json`.

### Yeni maç eklemek

1. `analysis/matches/<YYYY-AA-GG>-<rakip>/` altında `data/raw/` (resmi PDF), `scripts/`, `report/` klasörlerini oluştur.
2. `season.json` içine maçı ekle: `status: "upcoming"`, `reports.mac-onu.src`, kadro durumu `availability`.
3. Maç önü raporunu üret (`scripts/build_report.py` → `report/index.html`).
4. Maç oynanınca: `status: "played"`, `score`, `stats` (resmi istatistik dosyası ve hücum sayıları), `reports.mac-sonu.src`.
5. Siteyi derle: `python3 analysis/site/build_all.py` → `docs/` güncellenir; rapor bağlantıları (önceki/sonraki, ← Sezon) ve yönlendirmeler otomatik.
6. Test: `cd docs && python3 -m http.server 8765 &` sonra `node analysis/site/test_site.js`.

Paylaşım görseli: `python3 analysis/site/og.py <çıktı.png> "<üst satır>" "<başlık|ikinci satır>" "<alt satır>"`.

## Klasör yapısı

```
docs/                         Yayına çıkan site (GitHub Pages bu klasörden yayınlanır; elle düzenlenmez)
season/2026-27/               Sezon kaydı ve kadro
analysis/
  site/                       build_all.py (tüm site), hub.py + hub.css (sezon merkezi), og.py, test_site.js
  matches/2026-12-20-ing/     ING maç önü: PDF ayrıştırma, olay kaydı doğrulama, rakip analizi, video eşleme, rapor
  roketsan/                   Roketsan maç sonu (13 Aralık)
  scripts/, report/, data/    Ankara Barosu maç sonu (15 Kasım) ve ortak araçlar (build_site.py, trsfx.py)
  vendor/                     three.js ve yazı tipleri (siteye gömülür, dış bağımlılık yok)
```

## Ankara Barosu maç sonu (ilk rapor) — analiz hattı

Repoda **olmayanlar:** ham maç videosu ve YOLO model dosyaları. GitHub boyut sınırını aşıyorlar.

Komutlar `analysis/` klasöründen çalıştırılır. Video `analysis/video/match_raw.mp4` yoluna konur.

| Adım | Betik | Ne yapar |
|---|---|---|
| 1 | `extract_strips.py` | Skor tabelası şeridini saniyede 2 kare çıkarır |
| 2 | `ocr_fast.py`, `digits.py`, `score_timeline.py` | Skor tabelasını okur, sayı olaylarını ve zaman çizelgesini üretir |
| 3 | `calib.py`, `cam.py`, `track_cam.py` | Kamerayı her saniye sahaya eşler (homografi) |
| 4 | `detect.py`, `positions.py` | Oyuncuları tespit eder, forma rengine göre takımlara ayırır, saha koordinatına çevirir |
| 5 | `analysis.py`, `final_analysis.py` | Hücum segmentasyonu, savunma sınıflaması, ısı haritaları |
| 6 | `replays.py` | Seçilen anlar için animasyon izleri üretir |
| 7 | `narr_final.py`, `build.py`, `build_site.py`, `build_single.py` | Rapor metinlerini birleştirir, siteyi ve tek dosyalık sürümü üretir |

Siteyi yeniden üretmek için (ara veriler repoda olduğu için video gerekmez):

```bash
cd analysis
python3 scripts/final_analysis.py
python3 scripts/narr_final.py
python3 scripts/build.py report/index.html
cd .. && python3 analysis/site/build_all.py
```

Kurulum: `pip install -r analysis/requirements.txt` ve sistemde `ffmpeg`. Oyuncu tespiti için `yolo11m.pt` modeli Hugging Face'teki `Ultralytics/YOLO11` deposundan `analysis/models/` klasörüne indirilir.

## Veri kaynakları ve güven düzeyi

- **Resmi kayıt:** CBL Ankara maç istatistiği.
- **Video:** Maç yayını (640×360). Skor tabelası her saniye okundu, kamera karelerinin %98'i sahaya eşlendi.
- **Yüksek güven:** skor akışı, seriler, çeyrek skorları, hücum sayısı, resmi istatistikten türetilen oranlar.
- **Orta güven:** ısı haritaları ve savunma tipi sınıflaması (konum hatası ~0,5–1 m).
- Şut noktaları bu çözünürlükte güvenilir biçimde belirlenemediği için şut haritası yok.
