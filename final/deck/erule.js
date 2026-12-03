/* "Why 1/e?" popup on the routes slide (slide 8), slide-show only.
   0. A big "1,000,000 payments" breaks up into 1,000 grey squares (each = 1,000 payments).
   1. Each group lights up in turn (squares glow, then keep their colour):
      2 banks (632), 3 banks (232), 4 banks (86), 5 banks (31), 6 or more (19).
   2. The squares fly into five bars, one per group, so the sizes can be compared.
   3. The division, three times: an orange copy of the bigger bar slides onto the next bar and shrinks by 1/e (× 0.368);
      it lands on that bar's top. A large "23.2 ÷ 63.2 = 0.37" shows above, and the list on the right ticks the step.
   The slide's own build plays first. One "next" press (→, Space, PageDown, Enter) then opens the popup and plays
   it (about 18 s); the next press closes it without changing slide; the next press moves on. A click closes it too. R replays.
   Going back to slide 8, reduced motion and the printable view never show the popup. */
(function () {
  const er = document.querySelector('.er-pop .er');
  if (!er) return;
  const pop = er.closest('.er-pop');
  const slide = er.closest('.slide'), cv = er.querySelector('.er-cv'), cap = er.querySelector('.er-cap');
  const rows = [...er.querySelectorAll('.er-row')], ratios = [...er.querySelectorAll('.er-ratio')], sum = er.querySelector('.er-sum');
  const N = [632, 232, 86, 31, 19], PCT = ['63.2', '23.2', '8.6', '3.1', '1.9'], NAME = ['2 banks', '3 banks', '4 banks', '5 banks', '6 or more'];
  const COL = ['#1450a8', '#6fb8f6', '#19b2d6', '#eb6834', '#b9b8b2'], BASE = '#e3eaf3', ORANGE = '#eb6834', INK = '#0b1b33', INK3 = '#7a879b';
  const RATIO = ['', '0.367', '0.371', '0.360'], E = 1 / Math.E;
  const COLS = 40, ROWS = 25, BC = 15;                 // waffle grid; squares per row inside a bar
  const FONT = getComputedStyle(document.body).fontFamily;
  rows.forEach((r) => { r.querySelector('.sw').style.background = COL[+r.dataset.g]; });

  const groupOf = [], idxIn = [];
  N.forEach((n, g) => { for (let i = 0; i < n; i++) { groupOf.push(g); idxIn.push(i); } });

  /* animation state */
  let intro = 1, appear = 1, litG = 5, cur = null, morph = 1, ghost = null, done = 3, drawing = null, eq = null, eqA = 0;
  // drawing: { g, k } = the "× 0.37" arrow into bar g drawing itself (k 0..1)
  // intro: alpha of the big "1,000,000" opening number; appear: 0..1 the grey squares popping in;
  // litG: groups fully lit; cur: { g, k } the group lighting up now (k 0..1);
  // ghost: { g, k } = the copy of bar g-1 travelling to bar g (k 0..1); done: how many "× 1/e" arrows stay drawn

  /* per-square timing: squares pop in from the middle outwards; each square in a group lights at a random moment */
  const popAt = [], lightAt = [];
  for (let i = 0; i < 1000; i++) {
    const c = Math.floor(i / ROWS), r = i % ROWS, dx = (c - (COLS - 1) / 2) / COLS, dy = (r - (ROWS - 1) / 2) / ROWS;
    popAt.push(Math.min(1, Math.hypot(dx, dy) * 1.35) * 0.7 + Math.random() * 0.08);   // 0..~0.78 of the appear phase
    lightAt.push(Math.random() * 0.6);                                                    // 0..0.6 of the light phase
  }
  const LIGHT_DUR = 0.4;                             // each square's own glow takes 40% of its group's light phase
  const rgb = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
  const BASE_RGB = rgb(BASE), COL_RGB = COL.map(rgb);
  const mix = (a, b, t) => `rgb(${a.map((v, k) => Math.round(v + (b[k] - v) * t)).join(',')})`;
  const TINT = COL_RGB.map((c) => Array.from({ length: 11 }, (_, q) => mix([255, 255, 255], c, q / 10)));   // white -> colour, 11 steps

  /* draw batching: rectangles grouped by colour + opacity, each group filled as one path */
  const halos = new Map(), dots = new Map();
  function put(map, fill, a, x, y, s, r) {
    const key = fill + '|' + a; let b = map.get(key);
    if (!b) { b = { fill, a, v: [] }; map.set(key, b); }
    b.v.push(x, y, s, r);
  }
  function flush(map) {
    for (const b of map.values()) {
      ctx.globalAlpha = b.a; ctx.fillStyle = b.fill; ctx.beginPath();
      const v = b.v; for (let j = 0; j < v.length; j += 4) ctx.roundRect(v[j], v[j + 1], v[j + 2], v[j + 2], v[j + 3]);
      ctx.fill();
    }
  }
  function lightOf(i) {                              // 0 = grey, 1 = lit; values between are mid-glow
    const g = groupOf[i];
    if (g < litG) return 1;
    if (!cur || cur.g !== g) return 0;
    return Math.min(1, Math.max(0, (cur.k - lightAt[i]) / LIGHT_DUR));
  }

  /* ---------- geometry ---------- */
  let ctx, W, H, cell, gap, x0, y0, BS, base, slot, bw;
  function size() {
    W = cv.offsetWidth; H = cv.offsetHeight;
    if (!W || !H) return false;
    // canvas pixels match what is actually on screen (the slide is scaled to the window), capped at 2x:
    // a 1080p full-screen show draws ~1x, not a 2x canvas the GPU then shrinks every frame
    const k = (slide.getBoundingClientRect().width / 1920) || 1;
    const R = Math.min(2, Math.max(1, (window.devicePixelRatio || 1) * k));
    cv.width = Math.round(W * R); cv.height = Math.round(H * R);
    ctx = cv.getContext('2d'); ctx.setTransform(R, 0, 0, R, 0, 0);
    gap = 3; cell = Math.floor(Math.min((W - gap * (COLS - 1)) / COLS, (H - gap * (ROWS - 1)) / ROWS));
    x0 = Math.round((W - (cell * COLS + gap * (COLS - 1))) / 2); y0 = Math.round((H - (cell * ROWS + gap * (ROWS - 1))) / 2);
    base = H - 46;                                   // bar baseline (names go underneath)
    BS = Math.floor((base - 150) / Math.ceil(N[0] / BC));   // square size inside the bars: the 2-bank bar fills the height
    bw = BC * BS; slot = (W - 20) / N.length;
    return true;
  }
  const bx = (g) => 10 + g * slot + (slot - bw) / 2;
  const barH = (g) => N[g] / BC * BS;                // exact height (the top row of squares may be part-full)
  const waffleRect = (i) => { const c = Math.floor(i / ROWS), r = i % ROWS; return [x0 + c * (cell + gap), y0 + r * (cell + gap), cell]; };
  const barRect = (i) => { const g = groupOf[i], j = idxIn[i]; return [bx(g) + (j % BC) * BS, base - (Math.floor(j / BC) + 1) * BS, BS - 1]; };
  const ease = (k) => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;

  /* ---------- drawing ---------- */
  function draw() {
    if (!ctx && !size()) return;
    ctx.clearRect(0, 0, W, H);
    const m = ease(morph);
    // the opening number, which breaks up into the squares
    if (intro > 0) {
      ctx.globalAlpha = intro; ctx.textAlign = 'center'; ctx.fillStyle = INK;
      const sc = 1 + (1 - intro) * 0.15;
      ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(sc, sc);
      ctx.font = `750 120px ${FONT}`; ctx.fillText('1,000,000', 0, 10);
      ctx.fillStyle = INK3; ctx.font = `650 34px ${FONT}`; ctx.fillText('payments', 0, 62);
      ctx.restore(); ctx.globalAlpha = 1;
    }
    // squares: pop in, light up, then waffle -> bars.
    // Speed: squares are sorted into buckets of (colour, opacity) and each bucket is filled as ONE path, so a frame is a
    // handful of fills instead of 1,000. Colours and opacities are rounded to a few steps so the buckets stay few.
    // The glow is a soft, larger square behind (no canvas shadow blur, which is the slow part).
    halos.clear(); dots.clear();
    for (let i = 0; i < 1000; i++) {
      const g = groupOf[i];
      const p = Math.min(1, Math.max(0, (appear - popAt[i]) / 0.22));      // this square's pop-in, 0..1
      if (p <= 0) continue;
      const L = lightOf(i);
      const a = waffleRect(i), b = barRect(i);
      const d = Math.min(1, Math.max(0, m * 1.25 - g * 0.06));          // groups leave the waffle one after another
      let x = a[0] + (b[0] - a[0]) * d, y = a[1] + (b[1] - a[1]) * d, s = a[2] + (b[2] - a[2]) * d;
      const glow = L > 0 && L < 1 ? Math.sin(Math.PI * L) : 0;
      const grow = p < 1 ? 0.35 + 0.65 * (1 - Math.pow(1 - p, 3)) : 1 + 0.28 * glow;
      x += s * (1 - grow) / 2; y += s * (1 - grow) / 2; s *= grow;
      const r = Math.max(1, 3 * (1 - d)), alpha = Math.round(p * 8) / 8;
      const fill = L >= 1 ? COL[g] : L > 0 ? TINT[g][Math.round(Math.min(1, L * 1.4) * 10)] : BASE;
      put(dots, fill, alpha, x, y, s, r);
      if (glow > 0.05) { const k = Math.round(glow * 5) / 5, e = 5 * k; put(halos, COL[g], 0.32 * k, x - e, y - e, s + 2 * e, r + e); }
    }
    flush(halos); flush(dots);
    ctx.globalAlpha = 1;
    if (m <= 0) return;

    // bar labels: share above, name below
    ctx.globalAlpha = Math.min(1, Math.max(0, (morph - .6) / .4));
    ctx.textAlign = 'center';
    for (let g = 0; g < N.length; g++) {
      const cx = bx(g) + bw / 2, top = base - Math.ceil(N[g] / BC) * BS;
      ctx.fillStyle = g === 4 ? INK3 : INK; ctx.font = `750 ${g === 4 ? 22 : 28}px ${FONT}`;
      ctx.fillText(PCT[g] + '%', cx, top - 12);
      ctx.fillStyle = INK3; ctx.font = `650 21px ${FONT}`;
      ctx.fillText(NAME[g], cx, base + 30);
    }
    ctx.strokeStyle = '#c9d6e6'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(4, base + 1); ctx.lineTo(W - 4, base + 1); ctx.stroke();

    // arrows that stay once a step is shown, plus the one being drawn now
    for (let g = 1; g <= done; g++) arrow(g, 1);
    if (drawing) arrow(drawing.g, drawing.k);

    // the travelling copy
    if (ghost) {
      const { g, k } = ghost, mv = ease(Math.min(1, k / .45)), sh = ease(Math.max(0, (k - .45) / .55));
      const x = bx(g - 1) + (bx(g) - bx(g - 1)) * mv, h = barH(g - 1) * (1 - (1 - E) * sh);
      ctx.globalAlpha = 1;
      ctx.fillStyle = 'rgba(235, 104, 52, .16)'; ctx.strokeStyle = ORANGE; ctx.lineWidth = 3; ctx.setLineDash([9, 6]);
      ctx.beginPath(); ctx.roundRect(x - 4, base - h - 4, bw + 8, h + 4, 6); ctx.fill(); ctx.stroke(); ctx.setLineDash([]);
      // "× 1/e" tag riding on the shrinking copy; it fades out as the arrow draws in (the arrow's "× 0.37" takes over)
      const tagA = done >= g ? 0 : drawing && drawing.g === g ? Math.max(0, 1 - drawing.k * 2.5) : 1;
      if (sh > 0 && tagA > 0) {
        ctx.globalAlpha = tagA;
        ctx.font = `750 24px ${FONT}`; const t = '× 1/e', tw = ctx.measureText(t).width + 24;
        const ty = Math.max(70, base - h - 46);
        ctx.fillStyle = ORANGE; ctx.beginPath(); ctx.roundRect(x + bw / 2 - tw / 2, ty, tw, 36, 18); ctx.fill();
        ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.fillText(t, x + bw / 2, ty + 26);
        ctx.globalAlpha = 1;
      }
    }

    // the big equation at the top
    if (eq && eqA > 0) {
      ctx.globalAlpha = eqA; ctx.textAlign = 'center';
      ctx.font = `750 36px ${FONT}`;
      const L = `${eq.a} ÷ ${eq.b} = `, R = `${eq.r} ≈ 1/e`;
      const lw = ctx.measureText(L).width, rw = ctx.measureText(R).width, sx = W / 2 - (lw + rw) / 2;
      ctx.textAlign = 'left'; ctx.fillStyle = INK; ctx.fillText(L, sx, 40);
      ctx.fillStyle = ORANGE; ctx.fillText(R, sx + lw, 40);
    }
    ctx.globalAlpha = 1;
  }

  // curved orange arrow from the top of bar g-1 to the top of bar g, labelled "× 0.37".
  // p (0..1) animates it: the line draws itself along the curve, then the head snaps on, then the label pops in.
  function arrow(g, p) {
    const t0 = base - Math.ceil(N[g - 1] / BC) * BS, t1 = base - Math.ceil(N[g] / BC) * BS;
    const xa = bx(g - 1) + bw * .78, xb = bx(g) + bw * .5, ya = t0 - 44, yb = t1 - 44 - 6;
    const cx = (xa + xb) / 2, cy = Math.min(ya, yb) - 46;
    const at = (u) => [(1 - u) * (1 - u) * xa + 2 * (1 - u) * u * cx + u * u * xb, (1 - u) * (1 - u) * ya + 2 * (1 - u) * u * cy + u * u * yb];
    const line = ease(Math.min(1, p / .7)), head = Math.min(1, Math.max(0, (p - .62) / .18)), lab = Math.min(1, Math.max(0, (p - .55) / .45));
    ctx.globalAlpha = 1; ctx.strokeStyle = ORANGE; ctx.lineWidth = 3; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(xa, ya);
    const n = Math.max(1, Math.ceil(40 * line));
    for (let s = 1; s <= n; s++) { const [x, y] = at(line * s / n); ctx.lineTo(x, y); }
    ctx.stroke();
    if (head > 0) {                                                     // arrow head, growing in at the tip
      const ang = Math.atan2(yb - cy, xb - cx), L = 14 * (0.4 + 0.6 * head) * (1 + 0.25 * Math.sin(Math.PI * head));
      ctx.fillStyle = ORANGE; ctx.beginPath();
      ctx.moveTo(xb + 2 * Math.cos(ang), yb + 2 * Math.sin(ang));
      ctx.lineTo(xb - L * Math.cos(ang - .45), yb - L * Math.sin(ang - .45));
      ctx.lineTo(xb - L * Math.cos(ang + .45), yb - L * Math.sin(ang + .45)); ctx.fill();
    }
    if (lab <= 0) return;
    ctx.font = `750 21px ${FONT}`; ctx.textAlign = 'center';
    const lx = (xa + 2 * cx + xb) / 4, ly = (ya + 2 * cy + yb) / 4 - 10;   // label on the curve's peak
    const t = '× 0.37', tw = ctx.measureText(t).width + 18;
    const sc = 0.6 + 0.4 * (1 - Math.pow(1 - lab, 3)) + 0.12 * Math.sin(Math.PI * lab);
    ctx.save(); ctx.globalAlpha = lab; ctx.translate(lx, ly - 7); ctx.scale(sc, sc); ctx.translate(-lx, -(ly - 7));
    ctx.fillStyle = '#fde7dc'; ctx.beginPath(); ctx.roundRect(lx - tw / 2, ly - 22, tw, 30, 15); ctx.fill();
    ctx.fillStyle = '#9a3d12'; ctx.fillText(t, lx, ly);
    ctx.restore();
    ctx.globalAlpha = 1;
  }

  /* ---------- states ---------- */
  const show = (el, on) => el && el.classList.toggle('on', on);
  function finish() {
    token++; cancelAnimationFrame(raf);
    er.classList.remove('run'); intro = 0; appear = 1; litG = 5; cur = null; morph = 1; ghost = null; done = 3; drawing = null; eq = null; eqA = 0;
    rows.forEach((r) => show(r, true)); ratios.forEach((r) => { show(r, true); r.classList.remove('hit'); }); show(sum, true);
    cap.innerHTML = 'Every bar is <b>1/e ≈ 0.37</b> of the bar before.';
    draw();
  }

  let token = 0, raf = 0;
  const wait = (ms, t) => new Promise((res, rej) => setTimeout(() => (t === token ? res() : rej()), ms));
  const tween = (ms, t, f) => new Promise((res, rej) => {
    const s = performance.now();
    const step = (now) => {
      if (t !== token) return rej();
      const k = Math.min(1, (now - s) / ms); f(k); draw();
      if (k < 1) raf = requestAnimationFrame(step); else res();
    };
    raf = requestAnimationFrame(step);
  });
  async function play() {
    const t = ++token; cancelAnimationFrame(raf);
    er.classList.add('run'); intro = 0; appear = 0; litG = 0; cur = null; morph = 0; ghost = null; done = 0; drawing = null; eq = null; eqA = 0;
    rows.forEach((r) => show(r, false)); ratios.forEach((r) => { show(r, false); r.classList.remove('hit'); }); show(sum, false);
    cap.textContent = '';
    if (!ctx) size(); draw();
    try {
      // 0. the million: the number, then it breaks up into 1,000 grey squares
      await wait(400, t);
      await tween(450, t, (k) => { intro = k; });
      await wait(700, t);
      cap.innerHTML = 'Each square is <b>1,000 payments</b>';
      await tween(1300, t, (k) => { intro = Math.max(0, 1 - k * 2.2); appear = k; });
      await wait(450, t);
      // 1. each group lights up
      const ms = [850, 700, 650, 600, 550];
      for (let g = 0; g < N.length; g++) {
        cap.innerHTML = `<b>${PCT[g]}%</b> pass through ${NAME[g]}`;
        show(rows[g], true);
        await tween(ms[g], t, (k) => { cur = { g, k }; });
        cur = null; litG = g + 1; draw();
        await wait(180, t);
      }
      // 2. into bars
      cap.innerHTML = 'Stack each group into a bar';
      await wait(350, t);
      await tween(1200, t, (k) => { morph = k; });
      await wait(300, t);
      // 3. the division, three times
      for (let g = 1; g <= 3; g++) {
        eq = { a: PCT[g], b: PCT[g - 1], r: RATIO[g] };
        cap.innerHTML = `Shrink the ${NAME[g - 1]} bar by 1/e and it lands on ${NAME[g]}`;
        await tween(1500, t, (k) => { ghost = { g, k }; eqA = Math.min(1, k * 3); });
        show(ratios[g - 1], true); ratios[g - 1].classList.add('hit');
        cap.innerHTML = `${NAME[g]} ÷ ${NAME[g - 1]}: <b>${PCT[g]} ÷ ${PCT[g - 1]} = ${RATIO[g]}</b>, about 1/e`;
        await tween(750, t, (k) => { drawing = { g, k }; });      // the arrow draws itself from bar to bar
        drawing = null; done = g; draw();
        await wait(450, t);
        ratios[g - 1].classList.remove('hit');
        await tween(250, t, (k) => { eqA = 1 - k; });
        ghost = null; draw();
        await wait(150, t);
      }
      show(sum, true); ratios.forEach((r) => r.classList.add('hit'));
      cap.innerHTML = 'Every bar is <b>1/e ≈ 0.37</b> of the bar before.';
      await wait(1400, t);
      ratios.forEach((r) => r.classList.remove('hit'));
      er.classList.remove('run');
    } catch (e) { /* replaced by a newer run or by finish() */ }
  }

  /* ---------- wiring ---------- */
  const root = document.documentElement;
  const present = root.classList.contains('present') && !root.classList.contains('reduce');
  finish();
  if (!present) return;

  const isOpen = () => pop.classList.contains('open') && !pop.classList.contains('closing');
  function open() { pop.classList.remove('closing'); pop.classList.add('open'); size(); play(); }
  function close(now) {
    if (!pop.classList.contains('open')) return;
    token++; cancelAnimationFrame(raf);
    if (now) { pop.classList.remove('open', 'closing'); finish(); return; }
    pop.classList.add('closing');
    setTimeout(() => { pop.classList.remove('open', 'closing'); finish(); }, 260);
  }

  /* a window resize (e.g. going full screen) re-matches the canvas resolution */
  addEventListener('resize', () => { if (pop.classList.contains('open') && size()) draw(); });

  /* The slide's own build plays first. The popup waits for one extra "next" press before it opens.
     Arriving on, or leaving, slide 8 resets that and keeps the popup closed. */
  let shown = false;
  let was = slide.classList.contains('dm-play');
  new MutationObserver(() => {
    const now = slide.classList.contains('dm-play');
    if (now !== was) { shown = false; close(true); }
    was = now;
  }).observe(slide, { attributes: true, attributeFilter: ['class'] });

  /* one click closes it; the click never reaches the slide-show, so it does not change slide */
  ['pointerdown', 'pointerup', 'click'].forEach((t) => pop.addEventListener(t, (e) => {
    e.stopPropagation();
    if (t === 'pointerup' && isOpen()) close();
  }));

  /* keys: caught before the slide-show sees them. "Next" closes the popup and stays on slide 8; R (re)plays it */
  const active = () => { const slot = slide.parentElement; return !slot.classList.contains('slot') || slot.classList.contains('on'); };
  addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey || !active()) return;
    const isNext = ['ArrowRight', 'PageDown', ' ', 'Enter'].includes(e.key);
    if (e.key === 'r' || e.key === 'R') { e.preventDefault(); e.stopImmediatePropagation(); if (isOpen()) play(); else { open(); shown = true; } return; }
    if (isOpen() && isNext) { e.preventDefault(); e.stopImmediatePropagation(); close(); return; }
    if (!shown && isNext) { e.preventDefault(); e.stopImmediatePropagation(); open(); shown = true; return; }
  }, true);
})();
