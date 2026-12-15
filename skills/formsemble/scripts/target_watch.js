// In DevTools, select a persistent control, run this snippet, then call
// await watchTarget($0, 5000) and perform the interaction under review.
function watchTarget(element, durationMs = 5000) {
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

  // Keep references only in memory while sampling. Scroll offsets are CSS pixels.
  function scrollParents() {
    const parents = [];
    let node = element;
    while (node) {
      node = node.assignedSlot || node.parentElement || node.getRootNode().host;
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
      resolve({ status, samples, elapsedMs: performance.now() - start, changes, peakMovement, peakResize, layoutShifts });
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
