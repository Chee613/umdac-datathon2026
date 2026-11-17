/* presentation/deck.js: scaling, navigation, drag/flick, HUD, notes, chart zoom, print mode.
   Motion follows the apple-design skill: respond on input immediately, never lock input,
   retarget springs from the current on-screen value, hand off release velocity, project
   momentum, rubber-band at the ends. Everything here is live-only; print is static. */
(function () {
  "use strict";
  const W = 1920, H = 1080;
  const root = document.documentElement;
  const params = new URLSearchParams(location.search);
  const { createSpring, project, rubberband, releaseVelocity, prefersReduced } = window.DD.motion;

  const stage = document.querySelector(".stage");
  const trackEl = document.querySelector(".track");
  const slots = Array.from(document.querySelectorAll(".slot"));
  const slides = slots.map((s) => s.querySelector(".slide"));
  const count = slides.length;
  const hud = document.querySelector(".hud");
  const announce = document.getElementById("announce");
  const notesSheet = document.querySelector(".notes-sheet");
  let index = 0;

  /* ---------------------------------------------------------------- print preview */
  if (params.has("print")) {
    root.classList.add("print-preview");
    const fit = () => root.style.setProperty("--pzoom", Math.min(1, (innerWidth - 48) / W).toFixed(4));
    fit(); addEventListener("resize", fit);
    return;   // static: no navigation in print preview
  }
  if (prefersReduced()) root.classList.add("reduce-motion");

  /* ---------------------------------------------------------------- scaling */
  function layout() {
    root.style.setProperty("--scale", Math.min(innerWidth / W, innerHeight / H).toFixed(5));
    track.jump(-index * innerWidth);
  }
  const track = createSpring({
    value: 0, dampingRatio: 1, response: 0.38,
    onUpdate: (x) => { trackEl.style.transform = `translate3d(${x}px,0,0)`; }
  });

  /* ---------------------------------------------------------------- HUD */
  const acts = slides.map((s) => s.dataset.act || "");
  const progress = hud.querySelector(".progress");
  slides.forEach((s, i) => {
    const seg = document.createElement("i");
    if (i > 0 && acts[i] !== acts[i - 1]) seg.classList.add("gap");
    progress.appendChild(seg);
  });
  const segs = Array.from(progress.children);
  function updateHUD() {
    hud.querySelector(".count").textContent = `${String(index + 1).padStart(2, "0")} / ${count}`;
    hud.querySelector(".act").textContent = acts[index];
    segs.forEach((seg, i) => { seg.classList.toggle("done", i < index); seg.classList.toggle("now", i === index); });
    hud.querySelector(".prev").disabled = index === 0;
    hud.querySelector(".next").disabled = index === count - 1;
  }
  let idleTimer = 0;
  function wake() {
    hud.classList.remove("is-idle");
    clearTimeout(idleTimer);
    idleTimer = setTimeout(() => { if (!hud.matches(":hover, :focus-within")) hud.classList.add("is-idle"); }, 2500);
  }
  addEventListener("pointermove", wake, { passive: true });
  addEventListener("keydown", wake);

  /* press feedback on pointer-down; commit on pointer-up (cancel if the pointer leaves) */
  hud.querySelectorAll("button").forEach((b) => {
    b.addEventListener("pointerdown", () => b.classList.add("is-pressed"));
    ["pointerup", "pointerleave", "pointercancel"].forEach((t) => b.addEventListener(t, () => b.classList.remove("is-pressed")));
  });
  hud.querySelector(".prev").addEventListener("click", () => go(index - 1));
  hud.querySelector(".next").addEventListener("click", () => go(index + 1));
  hud.querySelector(".notes-btn").addEventListener("click", toggleNotes);

  /* ---------------------------------------------------------------- navigation */
  function go(i, opts = {}) {
    const next = Math.max(0, Math.min(count - 1, i));
    const changed = next !== index;
    index = next;
    track.to(-index * innerWidth, { dampingRatio: 1, response: 0.38, ...opts });   // interruptible
    slots.forEach((s, k) => {
      const current = k === index;
      s.classList.toggle("is-current", current);
      s.toggleAttribute("inert", !current);
      s.setAttribute("aria-hidden", current ? "false" : "true");
    });
    updateHUD();
    if (changed) {
      announce.textContent = `Slide ${index + 1} of ${count}: ${slides[index].dataset.title || ""}`;
      history.replaceState(null, "", `#${index + 1}`);
      if (notesSheet.classList.contains("is-open")) fillNotes();
    }
  }

  /* keyboard: respond on keydown, no debounce, no queue */
  let digits = "", digitTimer = 0;
  addEventListener("keydown", (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (window.DD.lightbox.isOpen) {
      if (e.key === "Escape" || e.key === "Enter" || e.key === " ") { e.preventDefault(); window.DD.lightbox.close(); }
      return;
    }
    const k = e.key;
    if (k === "ArrowRight" || k === "PageDown" || (k === " " && !e.shiftKey)) { e.preventDefault(); go(index + 1); }
    else if (k === "ArrowLeft" || k === "PageUp" || (k === " " && e.shiftKey)) { e.preventDefault(); go(index - 1); }
    else if (k === "Home") { e.preventDefault(); go(0); }
    else if (k === "End") { e.preventDefault(); go(count - 1); }
    else if (/^[0-9]$/.test(k)) { digits += k; clearTimeout(digitTimer); digitTimer = setTimeout(() => (digits = ""), 1500); }
    else if (k === "Enter" && digits) {
      if (document.activeElement && document.activeElement.classList.contains("chart-img")) return;
      go(parseInt(digits, 10) - 1); digits = "";
    }
    else if (k === "n" || k === "N") toggleNotes();
    else if (k === "f" || k === "F") { if (!document.fullscreenElement) document.documentElement.requestFullscreen?.(); else document.exitFullscreen?.(); }
    else if (k === "p" || k === "P") { location.search = "?print=1"; }
    else if (k === "Escape" && notesSheet.classList.contains("is-open")) toggleNotes();
  });

  /* ---------------------------------------------------------------- drag / flick / click */
  let drag = null;
  stage.addEventListener("pointerdown", (e) => {
    if (e.button !== 0 || e.target.closest("a, button, .chart-img, .hud, input, textarea")) return;
    drag = { id: e.pointerId, x0: e.clientX, y0: e.clientY, startX: track.value, startIndex: index, samples: [{ x: e.clientX, t: e.timeStamp }], active: false };
  });
  stage.addEventListener("pointermove", (e) => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x0, dy = e.clientY - drag.y0;
    if (!drag.active) {
      if (Math.abs(dx) < 10 || Math.abs(dx) < Math.abs(dy)) return;          // 10 px hysteresis, horizontal intent
      drag.active = true;
      stage.setPointerCapture(e.pointerId);
      track.stop();
      drag.startX = track.value; drag.x0 = e.clientX;                        // grab from the live position
      window.getSelection()?.removeAllRanges();
    }
    let x = drag.startX + (e.clientX - drag.x0);
    const min = -(count - 1) * innerWidth, max = 0;
    if (x > max) x = max + rubberband(x - max, innerWidth);
    if (x < min) x = min - rubberband(min - x, innerWidth);
    track.jump(x);
    drag.samples.push({ x: e.clientX, t: e.timeStamp });
    if (drag.samples.length > 10) drag.samples.shift();
  });
  function endDrag(e) {
    if (!drag || e.pointerId !== drag.id) return;
    const d = drag; drag = null;
    if (!d.active) {
      const moved = Math.hypot(e.clientX - d.x0, e.clientY - d.y0);
      const selecting = String(window.getSelection() || "").length > 0;
      if (e.type === "pointerup" && moved < 10 && !selecting) go(e.clientX > innerWidth / 2 ? index + 1 : index - 1);
      return;
    }
    const v = releaseVelocity(d.samples);
    const projected = -(track.value + project(v)) / innerWidth;               // where the flick would rest
    const target = Math.max(d.startIndex - 1, Math.min(d.startIndex + 1, Math.round(projected)));
    go(target, { velocity: v, dampingRatio: Math.abs(v) >= 600 ? 0.86 : 1 });   // hand off velocity
  }
  stage.addEventListener("pointerup", endDrag);
  stage.addEventListener("pointercancel", endDrag);

  /* ---------------------------------------------------------------- chart zoom */
  document.querySelectorAll(".chart-img").forEach((img) => {
    img.addEventListener("click", (e) => { e.stopPropagation(); window.DD.lightbox.open(img); });
    img.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); e.stopPropagation(); window.DD.lightbox.open(img); } });
  });

  /* ---------------------------------------------------------------- speaker notes */
  function fillNotes() {
    const n = slides[index].querySelector(".notes");
    notesSheet.querySelector("p").textContent = n ? n.textContent.trim() : "No notes for this slide.";
  }
  function toggleNotes() {
    const open = !notesSheet.classList.contains("is-open");
    if (open) fillNotes();
    notesSheet.classList.toggle("is-open", open);
  }

  /* ---------------------------------------------------------------- start */
  const fromHash = parseInt((location.hash || "").slice(1), 10);
  index = Number.isFinite(fromHash) ? Math.max(0, Math.min(count - 1, fromHash - 1)) : 0;
  layout();
  go(index);
  addEventListener("resize", layout);
  addEventListener("hashchange", () => {
    const n = parseInt(location.hash.slice(1), 10);
    if (Number.isFinite(n) && n - 1 !== index) go(n - 1);
  });
  wake();
})();
