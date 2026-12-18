// ---- Report app: renders sections from window.DATA ----
(function () {
  const D = window.DATA;
  const $ = (s, r = document) => r.querySelector(s);
  const pct = v => (100 * v).toFixed(1).replace('.', ',') + '%';
  const num = (v, d = 1) => (+v).toFixed(d).replace('.', ',');

  // nav highlight
  const links = [...document.querySelectorAll('.nav .links a')];
  const secs = links.map(a => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
  const onScroll = () => {
    let cur = secs[0];
    for (const s of secs) if (s.getBoundingClientRect().top < 120) cur = s;
    links.forEach(a => a.classList.toggle('on', cur && a.getAttribute('href') === '#' + cur.id));
  };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // segmented control helper
  function seg(container, options, onChange, initial) {
    const box = document.createElement('div'); box.className = 'seg'; box.setAttribute('role', 'group');
    options.forEach(o => {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = o.label; b.dataset.v = o.value;
      b.setAttribute('aria-pressed', o.value === initial ? 'true' : 'false');
      b.addEventListener('click', () => {
        box.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
        onChange(o.value);
      });
      box.appendChild(b);
    });
    container.appendChild(box); return box;
  }

  // 1. score worm
  if (D.worm && $('#worm')) scoreWorm($('#worm'), D.worm, D.events, D.runs, (D.replays || []).map((r, i) => ({ g: r.g, i, team: r.team, title: r.title })));

  // 2. four factors
  if ($('#factors')) {
    const A = D.adv;
    pairedBars($('#factors'), [
      { label: 'Şut isabeti', note: 'Üçlük ikilikten değerli olduğu için 1,5 isabet sayılır', bil: A.BIL.eFG, ab: A.AB.eFG, fmt: pct, better: 'high' },
      { label: 'Top kaybıyla biten hücum', note: 'Hücumların yüzde kaçı şut atılamadan bitti (düşük iyi)', bil: A.BIL.TOVp, ab: A.AB.TOVp, fmt: pct, better: 'low' },
      { label: 'Kaçan şutu geri alma', note: 'Kendi kaçan şutlarının yüzde kaçını geri aldı', bil: A.BIL.OREBp, ab: A.AB.OREBp, fmt: pct, better: 'high' },
      { label: 'Faul kazanma', note: '10 şut denemesine düşen serbest atış', bil: A.BIL.FTr, ab: A.AB.FTr, fmt: v => num(10 * v, 1), better: 'high' },
    ]);
  }

  // 3. heat maps (2D / 3D)
  if (D.heat && $('#heat-board')) {
    const board = $('#heat-board'), ctl = $('#heat-ctl');
    let team = 'BIL', phase = 'off', dim = '2d', h3 = null;
    const draw = () => {
      if (h3) { h3.dispose(); h3 = null; }
      board.innerHTML = '';
      const g = D.heat[`${team}_${phase}`], color = team === 'BIL' ? 'var(--bil)' : 'var(--ab)';
      if (dim === '3d' && window.THREE && THREE.OrbitControls) h3 = heat3D(board, g, team === 'BIL' ? 0xd7263d : 0x2f6fb0);
      else heatHalf(board, g, { color, label: `${team === 'BIL' ? 'Bilkent' : 'Ankara Barosu'} · ${phase === 'off' ? 'hücum' : 'savunma'}` });
      $('#heat-note').textContent = (D.heatNotes || {})[`${team}_${phase}`] || '';
    };
    seg(ctl, [{ label: 'Bilkent', value: 'BIL' }, { label: 'Ankara Barosu', value: 'AB' }], v => { team = v; draw(); }, 'BIL');
    seg(ctl, [{ label: 'Hücumda', value: 'off' }, { label: 'Savunmada', value: 'def' }], v => { phase = v; draw(); }, 'off');
    seg(ctl, [{ label: '2D', value: '2d' }, { label: '3D', value: '3d' }], v => { dim = v; draw(); }, '2d');
    draw();
  }

  // 4. defense formations (average positions) per scheme
  if (D.formations) {
    document.querySelectorAll('[data-formation]').forEach(box => {
      const f = D.formations[box.dataset.formation]; if (!f) return;
      const s = svgEl(box, '-8 -0.6 16 15.2', 'court-svg'); halfCourt(el('g', {}, s));
      if (f.hull) el('polygon', { points: f.hull.map(p => `${-p[1]},${p[0]}`).join(' '), class: 'zone-shape' + (f.team === 'AB' ? ' ab' : '') }, s);
      (f.att || []).forEach(p => el('circle', { cx: -p[1], cy: p[0], r: 0.38, fill: 'none', stroke: f.team === 'AB' ? 'var(--bil)' : 'var(--ab)', 'stroke-width': 0.12 }, s));
      f.def.forEach(p => el('circle', { cx: -p[1], cy: p[0], r: 0.42, fill: f.team === 'AB' ? 'var(--ab)' : 'var(--bil)', stroke: 'var(--surface)', 'stroke-width': 0.1 }, s));
    });
  }

  // 4b. scheme heat maps
  if (D.schemeHeat) document.querySelectorAll('[data-scheme]').forEach(box => {
    const key = box.dataset.scheme, g = D.schemeHeat[key]; if (!g || !g.n) { box.innerHTML = '<p class="cap">Yeterli veri yok.</p>'; return; }
    heatHalf(box, g, { color: key.startsWith('BIL') ? 'var(--bil)' : 'var(--ab)', label: (key.startsWith('BIL') ? 'Bilkent savunması · ' : 'Baro savunması · ') + (key.endsWith('zone') ? 'alan' : 'adam adama') });
  });

  // 5. shot maps
  if (D.shots && $('#shots-board')) {
    const board = $('#shots-board'); let team = 'BIL';
    const draw = () => { board.innerHTML = ''; shotMap(board, D.shots[team], { color: team === 'BIL' ? 'var(--bil)' : 'var(--ab)' }); };
    seg($('#shots-ctl'), [{ label: 'Bilkent', value: 'BIL' }, { label: 'Ankara Barosu', value: 'AB' }], v => { team = v; draw(); }, 'BIL');
    draw();
  }

  // 6. replays
  if (D.replays && $('#rp-board')) {
    const list = $('#rp-list'), board = $('#rp-board'); let cur = null;
    const show = i => {
      if (cur) cur.dispose(); board.innerHTML = ''; cur = replayPlayer(board, D.replays[i]);
      list.querySelectorAll('.rp-item').forEach((b, j) => b.setAttribute('aria-pressed', i === j ? 'true' : 'false'));
    };
    D.replays.forEach((r, i) => {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'rp-item';
      b.innerHTML = `<span><b>${'①②③④⑤⑥⑦⑧'[i]} ${r.title}</b></span><small>${r.sub}</small><span class="res ${r.team === 'BIL' ? 'bil-t' : 'ab-t'}">${r.result}</span>`;
      b.addEventListener('click', () => show(i)); list.appendChild(b);
    });
    window.showReplay = i => { show(i); document.getElementById('tekrar').scrollIntoView({ behavior: 'smooth' }); };
    show(0);
  }

  // 7. player table
  function ptable(container, rows, team) {
    const h = `<div class="tbl-wrap"><table class="pt"><thead><tr><th>#</th><th class="l">Oyuncu</th><th>Dk</th><th>Sayı</th><th>Saha</th><th>Üçlük</th><th>SA</th><th>Sayı/şut</th><th>Rib</th><th>Ast</th><th>TK</th><th>TÇ</th><th>EFF</th></tr></thead><tbody>` +
      rows.map(p => `<tr><td class="mono">${p.no}</td><td class="l">${p.name}${p.starter ? ' <span class="muted">·İ5</span>' : ''}</td><td>${p.min}</td><td><b>${p.PTS}</b></td><td>${p.FGM}/${p.FGA}</td><td>${p['3PM']}/${p['3PA']}</td><td>${p.FTM}/${p.FTA}</td><td class="${p.TS >= .5 ? 'ok' : (p.TS < .3 && p.FGA >= 5 ? 'bad' : '')}">${p.FGA + p.FTA ? num(2 * p.TS, 2) : '–'}</td><td>${p.REB}</td><td>${p.AST}</td><td class="${p.TOV >= 3 ? 'bad' : ''}">${p.TOV}</td><td>${p.STL}</td><td>${p.EFF}</td></tr>`).join('') +
      `</tbody></table></div><p class="scroll-hint">Tabloyu yana kaydırarak tüm sütunları görebilirsiniz →</p>`;
    container.innerHTML = h;
  }
  if ($('#pt-bil')) ptable($('#pt-bil'), D.players.BIL, 'BIL');
  if ($('#pt-ab')) ptable($('#pt-ab'), D.players.AB, 'AB');

  // 8. validation
  if (D.validation && $('#valid')) {
    $('#valid').innerHTML = `<div class="tbl-wrap"><table><thead><tr><th class="l">Kontrol</th><th>Resmi kayıt</th><th>Videodan ölçülen</th><th class="l">Sonuç</th></tr></thead><tbody>` +
      D.validation.map(r => `<tr><td class="l">${r.k}</td><td>${r.off}</td><td>${r.vid}</td><td class="l ${r.ok === true ? 'ok' : (r.ok === 'approx' ? 'warnc' : 'bad')}">${r.ok === true ? '✓ Birebir' : (r.ok === 'approx' ? '≈ ' + r.why : '✗ ' + (r.why || 'Fark var'))}</td></tr>`).join('') + `</tbody></table></div>`;
  }
  // small tables -> stacked cards on phones
  document.querySelectorAll('.tbl-wrap table:not(.pt)').forEach(t => {
    const heads = [...t.querySelectorAll('thead th')].map(th => th.textContent.trim());
    if (!heads.length || heads.length > 4) return;
    t.classList.add('tstack');
    t.querySelectorAll('tbody tr').forEach(tr => [...tr.children].forEach((td, i) => td.setAttribute('data-label', heads[i] || '')));
  });
  addEventListener('scroll', () => tip.hide(), { passive: true });
})();
