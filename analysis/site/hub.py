"""Sezon merkezi (docs/index.html): sıradaki maç, maç ve rapor listesi, sezon özeti (oynanan maçların resmi istatistiğinden)."""
import json, os, subprocess, sys, html as H

def _ff(path, us, opp, poss):
    d = json.load(open(path, encoding='utf-8')); a, b = d[us + '_total'], d[opp + '_total']
    fga = lambda t: t['2PA'] + t['3PA']; fgm = lambda t: t['2PM'] + t['3PM']
    return {'pts': a['PTS'], 'opp': b['PTS'], 'ppp': a['PTS'] / poss['us'], 'oppp': b['PTS'] / poss['opp'], 'to': a['TOV'], 'oto': b['TOV'],
            'orb': a['OREB'] / (a['OREB'] + b['DREB']), 'oorb': b['OREB'] / (b['OREB'] + a['DREB']),
            'efg': (fgm(a) + .5 * a['3PM']) / fga(a), 'oefg': (fgm(b) + .5 * b['3PM']) / fga(b), 'poss': poss['us'], 'oposs': poss['opp'],
            'raw': {'oreb': a['OREB'], 'dreb': a['DREB'], 'ooreb': b['OREB'], 'odreb': b['DREB'], 'fgm': fgm(a), 'fga': fga(a), '3pm': a['3PM'], 'ofgm': fgm(b), 'ofga': fga(b), 'o3pm': b['3PM']}}

