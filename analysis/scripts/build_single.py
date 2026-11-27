"""Single self-contained HTML: inline fonts, three.js, video clips (base64 -> blob at runtime)."""
import base64, os, re, glob, json
B = os.path.join(os.path.dirname(__file__), '..'); R = os.path.join(B, 'report'); V = os.path.join(B, 'vendor')
html = open(os.path.join(R, 'index.html'), encoding='utf-8').read()
# --- fonts ---
faces = []
for pkg, fam, weights in [('fontsource-barlow-condensed-5.0.13', 'Barlow Condensed', [500, 600, 700]),
                          ('fontsource-ibm-plex-sans-5.0.20', 'IBM Plex Sans', [400, 500, 600, 700]),
                          ('fontsource-ibm-plex-mono-5.0.13', 'IBM Plex Mono', [400, 500])]:
    base = os.path.join(V, 'fonts', pkg, 'package')
    for w in weights:
        css = open(os.path.join(base, f'{w}.css')).read()
        for blk in re.findall(r'@font-face\s*\{[^}]*\}', css):
            m = re.search(r'url\(\./files/([^)]+?(latin|latin-ext)-\d+-normal\.woff2)\)', blk)
            if not m or m.group(2) not in ('latin', 'latin-ext'): continue
            if '-ext-' in m.group(1) and m.group(2) == 'latin': continue
            ur = re.search(r'unicode-range:\s*([^;]+);', blk).group(1)
            data = base64.b64encode(open(os.path.join(base, 'files', m.group(1)), 'rb').read()).decode()
            faces.append(f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{data}) format('woff2');unicode-range:{ur};}}")
html = re.sub(r'<link rel="preconnect"[^>]*>\s*', '', html)
html = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>', '<style>' + ''.join(faces) + '</style>', html)
# --- three.js inline ---
three = open(os.path.join(V, 'package', 'build', 'three.min.js'), encoding='utf-8').read()
orbit = open(os.path.join(V, 'package', 'examples', 'js', 'controls', 'OrbitControls.js'), encoding='utf-8').read()
html = html.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>', '<script>' + three.replace('</script', '<\\/script') + '</script>')
html = html.replace('<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>', '<script>' + orbit.replace('</script', '<\\/script') + '</script>')
# --- clips ---
clips = {os.path.basename(f)[:-4]: base64.b64encode(open(f, 'rb').read()).decode() for f in sorted(glob.glob(os.path.join(R, 'clips', '*.mp4')))}
html = html.replace('<script>window.DATA =', '<script>window.CLIPS_B64 = ' + json.dumps(clips) + ';</script>\n<script>window.DATA =', 1)
assert 'googleapis' not in html and 'cdnjs' not in html and 'jsdelivr' not in html, 'external refs remain'
# --- full document skeleton ---
j = html.index('</style>') + len('</style>')
doc = ('<!doctype html>\n<html lang="tr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
       + html[:j] + '\n<style>body{margin:0}img{max-width:100%}</style>\n</head>\n<body>\n' + html[j:] + '\n</body>\n</html>\n')
out = os.path.join(R, 'Baro-Bilkent-Mac-Analizi.html'); open(out, 'w', encoding='utf-8').write(doc)
print('single file', out, round(len(doc.encode()) / 1e6, 2), 'MB', 'fonts', len(faces), 'clips', list(clips))
