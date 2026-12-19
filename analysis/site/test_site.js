// Yerel test: cd docs && python3 -m http.server 8765 &  ardından  node analysis/site/test_site.js
// Kontroller: yönlendirmeler, 360/1280 px taşma, kırık bağlantı, konsol hatası, video oynatma.
const { chromium } = require('playwright');
const B = 'http://localhost:8765/';
(async () => {
  const b = await chromium.launch();
  // yönlendirmeler
  for (const [from, to] of [['cyberpark-roketsan/', '2026-12-13-roketsan/mac-sonu/'], ['2026-12-20-ing/', '2026-12-20-ing/mac-onu/'], ['2026-11-15-ankara-barosu/', '2026-11-15-ankara-barosu/mac-sonu/']]) {
    const p = await b.newPage(); await p.goto(B + from); await p.waitForURL('**/' + to.replace(/\/$/, '') + '/**', { timeout: 5000 }).catch(() => {});
    console.log('redirect', from, '->', p.url().slice(B.length), p.url().endsWith(to) ? 'OK' : 'FAIL'); await p.close();
  }
  for (const u of ['', '2026-12-20-ing/mac-onu/', '2026-12-13-roketsan/mac-sonu/', '2026-11-15-ankara-barosu/mac-sonu/']) {
    for (const w of [360, 1280]) {
      const p = await b.newPage({ viewport: { width: w, height: 860 } }); const errs = [];
      p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
      p.on('requestfailed', r => errs.push('FAIL ' + r.url())); p.on('response', r => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
      await p.goto(B + u, { waitUntil: 'networkidle' }); await p.waitForTimeout(800);
      const r = await p.evaluate(() => ({ ov: document.documentElement.scrollWidth - innerWidth,
        wide: [...document.querySelectorAll('main *, header *')].filter(e => e.getBoundingClientRect().right > innerWidth + 1 && !e.closest('.tbl-wrap') && !e.closest('.nav') && !e.closest('.links')).map(e => e.tagName + '.' + e.className).slice(0, 3),
        links: [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href')).filter(h => !h.startsWith('#') && !h.startsWith('http')),
        brand: (document.querySelector('.nav .brand') || {}).textContent, fonts: document.fonts.status, jargon: ['100 hücum', 'TS%', 'eFG', 'PPP'].filter(x => document.body.innerText.includes(x)) }));
      console.log(u || '/', w, JSON.stringify(r).slice(0, 420), errs.slice(0, 4));
      if (w === 360) for (const h of r.links) { const q = await b.newPage(); const resp = await q.goto(new URL(h, B + u).href); if (!resp || resp.status() >= 400) console.log('  BROKEN', h); await q.close(); }
      await p.close();
    }
  }
  // video oynat
  const p = await b.newPage({ viewport: { width: 390, height: 860 } }); await p.goto(B + '2026-12-20-ing/mac-onu/', { waitUntil: 'networkidle' });
  const f = p.locator('.vclip').first(); await f.scrollIntoViewIfNeeded(); await f.locator('.vplay').click(); await p.waitForTimeout(2500);
  console.log('video', await p.evaluate(() => { const v = document.querySelector('.vclip video'); return { t: v.currentTime.toFixed(1), paused: v.paused, cls: v.parentElement.className, w: v.videoWidth }; }));
  await b.close();
})();
