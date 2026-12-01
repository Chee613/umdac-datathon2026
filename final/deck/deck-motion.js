/* Deck-wide motion for the final pitch (slideshow mode only; the printable view and reduced-motion stay still).
   Each time a slide arrives going FORWARD it plays one short choreography (about 1 s):
     1. headline, then subtitle, rise into place; the detective robot pops in;
     2. the slide's cards and panels rise one after another, in reading order;
     3. bars grow from zero (left to right, or bottom up) and numbers count up to their value;
     4. the blue "say" line lands last with a light sheen.
   Going BACKWARD shows the slide at rest, so jumping back to answer a question is instant.
   Signature moment: the progress chart (the "climb" slide) draws its line and lights each version's point in turn.
   A thin progress bar along the bottom of the screen follows the current slide. */
(function () {
  const root = document.documentElement;
  const stage = document.querySelector('.stage');
  if (!stage || !root.classList.contains('present')) return;
  const reduce = root.classList.contains('reduce');
  const slots = [...stage.querySelectorAll('.slot')];
  const slides = slots.map((s) => s.querySelector('.slide'));

  /* ---------- progress bar ---------- */
  const prog = document.createElement('div'); prog.className = 'dm-progress'; prog.innerHTML = '<i></i>';
  stage.appendChild(prog);
  const setProgress = (k) => prog.firstChild.style.setProperty('--p', ((k + 1) / slots.length).toFixed(4));

  if (reduce) {
    const idx = () => slots.findIndex((s) => s.classList.contains('on'));
    new MutationObserver(() => setProgress(idx())).observe(stage, { subtree: true, attributes: true, attributeFilter: ['class'] });
    setProgress(Math.max(0, idx()));
    return;
  }

  /* ---------- timing (ms) ---------- */
  const T = { h1: 40, lead: 130, bot: 180, block0: 200, step: 70, maxStep: 11, bar: 170, barStep: 50, count: 950 };

  const isBoxed = (el) => {
    const cs = getComputedStyle(el);
    const bg = cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent';
    const img = cs.backgroundImage !== 'none';
    const border = parseFloat(cs.borderTopWidth) > 0 && cs.borderTopStyle !== 'none';
    return bg || img || border || cs.boxShadow !== 'none';
  };
  const hasBlockKids = (el) => [...el.children].some((k) => !/^inline/.test(getComputedStyle(k).display));
  const SKIP = '.top, aside, script, h1, .lead, .f-bot, .bot, .say';

  /* the units that rise one after another: outermost boxed elements (cards, panels, tiles),
     or plain leaves (paragraphs, images) when nothing around them is boxed */
  function findBlocks(slide) {
    const out = [], area = slide.offsetWidth * slide.offsetHeight;
    (function walk(el) {
      for (const c of el.children) {
        if (c.matches(SKIP)) continue;
        if (c.offsetWidth < 30 || c.offsetHeight < 16) continue;
        const big = c.offsetWidth * c.offsetHeight > 0.42 * area;
        if (isBoxed(c) && !(big && hasBlockKids(c))) { out.push(c); continue; }
        if (c.children.length && hasBlockKids(c)) walk(c); else out.push(c);
      }
    })(slide);
    return out;
  }

  const NUM = /^([~$≈]?)(\d[\d,]*(?:\.\d+)?)(%|×|x|M|K| ?s| ?min| ?MB| ?GB)?$/;
  const NUM_SKIP = '.n, .pg, .sec, .lb, .climb, aside, .ax, [data-nocount]';
  function findNumbers(slide) {
    const out = [], tw = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
    for (let t; (t = tw.nextNode());) {
      const s = t.nodeValue.trim(), m = s && NUM.exec(s), p = t.parentElement;
      if (!m || !p || p.closest(NUM_SKIP)) continue;
      const v = parseFloat(m[2].replace(/,/g, ''));
      if (!(v > 0) || (v < 10 && !m[2].includes('.') && !m[3])) continue;   // skip 0 and bare small integers (step numbers)
      if (parseFloat(getComputedStyle(p).fontSize) < 18) continue;
      out.push({ node: t, text: t.nodeValue, pre: t.nodeValue.slice(0, t.nodeValue.indexOf(s)), post: t.nodeValue.slice(t.nodeValue.indexOf(s) + s.length),
        a: m[1], b: m[3] || '', v, dec: (m[2].split('.')[1] || '').length, comma: m[2].includes(',') });
    }
    return out;
  }

  /* ---------- prepare every slide once ---------- */
  const plans = slides.map((slide) => {
    const plan = { slide, nums: [], timers: [] };
    const h1 = slide.querySelector('h1'); if (h1) { h1.classList.add('dm-rise', 'dm-h'); h1.style.setProperty('--dm-d', T.h1 + 'ms'); }
    slide.querySelectorAll('.lead, .t-score, .team-tag').forEach((el, j) => { el.classList.add('dm-rise'); el.style.setProperty('--dm-d', T.lead + j * 60 + 'ms'); });
    slide.querySelectorAll('.f-bot, .bot img').forEach((el) => { el.classList.add('dm-bot'); el.style.setProperty('--dm-d', T.bot + 'ms'); });

    const blocks = findBlocks(slide);
    const delayOf = new Map();
    blocks.forEach((b, i) => {
      const d = T.block0 + Math.min(i, T.maxStep) * T.step;
      b.classList.add('dm-rise'); b.style.setProperty('--dm-d', d + 'ms'); delayOf.set(b, d);
    });
    const blockDelay = (el) => { for (let e = el; e && e !== slide; e = e.parentElement) if (delayOf.has(e)) return delayOf.get(e); return T.block0; };

    let j = 0;
    slide.querySelectorAll('.tr > i, .bb > div').forEach((el) => { if (el.closest('[data-nomotion]')) return; el.classList.add('dm-barx'); el.style.setProperty('--dm-d', blockDelay(el) + T.bar + Math.min(j++, 14) * T.barStep + 'ms'); });
    j = 0;
    slide.querySelectorAll('.vb > i').forEach((el) => { el.classList.add('dm-bary'); el.style.setProperty('--dm-d', blockDelay(el) + T.bar + Math.min(j++, 14) * 40 + 'ms'); });

    const say = slide.querySelector(':scope > .say');
    if (say) {
      const last = blocks.length ? T.block0 + Math.min(blocks.length - 1, T.maxStep) * T.step : T.block0;
      say.classList.add('dm-rise', 'dm-say'); say.style.setProperty('--dm-d', last + 160 + 'ms');
    }

    plan.nums = findNumbers(slide).map((n) => {
      const bar = n.node.parentElement.closest('.dm-barx, .dm-bary');
      n.delay = bar ? parseFloat(bar.style.getPropertyValue('--dm-d')) : blockDelay(n.node.parentElement) + 120;
      return n;
    });

    /* the climb chart: line draws, points light up as the line reaches them */
    /* the line is wiped in left to right at a steady speed, so each dot and label can be timed to the moment
       the line reaches its x position (works with SVG circles or HTML .dot markers) */
    const climb = slide.querySelector('.climb');
    const line = climb && climb.querySelector('polyline'), svg = line && line.ownerSVGElement;
    if (svg) {
      const d0 = blockDelay(climb) + 250, dur = 1500, vbw = svg.viewBox.baseVal.width || 1000;
      svg.classList.add('dm-wipe'); svg.style.setProperty('--dm-d', d0 + 'ms'); svg.style.setProperty('--dm-dur', dur + 'ms');
      const xs = line.getAttribute('points').trim().split(/\s+/).map((p) => +p.split(',')[0] / vbw);   // 0..1 across the chart
      const at = (f) => d0 + dur * Math.max(0, Math.min(1, f));
      climb.querySelectorAll('circle, .dot').forEach((c, k) => {
        const f = c.tagName === 'circle' ? +c.getAttribute('cx') / vbw : xs[Math.min(k, xs.length - 1)];
        c.classList.add('dm-dot'); c.style.setProperty('--dm-d', at(f) + 'ms');
      });
      climb.querySelectorAll('.pt').forEach((p, k) => { p.classList.add('dm-pop'); p.style.setProperty('--dm-d', at(xs[Math.min(k, xs.length - 1)]) + 80 + 'ms'); });
      climb.querySelectorAll('.ax').forEach((a, k) => { a.classList.add('dm-rise'); a.style.setProperty('--dm-d', d0 + k * 60 + 'ms'); });
    }
    return plan;
  });

  /* ---------- count-up ---------- */
  const fmt = (n, x) => {
    let s = x.toFixed(n.dec);
    if (n.comma) { const [a, b] = s.split('.'); s = a.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (b ? '.' + b : ''); }
    return n.pre + n.a + s + n.b + n.post;
  };
  function countUp(plan) {
    const t0 = performance.now();
    plan.nums.forEach((n) => { n.node.nodeValue = fmt(n, 0); });
    const tick = (now) => {
      let live = false;
      for (const n of plan.nums) {
        const t = (now - t0 - n.delay) / T.count;
        if (t >= 1) { if (n.node.nodeValue !== n.text) n.node.nodeValue = n.text; continue; }
        live = true;
        if (t > 0) n.node.nodeValue = fmt(n, n.v * (1 - Math.pow(1 - t, 3)));
      }
      if (live && plan.slide.classList.contains('dm-play')) plan.raf = requestAnimationFrame(tick); else restore(plan);
    };
    plan.raf = requestAnimationFrame(tick);
    /* safety net: whatever happens to animation frames, every number ends on its real value */
    const last = plan.nums.reduce((m, n) => Math.max(m, n.delay), 0) + T.count + 300;
    clearTimeout(plan.safe); plan.safe = setTimeout(() => restore(plan), last);
  }
  function restore(plan) { cancelAnimationFrame(plan.raf); clearTimeout(plan.safe); plan.nums.forEach((n) => { n.node.nodeValue = n.text; }); }

  /* ---------- play on arrival ---------- */
  let cur = slots.findIndex((s) => s.classList.contains('on'));
  function arrive(k, forward) {
    plans.forEach((p, j) => { if (j !== k && p.slide.classList.contains('dm-play')) { p.slide.classList.remove('dm-play'); restore(p); } });
    const p = plans[k]; setProgress(k);
    if (!forward) return;
    p.slide.classList.remove('dm-play'); void p.slide.offsetWidth; p.slide.classList.add('dm-play');
    countUp(p);
  }
  new MutationObserver(() => {
    const k = slots.findIndex((s) => s.classList.contains('on'));
    if (k < 0 || k === cur) return;
    const fwd = k > cur; cur = k; arrive(k, fwd);
  }).observe(stage, { subtree: true, attributes: true, attributeFilter: ['class'] });
  /* the slide open at page load stays still: the robot-placement script measures the cards on load */
  if (cur >= 0) arrive(cur, false);
})();
