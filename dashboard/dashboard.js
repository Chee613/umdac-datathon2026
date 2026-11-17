/* dashboard/dashboard.js: renders rule cards from rules.js, builds navigation and page footers,
   scales the 1920 × 1440 sheets, scroll-spy, confidence filter, chart zoom, keyboard.
   All DOM text goes through textContent (rule text is data, not markup). */
(function () {
  "use strict";
  const DD = window.DD;
  const root = document.documentElement;
  const params = new URLSearchParams(location.search);
  const PAGE_W = 1920;
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
  const svgUse = (id) => { const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"); s.setAttribute("class", "i"); const u = document.createElementNS("http://www.w3.org/2000/svg", "use"); u.setAttribute("href", "#" + id); s.appendChild(u); return s; };
  const CONF = { high: ["chip--high", "i-check", "High confidence"], partial: ["chip--partial", "i-half", "Mechanism confirmed · size estimated"], open: ["chip--open", "i-question", "Open"] };
  function chip(kind, label) {
    const [cls, icon, text] = CONF[kind];
    const c = el("span", "chip " + cls); const d = el("span", "chip-dot"); d.appendChild(svgUse(icon)); c.append(d, document.createTextNode(label || text)); return c;
  }

  /* ---------------------------------------------------------------- rule cards */
  const byPage = {};
  DD.rules.forEach((r) => (byPage[r.page] = byPage[r.page] || []).push(r));
  document.querySelectorAll("[data-rules]").forEach((box) => {
    const rules = byPage[box.dataset.rules] || [];
    rules.forEach((r) => {
      const card = el("article", "rule-card");
      card.dataset.confidence = r.confidence;
      if (r.confNote) card.dataset.confNote = r.confNote;
      if (r.chart) card.dataset.evidence = r.chart;
      const head = el("header");
      head.append(el("span", "rule-id", r.id + (r.rank ? `  ·  rank ${r.rank}` : "")), chip(r.confidence));
      if (r.confNote === "partial") head.append(chip("partial", "part estimated"));
      head.append(el("h3", "rule-name", r.name));
      const dl = el("dl", "rule-fields");
      [["When", r.when], ["What changes", r.changes], ["By how much", r.size], ["Does not apply", r.notWhen]].forEach(([k, v]) => { dl.append(el("dt", null, k), el("dd", null, v)); });
      dl.append(el("dt", null, "Recipe")); const dd = el("dd"); dd.append(el("code", null, r.recipe)); dl.append(dd);
      card.append(head, dl);
      const foot = el("p", "evidence-line"); foot.append(el("b", null, "Evidence: "), document.createTextNode(r.evidence + "  ·  " + r.realism));
      card.append(foot);
      box.append(card);
      // rule ↔ evidence: hovering a rule highlights the charts it cites (continuous feedback)
      const linked = () => (r.chart || "").split(/\s+/).filter(Boolean).map((id) => document.getElementById(id)).filter(Boolean);
      card.addEventListener("pointerenter", () => { card.classList.add("is-hover"); linked().forEach((f) => f.classList.add("is-linked")); });
      card.addEventListener("pointerleave", () => { card.classList.remove("is-hover"); linked().forEach((f) => f.classList.remove("is-linked")); });
    });
  });

  /* ---------------------------------------------------------------- page chips, footers, nav */
  const pages = Array.from(document.querySelectorAll(".page"));
  const wraps = pages.map((p) => p.parentElement);
  const nav = document.getElementById("nav");
  pages.forEach((p, i) => {
    const code = p.dataset.page, name = p.dataset.name;
    const rules = byPage[code] || [];
    const box = p.querySelector("[data-chips]");
    if (box) {
      const kinds = new Set(rules.map((r) => r.confidence)); if (rules.some((r) => r.confNote === "partial")) kinds.add("partial");
      ["high", "partial", "open"].forEach((k) => { if (kinds.has(k)) box.append(chip(k)); });
    }
    const f = p.querySelector(".pg-foot");
    if (f) {
      const prev = pages[i - 1], next = pages[i + 1];
      const a1 = el("a", null, prev ? `◂ ${prev.dataset.page} ${prev.dataset.name}` : ""); if (prev) a1.href = "#" + prev.dataset.page;
      const mid = el("span", "mid", `DDoS 2.0 · Swift case · page ${i + 1} of ${pages.length}`);
      const a2 = el("a", null, next ? `${next.dataset.page} ${next.dataset.name} ▸` : ""); if (next) a2.href = "#" + next.dataset.page;
      f.append(a1, mid, a2);
    }
    const link = el("a"); link.href = "#" + code;
    link.append(el("span", "code", code), el("span", null, name));
    const dots = el("span", "dots");
    [...new Set(rules.map((r) => r.confidence))].forEach((k) => { const d = el("i"); d.style.background = `var(--conf-${k})`; dots.append(d); });
    link.append(dots);
    nav.append(link);
  });
  const links = Array.from(nav.querySelectorAll("a"));

  /* ---------------------------------------------------------------- D13: matrix and ladder */
  const matrix = document.getElementById("matrix");
  if (matrix) {
    const cols = pages.map((p) => p.dataset.page).filter((c) => byPage[c]);
    const thead = el("thead"); const hr = el("tr"); hr.append(el("th", null, "Field")); cols.forEach((c) => hr.append(el("th", "p", c))); thead.append(hr); matrix.append(thead);
    const tb = el("tbody");
    DD.FIELDS.forEach((f) => {
      const tr = el("tr"); tr.append(el("td", "f", f));
      cols.forEach((c) => { const td = el("td", "p"); if (byPage[c].some((r) => r.fields.includes(f))) td.append(el("span", "dot")); tr.append(td); });
      tb.append(tr);
    });
    matrix.append(tb);
    const hi = document.getElementById("ladder-high");
    DD.rules.filter((r) => r.confidence === "high").forEach((r) => hi.append(el("li", null, r.id)));
    DD.partial.forEach((t) => document.getElementById("ladder-partial").append(el("li", null, t)));
    DD.open.forEach((t) => document.getElementById("ladder-open").append(el("li", null, t)));
  }

  /* ---------------------------------------------------------------- print preview */
  if (params.has("print")) {
    root.classList.add("print-preview");
    document.querySelector(".sheets").style.alignItems = "center";
  }

  /* ---------------------------------------------------------------- scaling (sheets = PDF pages) */
  const sheets = document.querySelector(".sheets");
  function scale() {
    const avail = sheets.clientWidth - 64;
    root.style.setProperty("--s", Math.min(1, avail / PAGE_W).toFixed(5));
    movePill(true);
  }

  /* ---------------------------------------------------------------- scroll-spy + spring pill */
  const pill = nav.querySelector(".pill");
  const pillSpring = DD.motion.createSpring({ value: 0, dampingRatio: 1, response: 0.3, onUpdate: (y) => (pill.style.transform = `translateY(${y}px)`) });
  let active = 0;
  function movePill(instant) {
    const a = links[active]; if (!a) return;
    pill.style.height = a.offsetHeight + "px";
    if (instant) pillSpring.jump(a.offsetTop); else pillSpring.to(a.offsetTop);
  }
  function setActive(i) {
    if (i === active && links[i].getAttribute("aria-current") === "true") return;
    active = i;
    links.forEach((l, k) => l.setAttribute("aria-current", k === i ? "true" : "false"));
    const now = document.getElementById("now"); now.textContent = "";
    now.append(el("span", null, pages[i].dataset.page), document.createTextNode(pages[i].dataset.name));
    movePill(false);
  }
  const io = new IntersectionObserver((entries) => {
    let best = null;
    wraps.forEach((w, i) => { const r = w.getBoundingClientRect(); const vis = Math.min(innerHeight, r.bottom) - Math.max(56, r.top); if (vis > 0 && (!best || vis > best.vis)) best = { i, vis }; });
    if (best) setActive(best.i);
  }, { threshold: [0, 0.25, 0.5, 0.75, 1] });
  wraps.forEach((w) => io.observe(w));

  links.forEach((a, i) => a.addEventListener("click", (e) => {
    e.preventDefault();
    wraps[i].scrollIntoView({ behavior: DD.motion.prefersReduced() ? "auto" : "smooth", block: "start" });   // native, interruptible
    history.replaceState(null, "", "#" + pages[i].dataset.page);
  }));

  /* ---------------------------------------------------------------- confidence filter (dims, never hides) */
  document.querySelectorAll(".filters button").forEach((b) => b.addEventListener("click", () => {
    document.body.dataset.filter = b.dataset.f;
    document.querySelectorAll(".filters button").forEach((x) => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
  }));

  /* ---------------------------------------------------------------- chart zoom */
  document.querySelectorAll(".chart-img").forEach((img) => {
    img.addEventListener("click", () => DD.lightbox.open(img));
    img.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); DD.lightbox.open(img); } });
  });

  /* ---------------------------------------------------------------- keyboard */
  addEventListener("keydown", (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (DD.lightbox.isOpen) { if (e.key === "Escape") { e.preventDefault(); DD.lightbox.close(); } return; }
    const go = (i) => { const k = Math.max(0, Math.min(pages.length - 1, i)); wraps[k].scrollIntoView({ behavior: DD.motion.prefersReduced() ? "auto" : "smooth", block: "start" }); };
    if (e.key === "j" || e.key === "J") go(active + 1);
    else if (e.key === "k" || e.key === "K") go(active - 1);
  });

  /* ---------------------------------------------------------------- start */
  scale();
  addEventListener("resize", scale);
  setActive(0);
  if (location.hash) { const t = document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView({ block: "start" }); }
})();
