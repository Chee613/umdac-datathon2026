/* Slide 5: when the slide arrives going forward (deck-motion.js adds .dm-play), an orange ring travels the 7 steps in
   order, lighting each card for a moment, and lands on output.csv. Going back or printing shows the slide at rest.
   (Slides 3 and 25 are pure CSS / deck-motion; see moments.css.) */
(function () {
  const root = document.documentElement;
  const line = document.querySelector('.line7');
  if (!line || !root.classList.contains('present') || root.classList.contains('reduce')) return;
  const slide = line.closest('.slide'), cards = [...line.querySelectorAll('.st')];
  const ring = document.createElement('i'); ring.className = 'mm-ring'; line.appendChild(ring);
  let timers = [];
  const at = (el) => {                                   // centre of a card's number badge, in unscaled px inside .line7
    const k = slide.getBoundingClientRect().width / 1920 || 1, L = line.getBoundingClientRect(), r = el.getBoundingClientRect();
    return [(r.left - L.left + r.width / 2) / k, (r.top - L.top + r.height / 2) / k];
  };
  const put = (j, animate) => {
    const [x, y] = at(cards[j].querySelector('.n'));
    if (!animate) ring.style.transition = 'none';
    ring.style.transform = `translate(${x}px, ${y}px)`;
    if (!animate) { void ring.offsetWidth; ring.style.transition = ''; }
  };
  function reset() { timers.forEach(clearTimeout); timers = []; ring.classList.remove('on'); cards.forEach((c) => c.classList.remove('lit')); }
  function play() {
    reset();
    const t0 = 1000, step = 420;
    timers.push(setTimeout(() => { put(0, false); ring.classList.add('on'); }, t0 - 150));
    cards.forEach((c, j) => {
      timers.push(setTimeout(() => {
        if (j) put(j, true);
        timers.push(setTimeout(() => c.classList.add('lit'), j ? 300 : 0));
        if (j < cards.length - 1) timers.push(setTimeout(() => c.classList.remove('lit'), 300 + 650));
      }, t0 + j * step));
    });
    const end = t0 + (cards.length - 1) * step + 900;
    timers.push(setTimeout(() => ring.classList.remove('on'), end));
    timers.push(setTimeout(() => cards[cards.length - 1].classList.remove('lit'), end + 900));
  }
  new MutationObserver(() => { if (slide.classList.contains('dm-play')) play(); else reset(); })
    .observe(slide, { attributes: true, attributeFilter: ['class'] });
})();
