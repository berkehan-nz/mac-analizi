// ---- 3D views (three.js r128): court texture, 3D heat columns, 3D replay ----
const C3 = {
  bil: 0xd7263d, ab: 0x2f6fb0, floor: '#ecd9b8', paint: '#cfdcec', line: 'rgba(20,32,46,0.75)', ink: 0x14202e
};
function courtTexture(half) {
  // draws court lines onto a canvas; full court: 28x15 m (+1 m margin); half: 14x15 (+margin)
  const PX = 64, mx = 1, W = (half ? 14 : 28) + 2 * mx, H = 15 + 2 * mx;
  const cv = document.createElement('canvas'); cv.width = W * PX; cv.height = H * PX;
  const g = cv.getContext('2d');
  g.fillStyle = '#e4ecf4'; g.fillRect(0, 0, cv.width, cv.height);
  const X = x => (x + (half ? 0 : 14) + mx) * PX, Y = y => (7.5 - y + mx) * PX; // court coords -> px (half: x = d from baseline)
  g.fillStyle = C3.floor; g.fillRect(X(half ? 0 : -14), Y(7.5), (half ? 14 : 28) * PX, 15 * PX);
  g.strokeStyle = C3.line; g.lineWidth = 0.07 * PX; g.lineJoin = 'round';
  const ends = half ? [{ bx: 0, s: 1 }] : [{ bx: -14, s: 1 }, { bx: 14, s: -1 }];
  for (const { bx, s } of ends) {
    g.fillStyle = C3.paint; g.fillRect(Math.min(X(bx), X(bx + s * 5.8)), Y(2.45), 5.8 * PX, 4.9 * PX);
    g.strokeRect(Math.min(X(bx), X(bx + s * 5.8)), Y(2.45), 5.8 * PX, 4.9 * PX);
    const hoop = bx + s * 1.575, ang = Math.asin(6.6 / 6.75);
    g.beginPath(); g.moveTo(X(bx), Y(6.6));
    for (let i = 0; i <= 60; i++) { const a = ang - 2 * ang * i / 60; g.lineTo(X(hoop + s * 6.75 * Math.cos(a)), Y(6.75 * Math.sin(a))); }
    g.lineTo(X(bx), Y(-6.6)); g.stroke();
    g.beginPath(); for (let i = 0; i <= 40; i++) { const a = -Math.PI / 2 + Math.PI * i / 40; const px = X(bx + s * 5.8 + s * 1.8 * Math.cos(a)), py = Y(1.8 * Math.sin(a)); i ? g.lineTo(px, py) : g.moveTo(px, py); } g.stroke();
    g.beginPath(); for (let i = 0; i <= 30; i++) { const a = -Math.PI / 2 + Math.PI * i / 30; const px = X(hoop + s * 1.25 * Math.cos(a)), py = Y(1.25 * Math.sin(a)); i ? g.lineTo(px, py) : g.moveTo(px, py); } g.stroke();
  }
  g.strokeRect(X(half ? 0 : -14), Y(7.5), (half ? 14 : 28) * PX, 15 * PX);
  g.beginPath(); g.arc(X(half ? 14 : 0), Y(0), 1.8 * PX, 0, 2 * Math.PI); g.stroke();
  if (!half) { g.beginPath(); g.moveTo(X(0), Y(7.5)); g.lineTo(X(0), Y(-7.5)); g.stroke(); }
  const tex = new THREE.CanvasTexture(cv); tex.anisotropy = 4;
  return { tex, W, H };
}
function makeScene(container, opts) {
  const w = container.clientWidth || 600, h = Math.round(w * (opts.aspect || 0.62));
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1)); renderer.setSize(w, h);
  renderer.setClearColor(0xffffff, 1);
  container.appendChild(renderer.domElement); renderer.domElement.className = 'three-canvas';
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(38, w / h, 0.1, 200);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xb9c4d0, 0.85));
  const dl = new THREE.DirectionalLight(0xffffff, 0.55); dl.position.set(-8, 20, 12); scene.add(dl);
  const controls = new THREE.OrbitControls(cam, renderer.domElement);
  controls.enableDamping = true; controls.dampingFactor = 0.08; controls.maxPolarAngle = Math.PI * 0.47; controls.minDistance = 8; controls.maxDistance = 60;
  // phones: one finger scrolls the page, two fingers rotate/zoom the scene
  controls.touches = { ONE: -1, TWO: THREE.TOUCH.DOLLY_ROTATE };
  renderer.domElement.style.touchAction = 'pan-y';
  const passOneFinger = e => { if (e.touches && e.touches.length < 2) e.stopPropagation(); };
  container.addEventListener('touchstart', passOneFinger, { capture: true, passive: true });
  container.addEventListener('touchmove', passOneFinger, { capture: true, passive: true });
  controls.addEventListener('start', () => { controls.autoRotate = false; });
  let alive = true;
  const ro = new ResizeObserver(() => {
    const W2 = container.clientWidth; if (!W2) return; const H2 = Math.round(W2 * (opts.aspect || 0.62));
    renderer.setSize(W2, H2); cam.aspect = W2 / H2; cam.updateProjectionMatrix();
  });
  ro.observe(container);
  const hooks = [];
  (function loop() { if (!alive) return; controls.update(); hooks.forEach(f => f()); renderer.render(scene, cam); requestAnimationFrame(loop); })();
  return { scene, cam, controls, renderer, hooks, dispose() { alive = false; ro.disconnect(); renderer.dispose(); } };
}
function addHoop(scene, x, s) {
  const mat = new THREE.MeshStandardMaterial({ color: 0xd9dee5, roughness: 0.6 });
  const board = new THREE.Mesh(new THREE.BoxGeometry(0.05, 1.05, 1.8), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.55 }));
  board.position.set(x + s * 1.2, 3.35, 0); scene.add(board);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.23, 0.02, 8, 24), new THREE.MeshStandardMaterial({ color: 0xe0661b }));
  rim.rotation.x = Math.PI / 2; rim.position.set(x + s * 1.575, 3.05, 0); scene.add(rim);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 3.4, 8), mat); pole.position.set(x - s * 0.6, 1.7, 0); scene.add(pole);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.08, 0.08), mat); arm.position.set(x + s * 0.3, 3.3, 0); scene.add(arm);
}
// 3D heat: grid {nx,ny,d0,d1,y0,y1,v} on half court; d = distance from baseline, y = attacker-left lateral
function heat3D(container, grid, color) {
  container.innerHTML = '';
  const S = makeScene(container, { aspect: 0.8 });
  const { tex, W, H } = courtTexture(true);
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map: tex }));
  plane.rotation.x = -Math.PI / 2; plane.position.set(W / 2 - 1, 0, 0); scene_add(S.scene, plane);
  addHoop(S.scene, 0, 1);
  const { nx, ny, v } = grid; const dd = (grid.d1 - grid.d0) / nx, dy = (grid.y1 - grid.y0) / ny;
  let vmax = 0; v.forEach(r => r.forEach(x => { if (x > vmax) vmax = x; }));
  const geo = new THREE.BoxGeometry(dd * 0.78, 1, dy * 0.78);
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6, metalness: 0.0 });
  const cells = []; for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const val = v[i][j] / (vmax || 1); if (val > 0.16 && grid.d0 + (i + 0.5) * dd < 14) cells.push([i, j, val]); }
  const inst = new THREE.InstancedMesh(geo, mat, cells.length);
  const m4 = new THREE.Matrix4(), col = new THREE.Color();
  const base = new THREE.Color(0xffffff), tc = new THREE.Color(color);
  const targets = cells.map(([i, j, val]) => 0.05 + 5.0 * Math.pow(val, 1.8));
  cells.forEach(([i, j, val], k) => {
    col.copy(base).lerp(tc, 0.12 + 0.88 * Math.pow(val, 1.3)); inst.setColorAt(k, col);
  });
  let grow = 0;
  function place() {
    cells.forEach(([i, j], k) => {
      const hgt = Math.max(0.02, targets[k] * grow);
      // world: x along court length (d), z lateral; attacker-left (+y) shown on the left when viewed from half court looking at basket
      m4.makeScale(1, hgt, 1); m4.setPosition(grid.d0 + (i + 0.5) * dd, hgt / 2, (grid.y0 + (j + 0.5) * dy));
      inst.setMatrixAt(k, m4);
    });
    inst.instanceMatrix.needsUpdate = true;
  }
  place(); if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
  S.scene.add(inst);
  S.hooks.push(() => { if (grow < 1) { grow = Math.min(1, grow + 0.025); place(); } });
  S.cam.position.set(21, 15, 11); S.controls.target.set(6, 0, 0); S.cam.lookAt(6, 0, 0);
  S.controls.autoRotate = true; S.controls.autoRotateSpeed = 0.8;
  return S;
}
function scene_add(scene, o) { scene.add(o); }
// 3D replay: returns {render(fFloat)} to be driven by the 2D player / video
function replay3D(container, rep) {
  container.innerHTML = '';
  const S = makeScene(container, { aspect: 0.56 });
  const { tex, W, H } = courtTexture(false);
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map: tex }));
  plane.rotation.x = -Math.PI / 2; S.scene.add(plane);
  addHoop(S.scene, -14, 1); addHoop(S.scene, 14, -1);
  const pool = { BIL: [], AB: [] };
  const mk = team => {
    const g = new THREE.Group(); const c = team === 'BIL' ? C3.bil : C3.ab;
    const body = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.32, 1.45, 16), new THREE.MeshStandardMaterial({ color: c, roughness: 0.5 }));
    body.position.y = 0.73; g.add(body);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 12), new THREE.MeshStandardMaterial({ color: 0xf0d2b6, roughness: 0.7 }));
    head.position.y = 1.68; g.add(head);
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.55, 28), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.45, side: THREE.DoubleSide }));
    ring.rotation.x = -Math.PI / 2; ring.position.y = 0.02; g.add(ring);
    S.scene.add(g); return g;
  };
  const trailMat = { BIL: new THREE.LineBasicMaterial({ color: C3.bil, transparent: true, opacity: 0.5 }), AB: new THREE.LineBasicMaterial({ color: C3.ab, transparent: true, opacity: 0.5 }) };
  const trails = {};
  const defTeam = rep.team === 'BIL' ? 'AB' : 'BIL';
  const hullMat = new THREE.MeshBasicMaterial({ color: defTeam === 'BIL' ? C3.bil : C3.ab, transparent: true, opacity: 0.16, side: THREE.DoubleSide });
  let hullMesh = null;
  function render(f) {
    const i = Math.floor(f), u = f - i, A = rep.frames[i], B = rep.frames[Math.min(i + 1, rep.frames.length - 1)];
    const defPts = [];
    for (const team of ['BIL', 'AB']) {
      pool[team].forEach(g => g.visible = false);
      let k = 0;
      A.p.filter(p => p[0] === team).forEach(p => {
        const q = B.p.find(x => x[0] === team && x[3] === p[3]) || p;
        const x = p[1] + (q[1] - p[1]) * u, y = p[2] + (q[2] - p[2]) * u;
        if (!pool[team][k]) pool[team][k] = mk(team);
        const g = pool[team][k++]; g.visible = true; g.position.set(x, 0, -y);
        if (team === defTeam) defPts.push([x, -y]);
      });
    }
    // trails over previous 4 frames
    Object.values(trails).forEach(l => l.visible = false);
    const seq = {};
    for (let j = Math.max(0, i - 4); j <= i; j++) rep.frames[j].p.forEach(p => { (seq[p[0] + p[3]] = seq[p[0] + p[3]] || { team: p[0], pts: [] }).pts.push(new THREE.Vector3(p[1], 0.05, -p[2])); });
    for (const key in seq) {
      if (seq[key].pts.length < 2) continue;
      if (!trails[key]) { trails[key] = new THREE.Line(new THREE.BufferGeometry(), trailMat[seq[key].team]); S.scene.add(trails[key]); }
      trails[key].geometry.setFromPoints(seq[key].pts); trails[key].visible = true;
    }
    if (hullMesh) { S.scene.remove(hullMesh); hullMesh.geometry.dispose(); hullMesh = null; }
    if (defPts.length >= 3) {
      const hp = hull2(defPts); const shape = new THREE.Shape(hp.map(p => new THREE.Vector2(p[0], -p[1])));
      hullMesh = new THREE.Mesh(new THREE.ShapeGeometry(shape), hullMat); hullMesh.rotation.x = -Math.PI / 2; hullMesh.position.y = 0.03; S.scene.add(hullMesh);
    }
  }
  function hull2(P) {
    P = P.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); const lo = [], up = [];
    for (const p of P) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (const p of P.slice().reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
    return lo.slice(0, -1).concat(up.slice(0, -1));
  }
  // camera: broadcast-like view from the near sideline, looking at the attacked half
  const side = (rep.frames.find(fr => fr.p.length) || { p: [] }).p.reduce((a, p) => a + p[1], 0) < 0 ? -1 : 1;
  S.cam.position.set(side * 5, 10.5, 14.5); S.controls.target.set(side * 8, 0, 0); S.cam.lookAt(side * 8, 0, 0);
  render(0);
  return { render, dispose: () => S.dispose() };
}
