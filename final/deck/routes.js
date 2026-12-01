/* Slide 8: the 1/e rule, simulated live.
   About a second after the slide arrives (going forward), 240 payments hop along the route track (the first few
   slowly, one by one, with each bank lighting up as the coin is tossed; then faster and faster): every payment goes
   from bank 1 to bank 2, then at each bank a 1/e ≈ 37% coin decides whether it goes one stop further (5+ is the tail).
   Each payment then drops into its row, so the blue bars grow live next to the grey real bars. Meanwhile the line under
   the track works out the maths one row at a time (that row lights up). At the end the bars settle on the exact shares
   and two "× 0.37" arrows show each bar is 1/e of the one before.
   Arriving backward, or the printable view, shows the finished chart with the arrows at once. */
(function () {
  const viz = document.querySelector('.rt-viz');
  if (!viz) return;
  const slide = viz.closest('.slide'), root = document.documentElement, P = 1 / Math.E, N = 240;
  const nodes = [...viz.querySelectorAll('.rt-node')];
  const us = [...viz.querySelectorAll('.pairs .pr .us')];
  const FINAL = us.map((b) => ({ w: b.style.width, t: b.textContent }));
  const SCALE = parseFloat(FINAL[0].w) / parseFloat(FINAL[0].t);       // bar width % per percentage point, as drawn
  const mathBox = viz.querySelector('.rt-math'), prs = [...viz.querySelectorAll('.pairs .pr')];

  /* ---------- the maths line: one step at a time, crossfading; the matching row lights up ---------- */
  const STEPS = [
    [0, -1, 'Every payment goes from bank 1 to <b>bank 2</b>.'],
    [1600, -1, 'At each bank after that: <b>go on</b> <span class="m">1/e = 0.368</span> · <b>stop</b> <span class="m">1 − 1/e = 0.632</span>'],
    [3700, 0, '<b>2 banks</b>: stop at bank 2 → <span class="m">0.632 = 63.2%</span>'],
    [5300, 1, '<b>3 banks</b>: go on, then stop → <span class="m">0.368 × 0.632 = 23.3%</span>'],
    [6900, 2, '<b>4 banks</b>: go on twice, then stop → <span class="m">0.368² × 0.632 = 8.6%</span>'],
    [8500, 3, '<b>5 or more</b>: go on three times → <span class="m">0.368³ = 5.0%</span>'],
  ];
  const SUMMARY = 'Each extra bank multiplies by <span class="m">1/e ≈ 0.37</span>, and the bars land on the real data.';
  function say(html, row, instant) {
    prs.forEach((r, i) => r.classList.toggle('hl', i === row));
    mathBox.querySelectorAll('.rt-eq').forEach((e) => { if (instant) e.remove(); else { e.classList.add('out'); setTimeout(() => e.remove(), 450); } });
    const e = document.createElement('div'); e.className = 'rt-eq' + (instant ? '' : ' in'); e.innerHTML = html; mathBox.appendChild(e);
  }
  const layer = document.createElement('div'); layer.className = 'rt-layer'; viz.appendChild(layer);

  const scale = () => slide.getBoundingClientRect().width / 1920 || 1;
  const pos = (el, fx = 0.5, fy = 0.5) => {
    const V = viz.getBoundingClientRect(), r = el.getBoundingClientRect(), k = scale();
    return { x: (r.left - V.left + r.width * fx) / k, y: (r.top - V.top + r.height * fy) / k };
  };
  const rng = (seed) => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

  /* ---------- bars ---------- */
  function setBars(shares) {
    us.forEach((b, i) => {
      const s = shares[i];
      b.style.minWidth = s ? '' : '0'; b.style.padding = s ? '' : '0'; b.style.width = (s * 100 * SCALE).toFixed(2) + '%';
      b.textContent = s ? (s * 100).toFixed(1) + '%' : '';
    });
  }
  const finalBars = () => us.forEach((b, i) => { b.style.minWidth = ''; b.style.padding = ''; b.style.width = FINAL[i].w; b.textContent = FINAL[i].t; });

  /* ---------- "× 0.37" arrows from each blue bar's end to the next ---------- */
  const NS = 'http://www.w3.org/2000/svg';
  let arrowBits = [];
  function clearArrows() { arrowBits.forEach((e) => e.remove()); arrowBits = []; }
  function drawArrows(instant) {
    clearArrows();
    const svg = document.createElementNS(NS, 'svg'); svg.setAttribute('class', 'rt-arrows'); layer.appendChild(svg); arrowBits.push(svg);
    [0, 1].forEach((i) => {
      const a = pos(us[i], 1, 0.5), b = pos(us[i + 1], 1, 0.5);
      const x1 = a.x + 10, y1 = a.y, x2 = b.x + 12, y2 = b.y;
      const c1 = { x: x1 + 26, y: y1 + (y2 - y1) * 0.55 }, c2 = { x: x2 + 120, y: y2 };
      const path = document.createElementNS(NS, 'path');
      path.setAttribute('d', `M ${x1} ${y1} C ${c1.x} ${c1.y}, ${c2.x} ${c2.y}, ${x2 + 14} ${y2}`);
      path.setAttribute('pathLength', '1'); path.style.strokeDasharray = '1 1';
      const ang = Math.atan2(y2 - c2.y, x2 + 14 - c2.x), hx = x2 + 2, hy = y2;
      const head = document.createElementNS(NS, 'path'); head.setAttribute('class', 'hd');
      const p = (d, s) => `${hx - 16 * Math.cos(ang + s * 0.5)} ${hy - 16 * Math.sin(ang + s * 0.5)}`;
      head.setAttribute('d', `M ${hx} ${hy} L ${p(0, 1)} L ${p(0, -1)} Z`);
      svg.append(path, head);
      const m = { x: 0.125 * x1 + 0.375 * c1.x + 0.375 * c2.x + 0.125 * (x2 + 14), y: 0.125 * y1 + 0.375 * c1.y + 0.375 * c2.y + 0.125 * y2 };
      const lab = document.createElement('div'); lab.className = 'rt-x'; lab.innerHTML = '× 0.37 <small>= 1/e</small>';
      lab.style.left = m.x + 34 + 'px'; lab.style.top = m.y + 'px'; layer.appendChild(lab); arrowBits.push(lab);
      if (instant) return;
      const d = i * 450;
      path.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: 700, delay: d, easing: 'cubic-bezier(.45,.05,.35,1)', fill: 'backwards' });
      head.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, delay: d + 620, fill: 'backwards' });
      lab.animate([{ opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1 }], { duration: 480, delay: d + 380, easing: 'cubic-bezier(.34,1.56,.55,1)', fill: 'backwards' });
    });
  }

  /* ---------- the simulation ---------- */
  let counts, landed, spawned, spawner = 0, timers = [], anims = [], rand;
  function stop() {
    clearTimeout(spawner); spawner = 0; timers.forEach(clearTimeout); timers = [];
    nodes.forEach((n) => n.classList.remove('ping'));
    anims.forEach((a) => a.cancel()); anims = []; layer.querySelectorAll('.rt-dot').forEach((d) => d.remove());
    viz.classList.remove('rt-ff');
  }
  /* the first payments travel slowly, one by one, and each bank lights up as the coin is tossed;
     then the pace builds to a stream (slow = 1 for the first payment, falling towards 0) */
  const pingAt = (j, ms) => timers.push(setTimeout(() => { nodes[j].classList.add('ping'); timers.push(setTimeout(() => nodes[j].classList.remove('ping'), 260)); }, ms));
  function launch() {
    let L = 2; while (L < 5 && rand() < P) L++;                    // banks on the route; 5 stands for 5 or more
    const slow = Math.pow(0.86, spawned);
    spawned++;
    const pts = []; for (let j = 0; j < L; j++) pts.push(pos(nodes[j]));
    const end = pos(us[L - 2], 1, 0.5); end.x = Math.max(end.x - 10, pos(us[L - 2], 0, 0.5).x + 6);
    const hop = Math.round(230 + 380 * slow), fly = Math.round(560 + 480 * slow), total = hop * (L - 1) + fly + 120;
    if (slow > 0.25) for (let j = 1; j < L; j++) pingAt(j, 120 + hop * j);
    const f = [{ transform: `translate(${pts[0].x}px,${pts[0].y}px) scale(.3)`, opacity: 0, offset: 0, easing: 'ease-out' },
               { transform: `translate(${pts[0].x}px,${pts[0].y}px) scale(1)`, opacity: 1, offset: 120 / total, easing: 'ease-in-out' }];
    for (let j = 1; j < L; j++) f.push({ transform: `translate(${pts[j].x}px,${pts[j].y}px) scale(1)`, opacity: 1, offset: (120 + hop * j) / total, easing: 'cubic-bezier(.5,0,.6,1)' });
    const last = pts[L - 1], mid = { x: (last.x + end.x) / 2 + 30, y: last.y + 34 };
    f.push({ transform: `translate(${mid.x}px,${mid.y}px) scale(1)`, opacity: 1, offset: (120 + hop * (L - 1) + fly * 0.35) / total, easing: 'cubic-bezier(.4,0,.8,.6)' });
    f.push({ transform: `translate(${end.x}px,${end.y}px) scale(.6)`, opacity: 0.2, offset: 1 });
    const dot = document.createElement('i'); dot.className = 'rt-dot k' + L; layer.appendChild(dot);
    const a = dot.animate(f, { duration: total, fill: 'both' }); anims.push(a);
    a.onfinish = () => {
      dot.remove(); anims.splice(anims.indexOf(a), 1);
      counts[L - 2]++; landed++;
      setBars(counts.map((c) => c / landed));
      if (landed === N) timers.push(setTimeout(fastForward, 800));
    };
  }
  function start() {
    stop(); clearArrows();
    counts = [0, 0, 0, 0]; landed = 0; spawned = 0; rand = rng(2718);
    setBars([0, 0, 0, 0]); say('', -1, true);
    STEPS.forEach(([t, row, html]) => timers.push(setTimeout(() => say(html, row), 1300 + t)));
    timers.push(setTimeout(() => {
      const tick = () => {
        const gap = Math.max(34, Math.round(900 * Math.pow(0.84, spawned)));
        for (let i = 0; i < (gap <= 34 ? 2 : 1) && spawned < N; i++) launch();
        if (spawned < N) spawner = setTimeout(tick, gap); else spawner = 0;
      };
      tick();
    }, 1300));
  }
  function fastForward() {
    viz.classList.add('rt-ff');
    say(SUMMARY, -1);
    finalBars();
    timers.push(setTimeout(() => { viz.classList.remove('rt-ff'); drawArrows(false); }, 1900));
  }
  function done() {
    stop(); finalBars();
    say(SUMMARY, -1, true);
    drawArrows(true);
  }

  /* ---------- arrival ---------- */
  if (!root.classList.contains('present')) { addEventListener('load', done); return; }
  const slots = [...document.querySelectorAll('.stage .slot')], me = slots.indexOf(slide.parentElement);
  let cur = slots.findIndex((s) => s.classList.contains('on'));
  if (cur === me) addEventListener('load', start); else addEventListener('load', done);
  new MutationObserver(() => {
    const k = slots.findIndex((s) => s.classList.contains('on'));
    if (k === cur || k < 0) return;
    const from = cur; cur = k;
    if (k === me) { if (from < me) start(); else done(); } else if (from === me) stop();
  }).observe(document.querySelector('.stage'), { subtree: true, attributes: true, attributeFilter: ['class'] });
})();
