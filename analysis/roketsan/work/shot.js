const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const w = +process.argv[3] || 390;
  const p = await b.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + process.argv[2]); await p.waitForTimeout(1500);
  const sel = process.argv[4];
  if (sel) { const el = await p.$(sel); await el.screenshot({ path: process.argv[5] }); }
  else await p.screenshot({ path: process.argv[5] || 'work/full.png', fullPage: true });
  const ov = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  console.log('errors', errs, 'hoverflow', ov, 'height', await p.evaluate(() => document.body.scrollHeight));
  await b.close();
})();
