# Maç Analizi

Amatör basketbol maçları için video ve resmi istatistiğe dayalı analiz raporları.

**Yayındaki rapor:** https://berkehan-nz.github.io/mac-analizi/

## İlk rapor

**CBL Ankara 11. Sezon, B Grubu · 15 Kasım 2026**
Ankara Barosu 67 – 50 Bilkent Cyberpark (rapor Bilkent Cyberpark bakış açısıyla hazırlandı)

Raporda şunlar var:

- Maç akışı: skor farkı eğrisi, seriler, sayısız kalınan dönemler
- Dört faktör analizi ve 22 şutluk farkın kaynağı
- Savunma tipi sınıflaması (2-3 alan / adam adama) ve her birinde verilen sayı
- Isı haritaları (2D ve 3D)
- Video kesitiyle senkron oynayan 2D/3D pozisyon tekrarları
- Oyuncu kartları, rakip analizi, öneriler
- Videodan çıkarılan değerlerin resmi istatistikle doğrulanması

## Klasör yapısı

```
docs/                 Yayına çıkan site (GitHub Pages bu klasörden yayınlanır)
analysis/
  scripts/            Analiz hattı (Python)
  report/             Rapor kaynakları: HTML şablonu, CSS, JS bileşenleri, video kesitleri
  data/               Resmi istatistik, ileri metrikler, analiz çıktısı, rapor metinleri
  work/               Ara veriler: skor zaman çizelgesi, kamera takibi, oyuncu tespitleri, hücumlar
  vendor/             three.js ve yazı tipleri (siteye gömülür, dış bağımlılık yok)
  tests/              Playwright mobil/masaüstü testleri
```

Repoda **olmayanlar:** ham maç videosu ve YOLO model dosyaları. GitHub boyut sınırını aşıyorlar.

## Analiz hattı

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
python3 scripts/build_site.py ../docs https://berkehan-nz.github.io/mac-analizi
```

Kurulum: `pip install -r analysis/requirements.txt` ve sistemde `ffmpeg`. Oyuncu tespiti için `yolo11m.pt` modeli Hugging Face'teki `Ultralytics/YOLO11` deposundan `analysis/models/` klasörüne indirilir.

## Veri kaynakları ve güven düzeyi

- **Resmi kayıt:** CBL Ankara maç istatistiği.
- **Video:** Maç yayını (640×360). Skor tabelası her saniye okundu, kamera karelerinin %98'i sahaya eşlendi.
- **Yüksek güven:** skor akışı, seriler, çeyrek skorları, hücum sayısı, resmi istatistikten türetilen oranlar.
- **Orta güven:** ısı haritaları ve savunma tipi sınıflaması (konum hatası ~0,5–1 m).
- Şut noktaları bu çözünürlükte güvenilir biçimde belirlenemediği için şut haritası yok.
