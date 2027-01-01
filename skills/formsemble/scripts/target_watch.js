// In DevTools, select a persistent control, run this snippet, then call
// await watchTarget($0, 5000) and perform the interaction under review.
// For target-only animation timings pass { motion: true } as a third argument.
// To track keyboard focus within the control, add { focus: true }.
// Use { ariaHidden: true } to also check its markup while it has focus.
function watchTarget(element, durationMs = 5000, options = {}) {
  function connected() {
    let root = element.getRootNode();
    while (root instanceof ShadowRoot && root.mode === "open" && root.elementFromPoint) {
      root = root.host.getRootNode();
    }
    return root === document;
  }

  function hits(x, y) {
    // Start at the document so an overlay outside the component still wins.
    let hit = document.elementFromPoint(x, y);
    if (element.contains(hit)) return true;
    const seen = new Set();
    while (hit?.shadowRoot?.elementFromPoint && !seen.has(hit)) {
      seen.add(hit);
      const inner = hit.shadowRoot.elementFromPoint(x, y);
      if (!inner) break;
      hit = inner;
    }
    // A projected label reaches its button through the slot.
    while (hit) {
      if (hit === element) return true;
      hit = hit instanceof ShadowRoot ? hit.host : hit.assignedSlot || hit.parentNode;
    }
    return false;
  }

  function parentOf(node) {
    return node.assignedSlot || node.parentElement || node.getRootNode().host;
  }

  // Keep references only in memory while sampling. Scroll offsets are CSS pixels.
  function scrollParents() {
    const parents = [];
    let node = element;
    while (node) {
      node = parentOf(node);
      if (node && node !== document.scrollingElement) parents.push(node);
    }
    return parents;
  }

  function scrollSnapshot() {
    const parents = scrollParents();
    return {
      parents, x: window.scrollX, y: window.scrollY,
      innerX: parents.reduce((sum, parent) => sum + parent.scrollLeft, 0),
      innerY: parents.reduce((sum, parent) => sum + parent.scrollTop, 0),
    };
  }

  if (!(element instanceof Element) || !connected()) {
    throw new TypeError("Select a connected element in this document or a supported open shadow tree.");
  }
  if (!Number.isFinite(durationMs) || durationMs < 100 || durationMs > 30000) {
    throw new RangeError("Choose a duration from 100 to 30000 ms.");
  }

  // Check the selected control and its ancestors, including slots in open roots.
  // Attribute evidence alone cannot establish what a screen reader announces.
  function hasHiddenMarkup() {
    for (let node = element; node; node = parentOf(node)) {
      if (node.getAttribute("aria-hidden")?.toLowerCase() === "true") return true;
    }
    return false;
  }

  // Never move focus or collect the identity of the element that received it.
  const ariaHidden = options?.ariaHidden === true ? { observed: null, end: null } : null;
  const focus = options?.focus === true || ariaHidden ? {
    status: "ok", startWithin: null, endWithin: null, departures: 0, returns: 0,
  } : null;
  function sampleFocus() {
    if (focus.status !== "ok") return;
    try {
      if (!document.hasFocus()) {
        focus.status = "incomplete";
        return;
      }
      const within = element.matches(":focus-within");
      if (focus.startWithin === null) focus.startWithin = within;
      if (focus.endWithin === true && !within) focus.departures++;
      if (focus.endWithin === false && within && focus.departures > focus.returns) focus.returns++;
      focus.endWithin = within;
      if (ariaHidden) {
        ariaHidden.end = within ? hasHiddenMarkup() : null;
        if (within && !ariaHidden.observed) ariaHidden.observed = ariaHidden.end;
      }
    } catch {
      focus.status = "incomplete";
    }
  }

  // Keep the ordinary geometry probe free of animation queries. Capture each
  // animation object once, including effects already present on the first frame.
  const motion = options?.motion === true ? {
    status: typeof element.getAnimations === "function" ? "ok" : "unsupported",
    reducedMotion: matchMedia("(prefers-reduced-motion: reduce)").matches,
    effects: [], truncated: false,
  } : null;
  const seenEffects = motion && new WeakSet();
  const msOrNull = value => Number.isFinite(value) ? value : null;
  function easing(value) {
    // Timing curves only. Never retain keyframe properties or animation names.
    return typeof value === "string" && value.length <= 160 &&
      /^(?:linear|ease(?:-in-out|-in|-out)?|step-(?:start|end)|(?:cubic-bezier|linear)\([-+.,%0-9 eE]+\)|steps\(\d+(?:, (?:jump-)?(?:start|end|both|none))?\))$/.test(value)
      ? value : null;
  }
  function sampleEffects(ms) {
    if (motion.status !== "ok" || motion.truncated) return;
    try {
      for (const animation of element.getAnimations()) {
        if (seenEffects.has(animation)) continue;
        const effect = animation.effect;
        if (!effect || effect.target !== element || effect.pseudoElement) continue;
        if (motion.effects.length >= 24) {
          motion.truncated = true;
          return;
        }
        const timing = effect.getTiming();
        // A CSS animation can have linear effect timing and eased segments.
        const frames = effect.getKeyframes();
        const segments = Math.max(0, frames.length - 1);
        const curves = frames.slice(0, Math.min(8, segments)).map(frame => easing(frame.easing));
        const kind = typeof CSSTransition !== "undefined" && animation instanceof CSSTransition
          ? "transition" : typeof CSSAnimation !== "undefined" && animation instanceof CSSAnimation
          ? "animation" : "web";
        motion.effects.push({
          kind, firstSeenMs: ms, playState: animation.playState, durationMs: msOrNull(timing.duration),
          delayMs: msOrNull(timing.delay), easing: easing(timing.easing),
          segmentEasings: curves, moreSegments: segments > 8,
        });
        seenEffects.add(animation);
      }
    } catch {
      motion.status = "incomplete";
    }
  }

  return new Promise(resolve => {
    const start = performance.now();
    const changes = [];
    let origin;
    let peakMovement = null;
    let peakResize = null;
    let layoutShifts = null;
    let observer;
    function record(entries) {
      for (const entry of entries) {
        if (entry.startTime < start || entry.startTime >= start + durationMs) continue;
        layoutShifts.push({
          ms: entry.startTime - start, value: entry.value,
          hadRecentInput: entry.hadRecentInput ?? null,
          targetListed: entry.sources?.some(source => source.node === element) ?? null,
        });
      }
    }
    if (globalThis.PerformanceObserver?.supportedEntryTypes?.includes("layout-shift")) {
      try {
        observer = new PerformanceObserver(list => record(list.getEntries()));
        observer.observe({ type: "layout-shift" });
        layoutShifts = [];
      } catch {
        observer?.disconnect();
        observer = null;
      }
    }
    let samples = 0;
    let frame;
    const timer = setTimeout(() => finish(samples > 1 ? "ok" : "incomplete"), durationMs);

    function finish(status) {
      clearTimeout(timer);
      cancelAnimationFrame(frame);
      document.removeEventListener("visibilitychange", interrupted);
      if (observer) {
        record(observer.takeRecords());
        observer.disconnect();
      }
      const result = { status, samples, elapsedMs: performance.now() - start, changes, peakMovement, peakResize, layoutShifts };
      if (focus) {
        if (status === "ok" && !document.hidden && connected()) sampleFocus();
        else focus.status = "incomplete";
        if (focus.status !== "ok") focus.endWithin = null;
        if (ariaHidden) {
          if (focus.status !== "ok") ariaHidden.end = null;
          focus.ariaHidden = ariaHidden;
        }
        result.focus = focus;
      }
      if (motion) {
        if (status !== "ok" && motion.status === "ok") motion.status = "incomplete";
        result.motion = motion;
      }
      resolve(result);
    }

    function interrupted() {
      finish("interrupted");
    }

    function sample() {
      if (document.hidden) return interrupted();
      if (!connected()) return finish("detached");
      // Follow the control as the layout reflows. Record no text or page identifiers.
      const { x, y, width, height } = element.getBoundingClientRect();
      const cx = x + width / 2;
      const cy = y + height / 2;
      let state;
      if (!width || !height) state = "empty";
      else if (cx < 0 || cy < 0 || cx >= innerWidth || cy >= innerHeight) state = "outside";
      else state = hits(cx, cy) ? "hit" : "blocked";
      // A moving control can own its new center throughout a jump.
      const ms = performance.now() - start;
      if (focus) sampleFocus();
      if (motion) sampleEffects(ms);
      if (!samples && state === "hit") origin = { cx, cy, width, height, scroll: scrollSnapshot() };
      if (origin && state !== "empty") {
        const dx = cx - origin.cx;
        const dy = cy - origin.cy;
        const dw = width - origin.width;
        const dh = height - origin.height;
        // A centered control can shrink without its center moving at all.
        if (Math.hypot(dw, dh) > (peakResize ? Math.hypot(peakResize.dw, peakResize.dh) : 0)) {
          peakResize = { dw, dh, ms };
        }
        if (!peakMovement || Math.hypot(dx, dy) > Math.hypot(peakMovement.dx, peakMovement.dy)) {
          const first = origin.scroll;
          const now = scrollSnapshot();
          const sameParents = first.parents.length === now.parents.length &&
            first.parents.every((parent, i) => parent === now.parents[i]);
          peakMovement = {
            dx, dy, dw, dh, ms, originalHit: hits(origin.cx, origin.cy),
            windowScroll: { dx: now.x - first.x, dy: now.y - first.y },
            ancestorScroll: sameParents ? { dx: now.innerX - first.innerX, dy: now.innerY - first.innerY } : null,
          };
        }
      }
      samples++;
      if (changes[changes.length - 1]?.state !== state) {
        changes.push({ state, ms });
      }
      frame = requestAnimationFrame(sample);
    }

    document.addEventListener("visibilitychange", interrupted);
    sample();
  });
}
