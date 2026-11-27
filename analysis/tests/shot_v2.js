const { chromium } = require('playwright');
(async () => {
  const page_path = process.argv[2], outdir = process.argv[3];
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  const errs = [];
  const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  p.on('pageerror', e => errs.push('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  const V = require('path').join(__dirname, '..', 'vendor', 'package') + '/';
  await p.route('**/three.min.js', r => r.fulfill({ path: V + 'build/three.min.js', contentType: 'application/javascript' }));
  await p.route('**/OrbitControls.js', r => r.fulfill({ path: V + 'examples/js/controls/OrbitControls.js', contentType: 'application/javascript' }));
  await p.route('**/fonts.googleapis.com/**', r => r.abort());
  await p.goto('file://' + page_path); await p.waitForTimeout(2500);
  console.log('THREE loaded:', await p.evaluate(() => !!(window.THREE && THREE.OrbitControls)));
  await (await p.$('#akis')).screenshot({ path: outdir + '/v2_worm.png' });
  // replay: select 5th, play 4s (2D)
  await p.evaluate(() => window.showReplay(4)); await p.waitForTimeout(800);
  await p.click('#rp-board .rp-play'); await p.waitForTimeout(4000);
  const vt = await p.evaluate(() => { const v = document.querySelector('#rp-board video'); return v ? [v.readyState, v.currentTime.toFixed(2), v.paused] : null; });
  console.log('video state [readyState, currentTime, paused]:', JSON.stringify(vt));
  await (await p.$('#tekrar')).screenshot({ path: outdir + '/v2_replay2d.png' });
  // 3D mode
  await p.click('#rp-board .rp-mode button[data-m="3d"]'); await p.waitForTimeout(2500);
  await (await p.$('#tekrar')).screenshot({ path: outdir + '/v2_replay3d.png' });
  // heat 3D
  await p.click('#heat-ctl button:text-is("3D")'); await p.waitForTimeout(3500);
  await (await p.$('#heat-board')).screenshot({ path: outdir + '/v2_heat3d.png' });
  console.log('errors', JSON.stringify(errs));
  await b.close();
})();
