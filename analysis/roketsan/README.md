# Bilkent Cyberpark 64–96 Roketsan · analiz hattı

Yayın: https://berkehan-nz.github.io/mac-analizi/cyberpark-roketsan/

Klasör yapısı `scripts/ data/ work/ report/` (video ve model dosyaları depoda yok: `video/match_raw.mp4`, `models/yolo11m.pt`).

1. **Resmi kayıt** – `parse_pbp.py`, `pbp_analysis.py`, `deep_stats.py`, `oncourt.py` → `data/*.json` (kutu skor, olay kaydı, hücumlar, beşliler).
2. **Tabela ↔ video eşlemesi** – `digits2.py`, `vmap.py` → `work/sb.json`, `data_pbp_v.json` (her olayın video saniyesi).
3. **Kamera** – sabit noktadan dönen kamera: elle doğrulanmış anahtar kareler (`work/Hk_*.npy`, `calib.py` ile çizgi uyumu) + her kare için SIFT eşleme (`track.py`, `track_extra.py`) → `work/H_track.json`.
4. **Oyuncular** – `detect.py` (1 fps) → `positions.py` → `work/pos.json`; savunma analizi için savunulan yarı saha büyütülerek `det_crop.py` → `work/dc_bil.json`.
5. **Savunma tipi** – `final2.py` (hücum yönleri, ısı haritaları), `scheme_feat.py` (1-3-1 imzası: tepede + serbest atış çizgisinde aynı anda savunmacı, yalnızca saat işlerken) → `work/cls_bil.json`; `scheme.py` → `data/scheme.json` (sayılar resmi olay kaydından). Kontrol kareleri: `verify_sheet.py`, `seq_sheet.py`.
6. **Tekrarlar** – `rp_windows.json` → `det_crop.py` (0,5 sn) → `replays.py` → `work/replays_out.json`; klipler `report/clips/`.
7. **Rapor** – `video_out.py`, `narr2.py`, `build2.py` → `report/index.html`; yayın: `../scripts/build_site.py ../../docs/cyberpark-roketsan <url> report "<başlık>" "<açıklama>"`.
