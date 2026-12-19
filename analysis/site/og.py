"""Paylaşım önizleme görseli (1200x630) üretir.
Kullanım: python3 analysis/site/og.py <çıktı.png> "<üst satır>" "<başlık>" "<alt satır>" [vurgu-rengi]
Yazı tipleri analysis/vendor/fonts altındaki yerel kopyalardan yüklenir; ağ gerekmez. Ekran görüntüsü Node Playwright ile alınır."""
import sys, os, html as H, pathlib, subprocess, json
out, eyebrow, title, sub = sys.argv[1:5]; accent = sys.argv[5] if len(sys.argv) > 5 else '#1d4ed8'
F = pathlib.Path(__file__).resolve().parents[1] / 'vendor' / 'fonts'
def face(pkg, fam, w):
    f = next((F / pkg / 'package' / 'files').glob(f'*-latin-ext-{w}-normal.woff2')); g = next((F / pkg / 'package' / 'files').glob(f'*-latin-{w}-normal.woff2'))
    return ''.join(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('{x.as_uri()}')}}" for x in (f, g))
css = face('fontsource-barlow-condensed-5.0.13', 'BC', 700) + face('fontsource-ibm-plex-sans-5.0.20', 'PS', 500) + face('fontsource-ibm-plex-mono-5.0.13', 'PM', 500)
page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{css}
body{{margin:0;width:1200px;height:630px;background:linear-gradient(160deg,#f3f6fb 0%,#fff 60%);font-family:PS,sans-serif;color:#14202e;position:relative;overflow:hidden}}
.bar{{position:absolute;left:0;top:0;bottom:0;width:18px;background:{accent}}}
.e{{position:absolute;left:84px;top:86px;font-family:PM,monospace;font-size:26px;letter-spacing:.14em;text-transform:uppercase;color:#556274}}
.t{{position:absolute;left:80px;right:80px;top:150px;font-family:BC,sans-serif;font-weight:700;font-size:108px;line-height:.98}}
.s{{position:absolute;left:84px;right:84px;bottom:84px;font-size:32px;color:#556274;line-height:1.3}}
.court{{position:absolute;right:-120px;top:-120px;width:520px;height:520px;border:14px solid rgba(29,78,216,.08);border-radius:50%}}</style></head>
<body><div class="bar"></div><div class="court"></div><div class="e">{H.escape(eyebrow)}</div><div class="t">{H.escape(title).replace('|', '<br>')}</div><div class="s">{H.escape(sub)}</div></body></html>"""
tmp = pathlib.Path(out).with_suffix('.og.html'); tmp.write_text(page, encoding='utf-8')
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});"
      f"await p.goto({json.dumps(tmp.resolve().as_uri())});await p.waitForTimeout(300);await p.screenshot({{path:{json.dumps(os.path.abspath(out))}}});await b.close();}})();")
subprocess.run(['node', '-e', js], check=True)
tmp.unlink(); print('og', out)
