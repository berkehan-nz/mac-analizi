// ---- Report components: heat maps, replay player, charts ----
function svgEl(container, vb, cls) {
  const s = el('svg', { viewBox: vb, class: cls || '', preserveAspectRatio: 'xMidYMid meet', role: 'img' });
  container.appendChild(s); return s;
}
const tip = (() => {
  let t;
  return {
    show(html, ev) {
      if (!t) { t = document.createElement('div'); t.className = 'tip'; document.body.appendChild(t); }
      t.innerHTML = html; t.hidden = false;
      const pad = 14, w = t.offsetWidth, h = t.offsetHeight;
      let x = ev.clientX + pad, y = ev.clientY + pad;
      if (x + w > innerWidth - 8) x = ev.clientX - w - pad;
      if (y + h > innerHeight - 8) y = ev.clientY - h - pad;
      t.style.left = x + 'px'; t.style.top = y + 'px';
    },
    hide() { if (t) t.hidden = true; }
  };
})();

// Heat map on half court. grid: {nx, ny, d0, d1, y0, y1, v:[[...]]} values normalized 0..1 ; d along court depth (0 baseline .. 14 half), y lateral
function heatHalf(container, grid, opts = {}) {
  const s = svgEl(container, '-8 -0.6 16 15.2', 'court-svg');
  const g0 = el('g', {}, s);
  halfCourt(g0);
  const n = heatHalf.n = (heatHalf.n || 0) + 1;
  const defs = el('defs', {}, s); const fl = el('filter', { id: 'hblur' + n, x: '-5%', y: '-5%', width: '110%', height: '110%' }, defs);
  el('feGaussianBlur', { stdDeviation: '0.35' }, fl);
  const clip = el('clipPath', { id: 'hclip' + n }, defs); el('rect', { x: -7.5, y: 0, width: 15, height: 14 }, clip);
  const outer = el('g', { 'clip-path': `url(#hclip${n})` }, s);
  const hg = el('g', { class: 'heat', filter: `url(#hblur${n})` }, outer);
  const { nx, ny, v } = grid;
  const dd = (grid.d1 - grid.d0) / nx, dy = (grid.y1 - grid.y0) / ny;
  let vmax = 0; v.forEach(r => r.forEach(x => { if (x > vmax) vmax = x; }));
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
    const val = v[i][j] / (vmax || 1);
    if (val < 0.04) continue;
    const d = grid.d0 + i * dd, y = grid.y0 + j * dy;
    const r = el('rect', { x: -(y + dy) - 0.02, y: d - 0.02, width: dy + 0.04, height: dd + 0.04, class: 'hcell', fill: opts.color || 'var(--bil)', 'fill-opacity': (0.08 + 0.82 * Math.pow(val, 0.8)).toFixed(3) }, hg);
    const pct = (100 * v[i][j] / grid.total).toFixed(1);
    const sh = ev => tip.show(`<b>${opts.label || ''}</b><br>Bu bölgede geçen süre payı: <b>%${pct}</b>`, ev);
    r.addEventListener('pointermove', sh); r.addEventListener('pointerdown', sh);
    r.addEventListener('mouseleave', tip.hide);
  }
  // redraw lines over heat
  const g1 = el('g', { class: 'over' }, s); halfCourt(g1);
  g1.querySelector('.court-floor').remove(); g1.querySelector('.court-paint').remove();
  return s;
}

// Shot map on half court: made = filled dot, missed = x
function shotMap(container, shots, opts = {}) {
  const s = svgEl(container, '-8 -0.6 16 15.2', 'court-svg');
  halfCourt(el('g', {}, s));
  const g = el('g', {}, s), col = opts.color || 'var(--bil)';
  shots.forEach(sh => {
    let m;
    if (sh.made) m = el('circle', { cx: -sh.y, cy: sh.d, r: 0.36, class: 'shot made', fill: col });
    else {
      m = el('g', { class: 'shot miss' });
      const r = 0.26; el('line', { x1: -sh.y - r, y1: sh.d - r, x2: -sh.y + r, y2: sh.d + r, stroke: col }, m); el('line', { x1: -sh.y - r, y1: sh.d + r, x2: -sh.y + r, y2: sh.d - r, stroke: col }, m);
      el('circle', { cx: -sh.y, cy: sh.d, r: 0.5, fill: 'transparent' }, m);
    }
    g.appendChild(m);
    const show = ev => tip.show(`<b>${sh.pts} sayılık şut · ${sh.made ? 'isabet' : 'kaçtı'}</b><br>${sh.zone}`, ev);
    m.addEventListener('pointermove', show); m.addEventListener('pointerdown', show); m.addEventListener('mouseleave', tip.hide);
  });
  return s;
}

