"""GitHub Pages site: index.html + clips + local vendor (three.js) + local fonts + OG preview. usage: build_site.py <outdir> <base_url> [report_dir] [title] [description]"""
import os, re, sys, shutil, glob
B = os.path.join(os.path.dirname(__file__), '..'); V = os.path.join(B, 'vendor')
out, base = sys.argv[1], sys.argv[2].rstrip('/') + '/'
R = sys.argv[3] if len(sys.argv) > 3 else os.path.join(B, 'report')
# yalnızca bu raporun kendi dosyaları temizlenir; alt klasörlerdeki diğer raporlar korunur
for n in ('index.html', 'clips', 'vendor', 'fonts', 'robots.txt', '.nojekyll'):
    f = os.path.join(out, n)
    if os.path.isdir(f): shutil.rmtree(f)
    elif os.path.exists(f): os.remove(f)
os.makedirs(os.path.join(out, 'clips'), exist_ok=True); os.makedirs(os.path.join(out, 'vendor'), exist_ok=True); os.makedirs(os.path.join(out, 'fonts'), exist_ok=True)
html = open(os.path.join(R, 'index.html'), encoding='utf-8').read()
# fonts -> local files
faces = []
for pkg, fam, weights in [('fontsource-barlow-condensed-5.0.13', 'Barlow Condensed', [500, 600, 700]),
                          ('fontsource-ibm-plex-sans-5.0.20', 'IBM Plex Sans', [400, 500, 600, 700]),
                          ('fontsource-ibm-plex-mono-5.0.13', 'IBM Plex Mono', [400, 500])]:
    pb = os.path.join(V, 'fonts', pkg, 'package')
    for w in weights:
        css = open(os.path.join(pb, f'{w}.css')).read()
        for blk in re.findall(r'@font-face\s*\{[^}]*\}', css):
            m = re.search(r'url\(\./files/([^)]+?-(latin|latin-ext)-\d+-normal\.woff2)\)', blk)
            if not m: continue
            fn = m.group(1); shutil.copy(os.path.join(pb, 'files', fn), os.path.join(out, 'fonts', fn))
            ur = re.search(r'unicode-range:\s*([^;]+);', blk).group(1)
            faces.append(f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{w};font-display:swap;src:url(fonts/{fn}) format('woff2');unicode-range:{ur};}}")
html = re.sub(r'<link rel="preconnect"[^>]*>\s*', '', html)
html = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>', '<style>' + ''.join(faces) + '</style>', html)
if 'three.min.js' in html:  # 3D kullanan raporlar için yerel kopya
    shutil.copy(os.path.join(V, 'package', 'build', 'three.min.js'), os.path.join(out, 'vendor', 'three.min.js'))
    shutil.copy(os.path.join(V, 'package', 'examples', 'js', 'controls', 'OrbitControls.js'), os.path.join(out, 'vendor', 'OrbitControls.js'))
else: os.rmdir(os.path.join(out, 'vendor'))
if os.path.exists(os.path.join(R, 'og.png')): shutil.copy(os.path.join(R, 'og.png'), os.path.join(out, 'og.png'))
html = html.replace('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js', 'vendor/three.min.js')
html = html.replace('https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js', 'vendor/OrbitControls.js')
for f in glob.glob(os.path.join(R, 'clips', '*.mp4')) + glob.glob(os.path.join(R, 'clips', '*.jpg')): shutil.copy(f, os.path.join(out, 'clips'))
if not os.listdir(os.path.join(out, 'clips')): os.rmdir(os.path.join(out, 'clips'))
assert 'googleapis' not in html and 'cdnjs' not in html and 'jsdelivr' not in html
title = sys.argv[4] if len(sys.argv) > 4 else 'Ankara Barosu 67–50 Bilkent Cyberpark · Maç Analizi'
desc = sys.argv[5] if len(sys.argv) > 5 else 'Video ve resmi istatistiğe dayalı maç raporu: maç akışı, savunma tipleri, ısı haritaları, video ile senkron 3D pozisyon tekrarları ve öneriler.'
meta = (f'<meta name="robots" content="noindex, nofollow">\n<meta name="description" content="{desc}">\n'
        f'<meta property="og:type" content="website">\n<meta property="og:title" content="{title}">\n<meta property="og:description" content="{desc}">\n'
        f'<meta property="og:image" content="{base}og.png">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
        f'<meta property="og:url" content="{base}">\n<meta name="twitter:card" content="summary_large_image">\n<meta name="theme-color" content="#ffffff">\n')
j = html.index('</style>') + len('</style>')
doc = ('<!doctype html>\n<html lang="tr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' + meta
       + html[:j] + '\n<style>body{margin:0}img{max-width:100%}</style>\n</head>\n<body>\n' + html[j:] + '\n</body>\n</html>\n')
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(doc)
open(os.path.join(out, '.nojekyll'), 'w').write('')
open(os.path.join(out, 'robots.txt'), 'w').write('User-agent: *\nDisallow: /\n')
print('site built', out, 'base', base, sum(os.path.getsize(f) for f in glob.glob(os.path.join(out, '**', '*'), recursive=True) if os.path.isfile(f)) // 1024, 'KB')
