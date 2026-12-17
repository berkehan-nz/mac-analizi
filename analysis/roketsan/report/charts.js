// ---- Charts: score worm (lead over game time), quarter bars, four factors ----
// Score worm: series [{g: game seconds 0..2400, a, b}] -> lead = BIL - AB (positive = Bilkent ahead)
function scoreWorm(container, series, events, runs, marks) {
  // responsive: draw in real pixels of the container; redraw on width change
  if (!container._wormRO) {
    let lastW = 0;
    container._wormRO = new ResizeObserver(() => { const w = container.clientWidth; if (Math.abs(w - lastW) > 8) { lastW = w; container.innerHTML = ''; scoreWorm(container, series, events, runs, marks); } });
    container._wormRO.observe(container);
  }
  const W = Math.max(300, Math.round(container.clientWidth || 960)), narrow = W < 600;
  const H = narrow ? 270 : 300, m = { l: narrow ? 34 : 44, r: narrow ? 10 : 16, t: narrow ? 44 : 26, b: 30 };
  const s = svgEl(container, `0 0 ${W} ${H}`, 'chart');
  const xs = g => m.l + (W - m.l - m.r) * g / 2400;
  const leads = series.map(p => p.b - p.a);
  const lo = Math.min(-20, Math.min(...leads) - 2), hi = Math.max(10, Math.max(...leads) + 2);
  const ys = v => m.t + (H - m.t - m.b) * (hi - v) / (hi - lo);
  const grid = el('g', { class: 'grid' }, s);
  for (let v = Math.ceil(lo / 5) * 5; v <= hi; v += 5) {
    el('line', { x1: m.l, x2: W - m.r, y1: ys(v), y2: ys(v), class: v === 0 ? 'base' : 'hair' }, grid);
    const t = el('text', { x: m.l - 8, y: ys(v) + 4, class: 'tick', 'text-anchor': 'end' }, grid);
    t.textContent = v > 0 ? '+' + v : v;
  }
  for (let q = 0; q <= 4; q++) {
    el('line', { x1: xs(q * 600), x2: xs(q * 600), y1: m.t, y2: H - m.b, class: 'hair' }, grid);
    if (q < 4) { const t = el('text', { x: xs(q * 600 + 300), y: H - 10, class: 'tick', 'text-anchor': 'middle' }, grid); t.textContent = narrow ? `${q + 1}Ç` : `${q + 1}. Çeyrek`; }
  }
  // runs bands
  (runs || []).forEach(r => {
    const b = el('rect', { x: xs(r.g0), y: m.t, width: Math.max(2, xs(r.g1) - xs(r.g0)), height: H - m.t - m.b, class: 'runband ' + r.team }, s);
    b.addEventListener('pointermove', ev => { if (ev.pointerType === 'mouse') tip.show(`<b>${r.label}</b><br>${r.desc}`, ev); }); b.addEventListener('mouseleave', tip.hide);
  });
  // area split above/below zero
  const pts = series.map(p => [xs(p.g), ys(p.b - p.a)]);
  const stepPts = []; pts.forEach((p, i) => { if (i) stepPts.push([p[0], pts[i - 1][1]]); stepPts.push(p); });
  const dLine = 'M' + stepPts.map(p => p.map(v => v.toFixed(1)).join(',')).join('L');
  const z = ys(0).toFixed(1);
  const dArea = dLine + `L${stepPts[stepPts.length - 1][0].toFixed(1)},${z}L${stepPts[0][0].toFixed(1)},${z}Z`;
  const defs = el('defs', {}, s);
  const cpA = el('clipPath', { id: 'cpAbove' }, defs); el('rect', { x: 0, y: 0, width: W, height: ys(0) }, cpA);
  const cpB = el('clipPath', { id: 'cpBelow' }, defs); el('rect', { x: 0, y: ys(0), width: W, height: H }, cpB);
  el('path', { d: dArea, class: 'area bil', 'clip-path': 'url(#cpAbove)' }, s);
  el('path', { d: dArea, class: 'area ab', 'clip-path': 'url(#cpBelow)' }, s);
  el('path', { d: dLine, class: 'wline' }, s);
  // labels
  const la = el('text', { x: W - m.r - 6, y: m.t + 13, class: 'lbl bil', 'text-anchor': 'end' }, s); la.textContent = '▲ ' + NM.us + ' önde';
  const lb = el('text', { x: m.l + 6, y: H - m.b - 7, class: 'lbl ab' }, s); lb.textContent = narrow ? '▼ ' + NM.oppShort + ' önde' : '▼ ' + NM.opp + ' önde';
  // replay markers (drawn after hit layer below)
  const placed = [];
  const drawMarks = () => (marks || []).forEach(mk => {
    if (mk.g == null) return;
    let p = series[0]; for (const q of series) { if (q.g <= mk.g) p = q; else break; }
    const R = narrow ? 10 : 8, x = xs(mk.g); let lift = 16;
    // avoid overlapping a previously placed marker: stack it higher
    while (placed.some(o => Math.abs(o.x - x) < 2 * R + 2 && Math.abs(o.y - (ys(p.b - p.a) - lift)) < 2 * R + 2)) lift += 2 * R + 3;
    const y = ys(p.b - p.a) - lift; placed.push({ x, y });
    const g = el('g', { class: 'wmark ' + mk.team, transform: `translate(${x.toFixed(1)},${y.toFixed(1)})`, tabindex: '0', role: 'button', 'aria-label': mk.title }, s);
    el('line', { x1: 0, y1: R, x2: 0, y2: lift, stroke: 'var(--muted)', 'stroke-width': 1 }, g);
    el('circle', { r: R }, g); el('circle', { r: R + 6, fill: 'transparent', stroke: 'none' }, g); const t = el('text', { y: 3.5 }, g); t.textContent = mk.i + 1;
    g.addEventListener('click', () => window.showReplay && window.showReplay(mk.i));
    g.addEventListener('keydown', ev => { if (ev.key === 'Enter') window.showReplay && window.showReplay(mk.i); });
    g.addEventListener('mousemove', ev => tip.show(`<b>Video kesiti ${mk.i + 1}</b><br>${mk.title}`, ev)); g.addEventListener('mouseleave', tip.hide);
  });
  // crosshair
  const ch = el('line', { y1: m.t, y2: H - m.b, class: 'cross', visibility: 'hidden' }, s);
  const hit = el('rect', { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, fill: 'transparent' }, s);
  const onMove = ev => {
    const r = s.getBoundingClientRect(); const gx = (ev.clientX - r.left) / r.width * W;
    const g = Math.max(0, Math.min(2400, (gx - m.l) / (W - m.l - m.r) * 2400));
    let p = series[0]; for (const q of series) { if (q.g <= g) p = q; else break; }
    ch.setAttribute('x1', xs(g)); ch.setAttribute('x2', xs(g)); ch.setAttribute('visibility', 'visible');
    const q = Math.min(3, Math.floor(g / 600)), rem = 600 - (g - q * 600);
    tip.show(`<b>${q + 1}. çeyrek · ${fmtClock(rem)}</b><br>${NM.us} <b>${p.b}</b> – <b>${p.a}</b> ${NM.opp}`, ev);
  };
  hit.addEventListener('pointermove', onMove); hit.addEventListener('pointerdown', onMove);
  hit.addEventListener('mouseleave', () => { ch.setAttribute('visibility', 'hidden'); tip.hide(); });
  drawMarks();
  return s;
}
// Paired horizontal bars for a metric list: [{label, bil, ab, fmt, better:'high'|'low', note}]
function pairedBars(container, rows) {
  const box = document.createElement('div'); box.className = 'pbars'; container.appendChild(box);
  rows.forEach(r => {
    const max = Math.max(r.bil, r.ab) * 1.15 || 1;
    const bilBetter = r.better === 'high' ? r.bil > r.ab : r.bil < r.ab;
    const row = document.createElement('div'); row.className = 'pb-row';
    row.innerHTML = `<div class="pb-lab"><span>${r.label}</span>${r.note ? `<small>${r.note}</small>` : ''}</div>
      <div class="pb-bars">
        <div class="pb-line"><span class="pb-bar bil" style="width:${(100 * r.bil / max).toFixed(1)}%"></span><b class="mono">${r.fmt(r.bil)}</b>${bilBetter ? '<i class="pb-win">' + NM.us + ' üstün</i>' : ''}</div>
        <div class="pb-line"><span class="pb-bar ab" style="width:${(100 * r.ab / max).toFixed(1)}%"></span><b class="mono">${r.fmt(r.ab)}</b>${!bilBetter ? '<i class="pb-win ab">' + NM.oppShort + ' üstün</i>' : ''}</div>
      </div>`;
    box.appendChild(row);
  });
  return box;
}
