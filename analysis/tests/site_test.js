// Serve-based site test: OG image capture + multi-device checks with ALL external requests blocked
const { chromium, devices } = require('playwright');
(async () => {
  const url = process.argv[2], outdir = process.argv[3], siteDir = process.argv[4];
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  // OG image 1200x630 from hero
  {
    const p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
    await p.route(u => !u.href.startsWith(url), r => r.abort());
    await p.goto(url); await p.waitForTimeout(1500);
    await p.addStyleTag({ content: '.nav,main,footer{display:none!important} .hero{padding-block:34px 22px!important;border:0!important} .kpis{margin-top:18px!important}' });
    await p.waitForTimeout(300);
    await p.screenshot({ path: siteDir + '/og.png', clip: { x: 0, y: 0, width: 1200, height: 630 } });
    await p.close();
  }
  for (const dn of ['iPhone SE', 'iPhone 13', 'Pixel 7', 'Galaxy S9+', 'iPad Mini']) {
    const ctx = await b.newContext({ ...devices[dn], deviceScaleFactor: 1 });
    const p = await ctx.newPage(); const errs = [], ext = [];
    p.on('pageerror', e => errs.push(e.message));
    p.on('requestfailed', r => errs.push('failed ' + r.url().slice(-40)));
    await p.route(u => !u.href.startsWith(url), r => { ext.push(r.request().url()); r.abort(); });
    await p.goto(url); await p.waitForTimeout(1800);
    const res = await p.evaluate(async () => {
      const o = { sw: document.documentElement.scrollWidth, vw: innerWidth, three: !!(window.THREE && THREE.OrbitControls) };
      o.fontsOK = document.fonts.check('700 20px "Barlow Condensed"') && document.fonts.check('400 15px "IBM Plex Sans"');
      o.tiny = [...document.querySelectorAll('svg text')].filter(t => { const h = t.getBoundingClientRect().height; return h && h < 9; }).length;
      return o;
    });
    await p.evaluate(() => window.showReplay(2)); await p.waitForTimeout(500);
    await p.tap('#rp-board .rp-play'); await p.waitForTimeout(2000);
    res.video = await p.evaluate(() => +document.querySelector('#rp-board video').currentTime.toFixed(2));
    await p.tap('#rp-board .rp-mode button[data-m="3d"]'); await p.waitForTimeout(1200);
    res.canvas3d = await p.evaluate(() => !!document.querySelector('#rp-board canvas'));
    console.log(dn.padEnd(11), JSON.stringify(res), 'external:', ext.length, 'errors:', JSON.stringify(errs));
    if (dn === 'Pixel 7') await p.screenshot({ path: outdir + '/site_pixel_replay.png' });
    await ctx.close();
  }
  await b.close();
})();
