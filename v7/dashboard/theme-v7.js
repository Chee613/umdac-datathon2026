/* Screen view: a left sidebar with one pill per page; clicking a pill shows that page.
   The dashboard's fluid pages fill the space beside the sidebar; the appendix's fixed
   1920 × 1440 pages are scaled to fit it. Print / PDF export still shows every page. */
(function () {
  const LABELS = {
    D0: 'Overview', D1: 'Rule 1', D2: 'Rule 2', D3: 'Rule 3', D4: 'Rule 4', D5: 'Rule 5',
    D6: 'Rule 6', D7: 'Rule 7', D7b: 'Rule 8', D8: 'Rule 9', D9: 'Rule 10', D10: 'Rule 11',
    D11: 'Rule 12', D12: 'Method', D13: 'Coverage'
  };
  const root = document.documentElement;
  const pages = [...document.querySelectorAll('.page')];
  if (!pages.length) return;
  const fixed = !document.getElementById('viewport');                 // appendix: fixed-size pages
  const idOf = (p) => (p.querySelector('.d-tag, .kicker .n') || {}).textContent || '';
  const topicOf = (p) => { const k = p.querySelector('.d-kicker, .kicker'); return k ? k.textContent.replace(idOf(p), '').trim() : ''; };
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');

  const nav = document.createElement('nav');
  nav.className = 'side-nav';
  nav.setAttribute('aria-label', 'Pages');
  nav.innerHTML = `<div class="sn-head"><img src="../../shared/assets/swift-logo.png" alt="Swift"><div class="sn-title">DDoS</div>`
    + `<div class="sn-sub">${fixed ? 'Technical appendix' : 'Dashboard'}</div></div><div class="sn-list">`
    + pages.map((p, i) => { const id = idOf(p); return `<button type="button" class="sn-pill" data-i="${i}" title="${esc(id + ' · ' + topicOf(p))}">`
      + `<span class="sn-id">${esc(id)}</span><span class="sn-lab">${esc(LABELS[id] || id)}</span></button>`; }).join('') + '</div>';
  document.body.prepend(nav);
  const pills = [...nav.querySelectorAll('.sn-pill')];
  root.classList.add('side-on');
  if (fixed) root.classList.add('fixed-pages');

  if (!fixed) {
    pages.forEach((p, i) => {
      p.classList.add('has-nav');
      const pNav = nav.cloneNode(true);
      pNav.classList.add('page-side-nav');
      const curPill = pNav.querySelectorAll('.sn-pill')[i];
      if (curPill) curPill.setAttribute('aria-current', 'page');
      p.prepend(pNav);
    });
  }

  function fit() {                                                   // appendix only: scale the page into the free area
    if (!fixed) return;
    const w = root.clientWidth - nav.getBoundingClientRect().width, h = window.innerHeight;
    const s = Math.min(w / 1920, h / 1440);
    root.style.setProperty('--s', s);
    root.style.setProperty('--ox', ((w - 1920 * s) / 2) + 'px');
    root.style.setProperty('--oy', ((h - 1440 * s) / 2) + 'px');
  }
  /* dashboard rule pages: a wide chart in a tall card leaves empty bands above and below it.
     Measure how tall the chart row really needs to be, shrink it to that, and let the
     takeaway cards below take the freed height. Screen only: the values are read by
     @media screen rules in theme-v7.css, so the printed PDF keeps its own layout. */
  function fitHero() {
    if (fixed) return;
    const p = pages.find((q) => q.classList.contains('active'));
    const hero = p && p.querySelector(':scope > .d-hero'), cards = p && p.querySelector(':scope > .d-cards');
    if (!hero || !cards) return;
    p.classList.remove('fit-hero');
    const avail = hero.getBoundingClientRect().height;               // what the row gets today
    let need = 0;
    for (const f of hero.querySelectorAll(':scope > .d-frame')) {
      const img = f.querySelector(':scope > img');
      if (img) {
        if (!img.naturalWidth) return;                               // not loaded yet: refit on load
        const drawn = img.clientWidth * img.naturalHeight / img.naturalWidth;
        need = Math.max(need, f.offsetHeight - img.clientHeight + Math.min(drawn, img.clientHeight + 9999));
      }
    }
    hero.style.flex = 'none'; hero.style.height = 'auto';            // natural height of any non-chart card
    for (const f of hero.querySelectorAll(':scope > .d-frame')) if (!f.querySelector(':scope > img')) need = Math.max(need, f.offsetHeight);
    hero.style.flex = ''; hero.style.height = '';
    if (!need || need >= avail - 4) return;
    p.style.setProperty('--hero-h', Math.ceil(need) + 'px');
    p.classList.add('fit-hero');
  }
  function show(i) {
    i = Math.max(0, Math.min(pages.length - 1, i));
    pages.forEach((p, j) => p.classList.toggle('active', j === i));
    pills.forEach((b, j) => (j === i ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current')));
    history.replaceState(null, '', '#' + idOf(pages[i]));
    fit(); fitHero();
  }
  document.body.addEventListener('click', (e) => { const b = e.target.closest('.sn-pill'); if (b) show(+b.dataset.i); });
  window.addEventListener('resize', () => { fit(); fitHero(); });
  document.querySelectorAll('.d-frame > img').forEach((im) => im.addEventListener('load', fitHero));
  const start = pages.findIndex((p) => '#' + idOf(p) === location.hash);
  show(start < 0 ? 0 : start);
})();
