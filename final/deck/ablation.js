/* Slide 7: the rule switch-off test, live.
   "Run the test" (button or R key) switches each rule off in turn: the gauge needle drops, the score counts down,
   that rule's bar fills with the points lost, the switch flips back on; at the end the luck row fills and the rows
   sort themselves into the ranking. Clicking a switch, or pressing 1-9, toggles that rule; several can be off at once
   (their drops are added up as an estimate). 0 turns every rule back on.
   Arriving forward starts fresh and runs the test by itself after ~1.3 s; arriving backward, or the printable view,
   shows the finished ranking at rest.
   Numbers: version 31 ablation on our first sample set (final/generator/ablation/ablation_ranking.md). */
(function () {
  const ab = document.querySelector('.ab');
  if (!ab) return;
  const slide = ab.closest('.slide'), BASE = 99.10, LO = 98.0, HI = 99.2;
  const rowsBox = ab.querySelector('.ab-rows');
  const rows = [...ab.querySelectorAll('.ab-row[data-i]')], luck = ab.querySelector('.ab-row.luck');
  const runBtn = ab.querySelector('.ab-run'), runTxt = runBtn.querySelector('span'), hdTxt = ab.querySelector('.ab-hd > span');
  const cap = ab.querySelector('.ab-cap'), num = ab.querySelector('.ab-score .num'), dl = ab.querySelector('.ab-score .dl');
  const svg = ab.querySelector('.ab-gauge'), fil = svg.querySelector('.fil');
  const name = (r) => r.querySelector('.ab-nm b').textContent;
  const val = (r) => +r.dataset.v;

  /* gauge ticks */
  const NS = 'http://www.w3.org/2000/svg', ticks = svg.querySelector('.ticks');
  [98.0, 98.4, 98.8, 99.2].forEach((v) => {
    const a = Math.PI * (1 - (v - LO) / (HI - LO)), c = Math.cos(a), s = Math.sin(a);
    const ln = document.createElementNS(NS, 'line');
    ln.setAttribute('x1', 300 + 258 * c); ln.setAttribute('y1', 300 - 258 * s); ln.setAttribute('x2', 300 + 270 * c); ln.setAttribute('y2', 300 - 270 * s);
    const tx = document.createElementNS(NS, 'text');
    tx.setAttribute('x', 300 + 292 * c); tx.setAttribute('y', 300 - 292 * s + 7); tx.textContent = v.toFixed(1);
    ticks.append(ln, tx);
  });

  /* ---------- score display ---------- */
  let shown = BASE, raf = 0;
  function setScore(v, instant) {
    const f = Math.max(0, Math.min(1, (v - LO) / (HI - LO)));
    svg.style.setProperty('--rot', (-90 + f * 180).toFixed(2) + 'deg');
    fil.style.setProperty('--off', (1 - f).toFixed(4));
    cancelAnimationFrame(raf);
    if (instant) { shown = v; num.textContent = v.toFixed(2); return; }
    const from = shown, t0 = performance.now(), dur = 650;
    const step = (now) => {
      const t = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - t, 3);
      shown = from + (v - from) * e; num.textContent = shown.toFixed(2);
      if (t < 1) raf = requestAnimationFrame(step); else { shown = v; num.textContent = v.toFixed(2); }
    };
    raf = requestAnimationFrame(step);
  }

  /* ---------- which rules are off ----------
     One rule off: its measured drop. Several off: we only measured one at a time, so the drops are added up
     and the caption says it is an estimate. Below 98.0 the needle rests on the stop; the number keeps going. */
  const offs = new Set();
  function render(instant) {
    rows.forEach((x) => { const off = offs.has(x); x.classList.toggle('off', off); x.querySelector('.ab-sw').setAttribute('aria-pressed', !off); if (off) x.classList.add('done'); });
    const lost = [...offs].reduce((s, x) => s + val(x), 0);
    ab.classList.toggle('has-off', offs.size > 0);
    if (offs.size === 0) cap.textContent = 'Score with every rule on';
    else if (offs.size === 1) cap.textContent = `Score with “${name([...offs][0])}” off`;
    else cap.textContent = `Estimated score with ${offs.size} rules off (drops added up)`;
    if (offs.size) dl.textContent = '−' + lost.toFixed(2);
    setScore(BASE - lost, instant);
  }
  function turnOff(r, instant) { offs.clear(); if (r) offs.add(r); render(instant); }   // only this rule off (null: all on)
  function toggle(r) { if (offs.has(r)) offs.delete(r); else offs.add(r); render(false); }

  /* ---------- ranking: rows glide into order (FLIP) ---------- */
  function sortRows(instant) {
    const order = [...rows].sort((a, b) => val(b) - val(a) || a.dataset.i - b.dataset.i);
    const before = new Map(rows.map((r) => [r, r.getBoundingClientRect().top]));
    order.forEach((r) => rowsBox.insertBefore(r, luck));
    if (instant) return;
    const k = slide.getBoundingClientRect().width / 1920 || 1;
    rows.forEach((r) => {
      const dy = (before.get(r) - r.getBoundingClientRect().top) / k;
      if (Math.abs(dy) < 1) return;
      r.animate([{ transform: `translateY(${dy}px)` }, { transform: 'none' }], { duration: 760, easing: 'cubic-bezier(.34, 1.25, .55, 1)', delay: 40 * order.indexOf(r) });
    });
  }
  function unsortRows() { [...rows].sort((a, b) => a.dataset.i - b.dataset.i).forEach((r) => rowsBox.insertBefore(r, luck)); }

  /* ---------- the automatic run ---------- */
  let timers = [], running = false;
  const later = (ms, fn) => timers.push(setTimeout(fn, ms));
  function stop() { timers.forEach(clearTimeout); timers = []; running = false; ab.classList.remove('running'); }
  function run() {
    if (running) { finish(false); return; }          // second press: skip to the end
    reset(true); ab.classList.remove('ready'); running = true; ab.classList.add('running'); runTxt.textContent = 'Skip to the ranking';
    const per = 1150;
    rows.forEach((r, j) => {
      later(250 + j * per, () => turnOff(r));
      later(250 + j * per + 820, () => turnOff(null));
    });
    const end = 250 + rows.length * per;
    later(end, () => luck.classList.add('done'));
    later(end + 650, () => finish(false));
  }
  function finish(instant) {
    stop();
    if (instant) ab.classList.add('instant');
    turnOff(null, instant);
    rows.forEach((r) => r.classList.add('done')); luck.classList.add('done');
    sortRows(instant);
    ab.classList.remove('ready'); runTxt.textContent = 'Run again'; hdTxt.textContent = 'Ranked by points lost';
    if (instant) { void ab.offsetWidth; ab.classList.remove('instant'); }
  }
  function reset(keepReady) {
    stop();
    ab.classList.add('instant');
    turnOff(null, true);
    rows.forEach((r) => r.classList.remove('done')); luck.classList.remove('done');
    unsortRows();
    void ab.offsetWidth; ab.classList.remove('instant');
    runTxt.textContent = 'Run the test'; hdTxt.textContent = 'Rules, in the order the program uses them';
    if (!keepReady) ab.classList.add('ready');
  }

  /* ---------- controls ---------- */
  runBtn.addEventListener('click', run);
  rows.forEach((r) => r.querySelector('.ab-sw').addEventListener('click', () => { stop(); ab.classList.remove('ready'); toggle(r); }));
  const active = () => { const slot = slide.parentElement; return !slot.classList.contains('slot') || slot.classList.contains('on'); };
  addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey || !active()) return;
    if (e.key === 'r' || e.key === 'R') { e.preventDefault(); run(); }
    else if (/^[1-9]$/.test(e.key)) { const r = rows.find((x) => x.dataset.i == +e.key - 1); if (r) { stop(); ab.classList.remove('ready'); toggle(r); } }
    else if (e.key === '0') { stop(); turnOff(null); }
  });

  /* ---------- arrival: forward = fresh, backward = finished ranking ---------- */
  const root = document.documentElement;
  if (!root.classList.contains('present')) { finish(true); return; }
  const slots = [...document.querySelectorAll('.stage .slot')], me = slots.indexOf(slide.parentElement);
  let cur = slots.findIndex((s) => s.classList.contains('on'));
  /* arriving forward: start fresh, then run the test by itself once the slide has built in (~1.3 s).
     Touching a switch or pressing a key before then cancels the automatic run. */
  const fresh = () => { reset(false); timers.push(setTimeout(run, 1300)); };
  const onArrive = (from) => { if (from < me) fresh(); else finish(true); };
  if (cur === me) fresh(); else finish(true);
  new MutationObserver(() => {
    const k = slots.findIndex((s) => s.classList.contains('on'));
    if (k === cur || k < 0) return;
    const from = cur; cur = k;
    if (k === me) onArrive(from); else if (from === me) stop();
  }).observe(document.querySelector('.stage'), { subtree: true, attributes: true, attributeFilter: ['class'] });
})();
