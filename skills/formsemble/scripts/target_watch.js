// In DevTools, select a persistent control, run this snippet, then call
// await watchTarget($0, 5000) and perform the interaction under review.
function watchTarget(element, durationMs = 5000) {
  if (!(element instanceof Element) || element.getRootNode() !== document) {
    throw new TypeError("Select one connected element in the current document.");
  }
  if (!Number.isFinite(durationMs) || durationMs < 100 || durationMs > 30000) {
    throw new RangeError("Choose a duration from 100 to 30000 ms.");
  }

  return new Promise(resolve => {
    const start = performance.now();
    const changes = [];
    let samples = 0;
    let frame;
    const timer = setTimeout(() => finish(samples > 1 ? "ok" : "incomplete"), durationMs);

    function finish(status) {
      clearTimeout(timer);
      cancelAnimationFrame(frame);
      document.removeEventListener("visibilitychange", interrupted);
      resolve({ status, samples, elapsedMs: performance.now() - start, changes });
    }

    function interrupted() {
      finish("interrupted");
    }

    function sample() {
      if (document.hidden) return interrupted();
      if (element.getRootNode() !== document) return finish("detached");
      // Follow the control as the layout reflows. Record no text or page identifiers.
      const { x, y, width, height } = element.getBoundingClientRect();
      const cx = x + width / 2;
      const cy = y + height / 2;
      let state;
      if (!width || !height) state = "empty";
      else if (cx < 0 || cy < 0 || cx >= innerWidth || cy >= innerHeight) state = "outside";
      else state = element.contains(document.elementFromPoint(cx, cy)) ? "hit" : "blocked";
      samples++;
      if (changes[changes.length - 1]?.state !== state) {
        changes.push({ state, ms: performance.now() - start });
      }
      frame = requestAnimationFrame(sample);
    }

    document.addEventListener("visibilitychange", interrupted);
    sample();
  });
}
