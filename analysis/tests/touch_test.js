// Touch interaction test on emulated phone: swipe over 3D canvas must scroll the page; taps work; worm readable
const { chromium, devices } = require('playwright');
(async () => {
  const page_path = process.argv[2], outdir = process.argv[3];
  const V = require('path').join(__dirname, '..', 'vendor', 'package') + '/';
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 1 });
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.route('**/three.min.js', r => r.fulfill({ path: V + 'build/three.min.js', contentType: 'application/javascript' }));
  await p.route('**/OrbitControls.js', r => r.fulfill({ path: V + 'examples/js/controls/OrbitControls.js', contentType: 'application/javascript' }));
  await p.route('**/fonts.googleapis.com/**', r => r.abort());
  await p.goto('file://' + page_path); await p.waitForTimeout(2000);
  const cdp = await ctx.newCDPSession(p);
  async function swipe(x, y0, y1) {
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y: y0 }] });
    for (let k = 1; k <= 8; k++) await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x, y: y0 + (y1 - y0) * k / 8 }] });
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
    await p.waitForTimeout(400);
  }
  // 3D heat
  await p.evaluate(() => document.getElementById('heat-board').scrollIntoView({ block: 'start' }));
  await p.waitForTimeout(300);
  await p.tap('#heat-ctl button:text-is("3D")'); await p.waitForTimeout(2000);
  const box = await (await p.$('#heat-board canvas')).boundingBox();
  const y0 = await p.evaluate(() => scrollY);
  await swipe(box.x + box.width / 2, box.y + box.height * 0.8, box.y + box.height * 0.2);
  const y1 = await p.evaluate(() => scrollY);
  console.log('3D heat: one-finger swipe scrolled page by', Math.round(y1 - y0), 'px (should be > 0)');
  // worm screenshot
  await p.evaluate(() => document.getElementById('worm').scrollIntoView({ block: 'center' })); await p.waitForTimeout(300);
  await (await p.$('#worm')).screenshot({ path: outdir + '/t_worm.png' });
  const tiny = await p.evaluate(() => [...document.querySelectorAll('#worm text')].map(t => t.getBoundingClientRect().height).filter(h => h && h < 9).length);
  console.log('worm tiny labels:', tiny);
  // tap a worm marker -> replay switches
  await p.tap('#worm .wmark >> nth=4'); await p.waitForTimeout(1200);
  const sel = await p.evaluate(() => [...document.querySelectorAll('.rp-item')].findIndex(b => b.getAttribute('aria-pressed') === 'true'));
  console.log('tapped marker 5 -> selected replay index', sel);
  await p.tap('#rp-board .rp-play'); await p.waitForTimeout(2500);
  console.log('video t', await p.evaluate(() => document.querySelector('#rp-board video').currentTime.toFixed(2)));
  // 3D replay swipe
  await p.tap('#rp-board .rp-mode button[data-m="3d"]'); await p.waitForTimeout(1500);
  const box2 = await (await p.$('#rp-board canvas')).boundingBox();
  const z0 = await p.evaluate(() => scrollY);
  await swipe(box2.x + box2.width / 2, box2.y + box2.height * 0.8, box2.y + box2.height * 0.1);
  console.log('3D replay: swipe scrolled by', Math.round((await p.evaluate(() => scrollY)) - z0), 'px');
  await p.evaluate(() => document.getElementById('tekrar').scrollIntoView()); await p.waitForTimeout(300);
  await p.screenshot({ path: outdir + '/t_replay.png' });
  await p.evaluate(() => document.getElementById('dogrulama').scrollIntoView()); await p.waitForTimeout(300);
  await p.screenshot({ path: outdir + '/t_valid.png' });
  await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(200);
  await p.screenshot({ path: outdir + '/t_top.png' });
  await p.evaluate(() => document.getElementById('savunma').scrollIntoView()); await p.waitForTimeout(300);
  await p.evaluate(() => scrollBy(0, 700)); await p.waitForTimeout(300);
  await p.screenshot({ path: outdir + '/t_def.png' });
  console.log('errors', JSON.stringify(errs));
  await b.close();
})();