def build_hub(S, ROOT, DOCS, BASE, reports, rpath, label, tarih, TYPES):
    n1 = lambda v: f'{v:.1f}'.replace('.', ',')
    pc = lambda v: '%' + f'{100 * v:.0f}'
    played = [m for m in sorted(S['matches'], key=lambda m: m['date']) if m['status'] == 'played']
    upcoming = [m for m in sorted(S['matches'], key=lambda m: m['date']) if m['status'] == 'upcoming']
    W = sum(m['score']['us'] > m['score']['opp'] for m in played); L = len(played) - W
    # sezon özeti
    rows, agg = [], {'pts': 0, 'opp': 0, 'poss': 0, 'oposs': 0, 'to': 0, 'oto': 0, 'oreb': 0, 'dreb': 0, 'ooreb': 0, 'odreb': 0, 'fgm': 0, 'fga': 0, '3pm': 0, 'ofgm': 0, 'ofga': 0, 'o3pm': 0}
    for m in played:
        st = m.get('stats')
        if not st: continue
        f = _ff(os.path.join(ROOT, st['official']), st['us'], st['opp'], st['poss'])
        for k in ('pts', 'opp', 'poss', 'oposs', 'to', 'oto'): agg[k] += f[k]
        for k, v in f['raw'].items(): agg[k] += v
        res = 'G' if m['score']['us'] > m['score']['opp'] else 'M'
        rows.append(f"<tr><td class='l' data-label='Tarih'>{tarih(m['date'])}</td><td class='l' data-label='Rakip'>{H.escape(m['opponent'])}</td><td data-label='Sonuç'><b class='{'good' if res == 'G' else 'bad'}'>{res}</b> {m['score']['us']}–{m['score']['opp']}</td>"
                    f"<td data-label='10 hücumda sayı'>{n1(10 * f['ppp'])} – {n1(10 * f['oppp'])}</td><td data-label='Top kaybı'>{f['to']} – {f['oto']}</td><td data-label='Hücum ribaundu'>{pc(f['orb'])} – {pc(f['oorb'])}</td><td data-label='Şut isabeti'>{pc(f['efg'])} – {pc(f['oefg'])}</td></tr>")
    if rows:
        g = len(rows)
        rows.append(f"<tr class='tot'><td class='l' colspan='2'>Sezon ({g} maç)</td><td data-label='Sayı (maç başı)'>{n1(agg['pts'] / g)} – {n1(agg['opp'] / g)}</td>"
                    f"<td data-label='10 hücumda sayı'>{n1(10 * agg['pts'] / agg['poss'])} – {n1(10 * agg['opp'] / agg['oposs'])}</td><td data-label='Top kaybı (maç başı)'>{n1(agg['to'] / g)} – {n1(agg['oto'] / g)}</td>"
                    f"<td data-label='Hücum ribaundu'>{pc(agg['oreb'] / (agg['oreb'] + agg['odreb']))} – {pc(agg['ooreb'] / (agg['ooreb'] + agg['dreb']))}</td>"
                    f"<td data-label='Şut isabeti'>{pc((agg['fgm'] + .5 * agg['3pm']) / agg['fga'])} – {pc((agg['ofgm'] + .5 * agg['o3pm']) / agg['ofga'])}</td></tr>")
    summary = ("<div class='tbl-wrap'><table class='tstack'><thead><tr><th class='l'>Tarih</th><th class='l'>Rakip</th><th>Sonuç</th><th>10 hücumda sayı</th><th>Top kaybı</th><th>Hücum ribaundu</th><th>Şut isabeti</th></tr></thead><tbody>"
               + ''.join(rows) + "</tbody></table></div><p class='cap'>Her hücrede önce biz, sonra rakip. Hücum ribaundu: kaçan şutların geri alınma oranı. Şut isabetinde üçlük 1,5 isabet sayılır. Sezon satırında sayı ve kayıp maç başı ortalama, oranlar toplamdan.</p>")
    # maç kartları
    def btns(m):
        out = []
        for typ in ('mac-onu', 'mac-sonu'):
            if typ in m['reports']: out.append(f"<a class='btn {'pri' if typ == 'mac-sonu' or m['status'] == 'upcoming' else ''}' href='{rpath(m, typ)}'>{TYPES[typ]} analizi →</a>")
        return ''.join(out)
    cards = []
    for m in sorted(S['matches'], key=lambda m: m['date'], reverse=True):
        sc = m.get('score'); st = m['status']
        badge = "<span class='badge next'>Sıradaki maç</span>" if st == 'upcoming' else (f"<span class='badge {'good' if sc['us'] > sc['opp'] else 'bad'}'>{'Galibiyet' if sc['us'] > sc['opp'] else 'Mağlubiyet'}</span>")
        cards.append(f"<article class='mcard {'up' if st == 'upcoming' else ''}'><div class='mc-top'><span class='eyebrow'>{tarih(m['date'], True)}</span>{badge}</div>"
                     f"<h3>{H.escape(label(m))}</h3><p class='cap'>{H.escape(m.get('competition', ''))}</p><div class='mc-btns'>{btns(m)}</div></article>")
    nxt = upcoming[0] if upcoming else None
    hero_next = (f"<div class='next'><span class='eyebrow'>Sıradaki maç · {tarih(nxt['date'], True)}</span><h2>{H.escape(S['team']['name'])} – {H.escape(nxt['opponent'])}</h2>"
                 f"<div class='mc-btns'>{btns(nxt)}</div></div>") if nxt else ''
    css = open(os.path.join(ROOT, 'analysis', 'site', 'hub.css'), encoding='utf-8').read()
    html = ('<title>Bilkent Cyberpark · Maç Analizleri 2026-27</title>\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap">\n'
            f'<style>{css}</style>\n'
            f"<header class='hero'><div class='wrap'><span class='eyebrow'>{H.escape(S['team']['league'])} · {S['season']} sezonu</span>"
            f"<h1>{H.escape(S['team']['name'])}<br><span class='muted'>Maç analizleri</span></h1>"
            f"<p class='lede'>Her maç için iki rapor: maçtan önce rakip analizi ve oyun planı, maçtan sonra video ve resmi istatistiğe dayalı analiz. Sezon özeti oynanan maçlarla birlikte büyür.</p>"
            f"<div class='rec'><div><b>{len(played)}</b><small>Maç</small></div><div><b>{W}–{L}</b><small>Galibiyet–Mağlubiyet</small></div><div><b>{len(reports)}</b><small>Rapor</small></div></div>{hero_next}</div></header>"
            f"<main><section class='wrap'><div class='sec-head'><span class='eyebrow'>Maçlar</span><h2>Maçlar ve raporlar</h2></div><div class='mgrid'>{''.join(cards)}</div></section>"
            f"<section class='wrap'><div class='sec-head'><span class='eyebrow'>Kümülatif</span><h2>Sezon özeti</h2><p>Oynanan maçların resmi istatistiğinden, aynı ölçülerle. Her maç raporu kendi içinde bağımsızdır; birikimli karşılaştırmalar burada ve maç önü raporlarında yer alır.</p></div>{summary}</section></main>"
            f"<footer><div class='wrap'><p>Adres düzeni: <span class='mono'>/&lt;tarih&gt;-&lt;rakip&gt;/mac-onu/</span> ve <span class='mono'>/&lt;tarih&gt;-&lt;rakip&gt;/mac-sonu/</span>. Sayfalar arama motorlarına kapalıdır; yalnızca linki olanlar açabilir.</p></div></footer>")
    src = os.path.join(ROOT, 'analysis', 'site', 'hub'); os.makedirs(src, exist_ok=True)
    open(os.path.join(src, 'index.html'), 'w', encoding='utf-8').write(html)
    subprocess.run([sys.executable, os.path.join(ROOT, 'analysis', 'scripts', 'build_site.py'), DOCS, BASE, src, S['team']['name'] + ' · Maç Analizleri ' + S['season'],
                    'Sezon merkezi: maç önü ve maç sonu analiz raporları, sezon özeti.'], check=True)
