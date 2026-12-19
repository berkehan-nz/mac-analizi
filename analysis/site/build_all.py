"""Bütün siteyi sezon kayıt dosyasından (season/<sezon>/season.json) derler.

    python3 analysis/site/build_all.py [season/2026-27/season.json]

Ne yapar:
  1. Kayıttaki her maçın her raporunu docs/<maç-id>/<rapor-türü>/ altına derler (rapor index.html'i maçın kendi hattıyla önceden üretilmiş olmalı).
  2. Her rapora "← Sezon" bağlantısı ve sayfa sonuna önceki / sonraki rapor bağlantılarını ekler.
  3. docs/<maç-id>/ adresini o maçın en güncel raporuna yönlendirir (maç sonu varsa o, yoksa maç önü).
  4. Eski adresleri (legacy_paths) yeni yerlerine yönlendirir.
  5. docs/index.html sezon merkezini (maç listesi, sıradaki maç, sezon özeti) üretir.
URL düzeni: <base>/<YYYY-AA-GG>-<rakip>/<mac-onu|mac-sonu>/ · sezon özeti: <base>/sezon/ (ileride)
"""
import json, os, sys, shutil, subprocess, re, html as H
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SEASON = json.load(open(os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else 'season/2026-27/season.json'), encoding='utf-8'))
DOCS = os.path.join(ROOT, 'docs'); BASE = SEASON['site']['base'].rstrip('/') + '/'
TYPES = {'mac-onu': 'Maç önü', 'mac-sonu': 'Maç sonu', 'sezon': 'Sezon'}
AY = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']
GUN = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar']
import datetime as DT
def tarih(s, gun=False):
    d = DT.date.fromisoformat(s); t = f'{d.day} {AY[d.month - 1]} {d.year}'
    return t + (f', {GUN[d.weekday()]}' if gun else '')
TEAM = SEASON['team']['name']
def label(m):
    sc = m.get('score'); o = m['opponent']
    if not sc: return f'{TEAM} – {o}'
    return f"{TEAM} {sc['us']}–{sc['opp']} {o}" if m.get('home') else f"{o} {sc['opp']}–{sc['us']} {TEAM}"

# ---------- 1-2. raporlar ----------
reports = []  # kronolojik: (maç, tür)
for m in sorted(SEASON['matches'], key=lambda m: m['date']):
    for typ in ('mac-onu', 'mac-sonu'):
        if typ in m['reports']: reports.append((m, typ))
def rpath(m, typ): return f"{m['id']}/{typ}/"
for k, (m, typ) in enumerate(reports):
    r = m['reports'][typ]; src = os.path.join(ROOT, r['src']); out = os.path.join(DOCS, m['id'], typ)
    assert os.path.exists(os.path.join(src, 'index.html')), f'önce raporu derleyin: {src}/index.html'
    os.makedirs(out, exist_ok=True)
    subprocess.run([sys.executable, os.path.join(ROOT, 'analysis', 'scripts', 'build_site.py'), out, BASE + rpath(m, typ), src, r['title'], r['desc']], check=True)
    f = os.path.join(out, 'index.html'); doc = open(f, encoding='utf-8').read()
    doc = doc.replace('<span class="brand">Maç Analizi</span>', '<a class="brand" href="../../" style="text-decoration:none;color:inherit" title="Sezon merkezine dön">← Sezon</a>', 1)
    nav = [f'<a href="../../">Sezon merkezi</a>']
    if k > 0: pm, pt = reports[k - 1]; nav.append(f'<a href="../../{rpath(pm, pt)}">← Önceki: {H.escape(label(pm))} · {TYPES[pt]}</a>')
    if k + 1 < len(reports): nm, nt = reports[k + 1]; nav.append(f'<a href="../../{rpath(nm, nt)}">Sonraki: {H.escape(label(nm))} · {TYPES[nt]} →</a>')
    doc = doc.replace('</footer>', '<div class="wrap" style="margin-top:14px;display:flex;flex-wrap:wrap;gap:8px 18px">' + ''.join(nav) + '</div></footer>', 1)
    open(f, 'w', encoding='utf-8').write(doc)

# ---------- 3-4. yönlendirmeler ----------
def redirect(path, target, title):
    # yönlendirme göreli (yerelde de çalışır), canonical mutlak adres
    os.makedirs(os.path.join(DOCS, path), exist_ok=True)
    rel = os.path.relpath(os.path.join(DOCS, target), os.path.join(DOCS, path)).replace(os.sep, '/') + '/'
    open(os.path.join(DOCS, path, 'index.html'), 'w', encoding='utf-8').write(
        f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="robots" content="noindex"><title>{H.escape(title)}</title>'
        f'<meta http-equiv="refresh" content="0; url={rel}"><link rel="canonical" href="{BASE + target}"></head>'
        f'<body style="font-family:system-ui;padding:24px">Rapor taşındı: <a href="{rel}">{H.escape(title)}</a></body></html>\n')
for m in SEASON['matches']:
    best = 'mac-sonu' if 'mac-sonu' in m['reports'] else 'mac-onu'
    redirect(m['id'], rpath(m, best), m['reports'][best]['title'])
    for lp in m.get('legacy_paths', []): redirect(lp, rpath(m, best), m['reports'][best]['title'])

# ---------- 5. sezon merkezi ----------
sys.path.insert(0, os.path.join(ROOT, 'analysis', 'site'))
from hub import build_hub
build_hub(SEASON, ROOT, DOCS, BASE, reports, rpath, label, tarih, TYPES)
# sitede artık kayıtta olmayan klasörleri bildir (silmez)
known = {m['id'] for m in SEASON['matches']} | {lp for m in SEASON['matches'] for lp in m.get('legacy_paths', [])} | {'fonts', 'sezon'}
for d in sorted(os.listdir(DOCS)):
    if os.path.isdir(os.path.join(DOCS, d)) and d not in known: print('UYARI: kayıtta olmayan klasör', d)
print('tamam:', len(reports), 'rapor')
