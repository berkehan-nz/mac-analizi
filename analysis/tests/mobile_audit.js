// Mobile UX audit: overflow per section, tiny text, tap targets, full-page shots per device
const { chromium, devices } = require('playwright');
(async () => {
  const page_path = process.argv[2], outdir = process.argv[3];
  const V = require('path').join(__dirname, '..', 'vendor', 'package') + '/';
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  for (const dn of (process.argv[4] || 'iPhone SE,iPhone 13,Pixel 7').split(',')) {
    const ctx = await b.newContext({ ...devices[dn], deviceScaleFactor: 1 });
    const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(e.message));
    await p.route('**/three.min.js', r => r.fulfill({ path: V + 'build/three.min.js', contentType: 'application/javascript' }));
    await p.route('**/OrbitControls.js', r => r.fulfill({ path: V + 'examples/js/controls/OrbitControls.js', contentType: 'application/javascript' }));
    await p.route('**/fonts.googleapis.com/**', r => r.abort());
    await p.goto('file://' + page_path); await p.waitForTimeout(2000);
    const rep = await p.evaluate(() => {
      const vw = innerWidth, out = { vw, overflow: [], tinyText: [], smallTargets: [] };
      document.querySelectorAll('body *').forEach(e => {
        const r = e.getBoundingClientRect(); if (!r.width) return;
        const inScroller = e.closest('.tbl-wrap, .rp-list, .nav .links');
        if (!inScroller && (r.right > vw + 1 || r.left < -1)) out.overflow.push(e.tagName + '.' + (e.className.baseVal ?? e.className) + ' ' + Math.round(r.left) + '-' + Math.round(r.right));
      });
      // SVG text rendered size
      document.querySelectorAll('svg text').forEach(t => { const r = t.getBoundingClientRect(); if (r.height && r.height < 9) out.tinyText.push((t.textContent || '').slice(0, 14) + ' h=' + r.height.toFixed(1)); });
      document.querySelectorAll('button, a, input[type=range]').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.height < 32) && !e.closest('.nav')) out.smallTargets.push(e.tagName + ' "' + (e.textContent || '').trim().slice(0, 18) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height)); });
      out.overflow = [...new Set(out.overflow)].slice(0, 15); out.tinyText = [...new Set(out.tinyText)].slice(0, 12); out.smallTargets = [...new Set(out.smallTargets)].slice(0, 12);
      out.scrollW = document.documentElement.scrollWidth;
      return out;
    });
    console.log('==', dn, JSON.stringify(rep, null, 0), 'errors', JSON.stringify(errs));
    await p.screenshot({ path: outdir + '/audit_' + dn.replace(/ /g, '_') + '.png', fullPage: true });
    await ctx.close();
  }
  await b.close();
})();
