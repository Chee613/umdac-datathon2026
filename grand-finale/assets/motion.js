/* shared/motion.js: springs, momentum projection, rubber-banding and a FLIP chart zoom.
   Classic script (works from file://); exposes window.DD.motion and window.DD.lightbox.
   Follows the apple-design skill: every animation starts from the current on-screen value,
   carries velocity, and can be grabbed or reversed at any moment. */
(function () {
  "use strict";
  const DD = (window.DD = window.DD || {});
  const prefersReduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Spring in Apple's terms: dampingRatio (1 = critically damped, no overshoot) and response
     (seconds; not a duration). k = (2π / response)², c = 4π · ζ / response for unit mass.
     `to()` retargets from the CURRENT value and velocity, so it is always interruptible. */
  function createSpring({ value = 0, dampingRatio = 1, response = 0.38, onUpdate, onRest, restDelta = 0.1, restSpeed = 1 } = {}) {
    let x = value, v = 0, target = value, zeta = dampingRatio, resp = response, raf = 0, last = 0;
    function frame(t) {
      const dt = Math.min(0.032, Math.max(0.001, (t - last) / 1000));
      last = t;
      const k = Math.pow((2 * Math.PI) / resp, 2);
      const c = (4 * Math.PI * zeta) / resp;
      v += (-k * (x - target) - c * v) * dt;      // semi-implicit Euler: stable at display rate
      x += v * dt;
      if (Math.abs(v) < restSpeed && Math.abs(x - target) < restDelta) {
        x = target; v = 0; raf = 0;
        if (onUpdate) onUpdate(x, v);
        if (onRest) onRest(x);
        return;
      }
      if (onUpdate) onUpdate(x, v);
      raf = requestAnimationFrame(frame);
    }
    return {
      get value() { return x; },
      get velocity() { return v; },
      get target() { return target; },
      to(next, opts = {}) {
        target = next;
        if (opts.velocity !== undefined) v = opts.velocity;     // velocity hand-off (units / s)
        if (opts.dampingRatio) zeta = opts.dampingRatio;
        if (opts.response) resp = opts.response;
        if (prefersReduced()) {
          cancelAnimationFrame(raf); raf = 0; x = target; v = 0;
          if (onUpdate) onUpdate(x, 0);
          if (onRest) onRest(x);
          return;
        }
        if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); }
      },
      jump(next) {                                               // 1:1 tracking during a drag
        cancelAnimationFrame(raf); raf = 0; x = target = next; v = 0;
        if (onUpdate) onUpdate(x, 0);
      },
      stop() { cancelAnimationFrame(raf); raf = 0; v = 0; }
    };
  }

  /* Apple's momentum projection (Designing Fluid Interfaces): where a flick comes to rest. */
  const project = (velocity, decelerationRate = 0.998) =>
    ((velocity / 1000) * decelerationRate) / (1 - decelerationRate);

  /* Progressive resistance past a boundary: things slow before they stop. */
  const rubberband = (overshoot, dimension, constant = 0.55) =>
    (overshoot * dimension * constant) / (dimension + constant * Math.abs(overshoot));

  /* Release velocity (px/s) from the last ~100 ms of pointer samples [{x, t}]. */
  function releaseVelocity(samples) {
    if (!samples.length) return 0;
    const now = samples[samples.length - 1];
    const old = samples.find((s) => now.t - s.t <= 100) || samples[0];
    const dt = (now.t - old.t) / 1000;
    return dt > 0 ? (now.x - old.x) / dt : 0;
  }

  DD.motion = { createSpring, project, rubberband, releaseVelocity, prefersReduced };

  /* ------------------------------------------------------------------ chart zoom (FLIP)
     The enlarged chart grows out of the chart that was clicked and returns to it along the
     same path. One critically damped progress spring drives position, scale and the scrim,
     so a click mid-flight simply reverses from the current on-screen state. */
  function createLightbox() {
    let layer, scrim, img, source = null, from = null, to = null, state = "closed", lastFocus = null;

    function ensure() {
      if (layer) return;
      layer = document.createElement("div");
      layer.className = "zoom-layer";
      layer.setAttribute("role", "dialog");
      layer.setAttribute("aria-modal", "true");
      layer.setAttribute("aria-label", "Enlarged chart");
      layer.tabIndex = -1;
      scrim = document.createElement("div");
      scrim.className = "zoom-scrim";
      img = document.createElement("img");
      img.className = "zoom-img";
      const hint = document.createElement("p");
      hint.className = "zoom-hint";
      hint.textContent = "Click or press Esc to close";
      layer.append(scrim, img, hint);
      document.body.appendChild(layer);
      layer.addEventListener("pointerdown", (e) => { e.preventDefault(); close(); });
    }

    const progress = createSpring({
      value: 0, dampingRatio: 1, response: 0.32, restDelta: 0.001, restSpeed: 0.01,
      onUpdate: apply,
      onRest: (p) => { if (p === 0) finish(); }
    });

    function rectOf(el) {
      const r = el.getBoundingClientRect();
      return { x: r.left, y: r.top, w: r.width, h: r.height };
    }
    function fit(ar) {
      let w = window.innerWidth * 0.9, h = w / ar;
      if (h > window.innerHeight * 0.86) { h = window.innerHeight * 0.86; w = h * ar; }
      return { x: (window.innerWidth - w) / 2, y: (window.innerHeight - h) / 2, w, h };
    }
    function apply(p) {
      if (!from || !to) return;
      const q = Math.max(-0.05, Math.min(1.05, p));
      const x = from.x + (to.x - from.x) * q;
      const y = from.y + (to.y - from.y) * q;
      const w = from.w + (to.w - from.w) * q;
      img.style.transform = `translate3d(${x - to.x}px, ${y - to.y}px, 0) scale(${w / to.w})`;
      scrim.style.opacity = String(Math.max(0, Math.min(1, q)));
    }
    function open(el) {
      ensure();
      if (state === "open" && source === el) return;
      lastFocus = document.activeElement;
      source = el;
      img.src = el.currentSrc || el.src;
      img.alt = el.alt || "";
      const ar = (el.naturalWidth || el.width) / (el.naturalHeight || el.height || 1);
      to = fit(ar);
      from = rectOf(el);
      Object.assign(img.style, { left: to.x + "px", top: to.y + "px", width: to.w + "px", height: to.h + "px" });
      layer.classList.add("is-open");
      el.classList.add("is-zoom-source");
      state = "open";
      layer.focus({ preventScroll: true });
      if (prefersReduced()) { progress.jump(1); return; }
      progress.to(1);
    }
    function close() {
      if (state !== "open") return;
      state = "closing";
      if (source) from = rectOf(source);     // go back to wherever the source is now
      if (prefersReduced()) { progress.jump(0); finish(); return; }
      progress.to(0);
    }
    function finish() {
      if (state === "open") return;
      layer.classList.remove("is-open");
      if (source) source.classList.remove("is-zoom-source");
      state = "closed";
      if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
    }
    return { open, close, get isOpen() { return state === "open"; } };
  }

  DD.lightbox = createLightbox();
})();