function clipURL(id) {
  const B = window.CLIPS_B64;
  if (B && B[id]) {
    clipURL.c = clipURL.c || {};
    if (!clipURL.c[id]) {
      const bin = atob(B[id]), u8 = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
      clipURL.c[id] = URL.createObjectURL(new Blob([u8], { type: 'video/mp4' }));
    }
    return clipURL.c[id];
  }
  return `clips/${id}.mp4`;
}
// Replay player: video clip + synced court animation (2D SVG or 3D). frames at 2 fps starting at clip start.
function replayPlayer(container, rep) {
  const FPS = 2, N = rep.frames.length;
  const wrap = document.createElement('div'); wrap.className = 'replay'; container.appendChild(wrap);
  wrap.innerHTML = `<div class="rp-grid">
      <figure class="rp-video"><div class="rp-vbox"><video playsinline muted preload="metadata" poster="clips/${rep.id}.jpg" src="${clipURL(rep.id)}"></video><button class="rp-big" type="button" aria-label="Videoyu oynat"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z"/></svg></button><span class="rp-badge"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z"/></svg>Video · ${Math.round(N / FPS)} sn</span><span class="rp-spin" aria-hidden="true"></span></div><figcaption class="cap">Maç videosu · ${rep.sub}</figcaption></figure>
      <div class="rp-court"><div class="rp-tools"><div class="seg rp-mode" role="group"><button type="button" aria-pressed="true" data-m="2d">2D saha</button><button type="button" aria-pressed="false" data-m="3d">3D saha</button></div><span class="cap rp-hint" hidden>${matchMedia('(pointer: coarse)').matches ? 'İki parmakla döndürün ve yakınlaştırın' : 'Sürükleyerek döndürün, tekerlekle yakınlaştırın'}</span></div><div class="rp-board2d"></div><div class="rp-board3d" hidden></div></div>
    </div>
    <div class="rp-ctrl"><button class="rp-play" type="button" aria-label="Oynat">▶</button><input class="rp-scrub" type="range" min="0" max="${N - 1}" value="0" step="0.01" aria-label="Zaman"><button class="rp-snd" type="button" aria-label="Sesi aç">🔇</button><span class="rp-time mono"></span></div>
    <p class="rp-note"></p>`;
  const video = wrap.querySelector('video'), b2 = wrap.querySelector('.rp-board2d'), b3 = wrap.querySelector('.rp-board3d');
  const btn = wrap.querySelector('.rp-play'), scrub = wrap.querySelector('.rp-scrub'), tm = wrap.querySelector('.rp-time'), cap = wrap.querySelector('.rp-note'), snd = wrap.querySelector('.rp-snd');
  // Video: iOS/mobil tarayıcılar önceden yüklemez; oynat'a basınca play() her zaman çağrılır, video başlayana kadar animasyon bekler.
  const fig = wrap.querySelector('.rp-video'); let vErr = false, vOn = false, pendT = null;
  const vFail = () => { vErr = true; vOn = false; fig.classList.remove('loading'); fig.classList.add('novideo'); };
  video.addEventListener('error', vFail);
  video.addEventListener('playing', () => { vOn = true; fig.classList.remove('loading'); });
  video.addEventListener('waiting', () => { vOn = false; if (playing) fig.classList.add('loading'); });
  video.addEventListener('pause', () => { vOn = false; });
  video.addEventListener('loadedmetadata', () => { if (pendT != null) { video.currentTime = pendT; pendT = null; } });
  const seekV = t => { if (vErr) return; if (video.readyState >= 1) video.currentTime = t; else pendT = t; };
  wrap.querySelector('.rp-big').addEventListener('click', () => btn.click());
  // ---- 2D board ----
  const s = svgEl(b2, '-14.6 -8.1 29.2 16.2', 'court-svg full');
  fullCourt(el('g', {}, s));
  const defTeam = rep.team === 'BIL' ? 'AB' : 'BIL';
  const hull = el('polygon', { class: 'dhull ' + defTeam, points: '' }, el('g', {}, s));
  const trails = el('g', { class: 'trails' }, s), dots = el('g', {}, s);
  const leg = document.createElement('div'); leg.className = 'rp-legend';
  leg.innerHTML = `<span><i style="background:var(--bil)"></i>${NM.us}</span><span><i style="background:var(--ab)"></i>${NM.opp}</span><span><i class="hl"></i>Savunan takımın kapladığı alan</span><span>Çizgi: son 2 saniye</span>`;
  b2.parentNode.insertBefore(leg, b2.nextSibling);
  const pool = { BIL: [], AB: [] }, trailPool = {};
  const dot = (team, k) => pool[team][k] || (pool[team][k] = (() => { const g = el('g', { class: 'pdot ' + team }, dots); el('circle', { r: 0.42, class: 'pd-c' }, g); return g; })());
  function hull2(P) {
    if (P.length < 3) return [];
    P = P.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); const lo = [], up = [];
    for (const p of P) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (const p of P.slice().reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
    return lo.slice(0, -1).concat(up.slice(0, -1));
  }
  function render2D(f) {
    const i = Math.floor(f), u = f - i, A = rep.frames[i], B = rep.frames[Math.min(i + 1, N - 1)];
    Object.values(trailPool).forEach(pl => pl.setAttribute('points', ''));
    for (let j = Math.max(0, i - 4); j <= i; j++) rep.frames[j].p.forEach(p => {
      const key = p[0] + p[3]; const pl = trailPool[key] || (trailPool[key] = el('polyline', { class: 'trail ' + p[0] }, trails));
      pl.setAttribute('points', (pl.getAttribute('points') || '') + ` ${p[1].toFixed(2)},${(-p[2]).toFixed(2)}`);
    });
    const defPts = [];
    for (const team of ['BIL', 'AB']) {
      pool[team].forEach(g => g.setAttribute('visibility', 'hidden')); let k = 0;
      A.p.filter(p => p[0] === team).forEach(p => {
        const q = B.p.find(x => x[0] === team && x[3] === p[3]) || p;
        const x = p[1] + (q[1] - p[1]) * u, y = p[2] + (q[2] - p[2]) * u;
        const g = dot(team, k++); g.setAttribute('visibility', 'visible'); g.setAttribute('transform', `translate(${x.toFixed(2)},${(-y).toFixed(2)})`);
        if (team === defTeam) defPts.push([x, -y]);
      });
    }
    hull.setAttribute('points', hull2(defPts).map(p => p[0].toFixed(2) + ',' + p[1].toFixed(2)).join(' '));
  }
  // ---- 3D board (lazy) ----
  let mode = '2d', r3 = null;
  wrap.querySelectorAll('.rp-mode button').forEach(bt => bt.addEventListener('click', () => {
    mode = bt.dataset.m; wrap.querySelectorAll('.rp-mode button').forEach(x => x.setAttribute('aria-pressed', x === bt ? 'true' : 'false'));
    b2.hidden = mode !== '2d'; leg.hidden = mode !== '2d'; b3.hidden = mode !== '3d'; wrap.querySelector('.rp-hint').hidden = mode !== '3d';
    if (mode === '3d' && !r3) {
      if (window.THREE && THREE.OrbitControls) r3 = replay3D(b3, rep); else b3.innerHTML = '<p class="cap">3D görünüm için internet bağlantısı gerekiyor.</p>';
    }
    draw(curF);
  }));
  // ---- timeline ----
  let curF = 0, playing = false, last = 0;
  function noteAt(f) { for (let j = Math.round(f); j >= 0; j--) if (rep.frames[j] && rep.frames[j].note) return rep.frames[j].note; return rep.desc || ''; }
  function draw(f) {
    curF = Math.max(0, Math.min(N - 1, f));
    if (mode === '2d') render2D(curF); else if (r3) r3.render(curF);
    scrub.value = curF; cap.textContent = noteAt(curF);
    tm.textContent = `${rep.q}. çeyrek · ${(curF / FPS).toFixed(1).replace('.', ',')} sn`;
  }
  function tick(ts) {
    if (!playing) return;
    if (!vErr && vOn) draw(video.currentTime * FPS);
    else if (vErr) { const dt = last ? (ts - last) / 1000 : 0; draw(curF + dt * FPS); }
    last = ts;
    if (curF >= N - 1 || (!vErr && video.ended)) { playing = false; btn.textContent = '↺'; fig.classList.remove('is-playing', 'loading'); video.pause(); return; }
    requestAnimationFrame(tick);
  }
  btn.addEventListener('click', () => {
    if (playing) { playing = false; btn.textContent = '▶'; fig.classList.remove('is-playing', 'loading'); video.pause(); return; }
    if (curF >= N - 1) draw(0);
    playing = true; btn.textContent = '❚❚'; last = 0; fig.classList.add('is-playing');
    if (!vErr) { fig.classList.add('loading'); seekV(curF / FPS); const pr = video.play(); if (pr) pr.catch(e => { if (e && e.name !== 'AbortError') { vErr = true; vOn = false; fig.classList.remove('loading'); } }); }
    requestAnimationFrame(tick);
  });
  scrub.addEventListener('input', () => { const f = +scrub.value; draw(f); seekV(f / FPS); });
  snd.addEventListener('click', () => { video.muted = !video.muted; snd.textContent = video.muted ? '🔇' : '🔊'; snd.setAttribute('aria-label', video.muted ? 'Sesi aç' : 'Sesi kapat'); });
  video.addEventListener('click', () => btn.click());
  draw(0);
  return { dispose() { playing = false; video.pause(); if (r3) r3.dispose(); } };
}
function fmtClock(c) {
  if (c == null) return '';
  if (c < 60) return c.toFixed(1) + ' sn';
  const m = Math.floor(c / 60), s = Math.round(c % 60);
  return `${m}:${String(s).padStart(2, '0')}`;
}
