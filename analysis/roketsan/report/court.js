const NM = (window.DATA && window.DATA.names) || { us: 'Bilkent', opp: 'Ankara Barosu', oppShort: 'Baro' };
// ---- Court rendering engine (SVG, meters). FIBA 28 x 15. ----
const NS = 'http://www.w3.org/2000/svg';
function el(tag, attrs = {}, parent) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
// Half court, attacking basket at TOP. Input coords: d = distance from baseline (0..14), y = lateral (-7.5..7.5, + = far side / left in view)
// SVG: x = -y (so far side appears on the left when looking at basket from half-court) ; y = d
function halfCourt(svg, opts = {}) {
  const g = el('g', { class: 'court-lines' }, svg);
  const L = (pts) => el('polyline', { points: pts.map(p => `${-p[1]},${p[0]}`).join(' '), class: 'cl' }, g);
  const arc = (cd, cy, r, a0, a1, n = 48) => {
    const pts = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; pts.push([cd + r * Math.cos(a), cy + r * Math.sin(a)]); }
    return L(pts);
  };
  el('rect', { x: -7.5, y: 0, width: 15, height: 14, class: 'court-floor' }, g);
  // paint
  el('rect', { x: -2.45, y: 0, width: 4.9, height: 5.8, class: 'court-paint' }, g);
  L([[0, -7.5], [0, 7.5]]); L([[0, -7.5], [14, -7.5]]); L([[0, 7.5], [14, 7.5]]); L([[14, -7.5], [14, 7.5]]);
  L([[0, -2.45], [5.8, -2.45], [5.8, 2.45], [0, 2.45]]);
  arc(5.8, 0, 1.8, -Math.PI / 2, Math.PI / 2);                 // FT circle (outer half)
  const hoop = 1.575, ang = Math.asin(6.6 / 6.75);
  const p3 = [[0, 6.6]]; for (let i = 0; i <= 60; i++) { const a = ang - 2 * ang * i / 60; p3.push([hoop + 6.75 * Math.cos(a), 6.75 * Math.sin(a)]); } p3.push([0, -6.6]);
  L(p3);
  arc(hoop, 0, 1.25, -Math.PI / 2, Math.PI / 2);               // restricted area
  arc(14, 0, 1.8, Math.PI / 2, 1.5 * Math.PI);                 // center circle half
  el('line', { x1: -0.9, y1: 1.2, x2: 0.9, y2: 1.2, class: 'cl board' }, g); // backboard
  el('circle', { cx: 0, cy: hoop, r: 0.23, class: 'cl rim' }, g);
  return g;
}
function fullCourt(svg) {
  // full court horizontal: x in [-14,14] left->right, y court (+ far) -> svg -y
  const g = el('g', { class: 'court-lines' }, svg);
  const L = (pts) => el('polyline', { points: pts.map(p => `${p[0]},${-p[1]}`).join(' '), class: 'cl' }, g);
  el('rect', { x: -14, y: -7.5, width: 28, height: 15, class: 'court-floor' }, g);
  for (const s of [-1, 1]) {
    const bx = 14 * s, hoop = bx - s * 1.575;
    el('rect', { x: s < 0 ? -14 : 14 - 5.8, y: -2.45, width: 5.8, height: 4.9, class: 'court-paint' }, g);
    L([[bx, -2.45], [bx - s * 5.8, -2.45], [bx - s * 5.8, 2.45], [bx, 2.45]]);
    const ft = []; for (let i = 0; i <= 40; i++) { const a = -Math.PI / 2 + Math.PI * i / 40; ft.push([bx - s * 5.8 - s * 1.8 * Math.cos(a) * -1, 1.8 * Math.sin(a)]); }
    L(ft.map(p => [bx - s * 5.8 + (p[0] - (bx - s * 5.8)) * 1, p[1]]));
    const ang = Math.asin(6.6 / 6.75), p3 = [[bx, 6.6]];
    for (let i = 0; i <= 60; i++) { const a = ang - 2 * ang * i / 60; p3.push([hoop - s * 6.75 * Math.cos(a), 6.75 * Math.sin(a)]); }
    p3.push([bx, -6.6]); L(p3);
    const ra = []; for (let i = 0; i <= 30; i++) { const a = -Math.PI / 2 + Math.PI * i / 30; ra.push([hoop - s * 1.25 * Math.cos(a), 1.25 * Math.sin(a)]); } L(ra);
    el('circle', { cx: hoop, cy: 0, r: 0.23, class: 'cl rim' }, g);
    el('line', { x1: bx - s * 1.2, y1: -0.9, x2: bx - s * 1.2, y2: 0.9, class: 'cl board' }, g);
  }
  L([[-14, -7.5], [14, -7.5], [14, 7.5], [-14, 7.5], [-14, -7.5]]);
  L([[0, -7.5], [0, 7.5]]);
  el('circle', { cx: 0, cy: 0, r: 1.8, class: 'cl', fill: 'none' }, g);
  return g;
}
