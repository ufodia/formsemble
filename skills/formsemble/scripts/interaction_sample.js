// Run as a DevTools snippet on the page under test, then perform one action.
// No text, keys, selectors or network requests are recorded.
(async function sampleInteraction() {
  const durationMs = 8000;
  const thresholdMs = 16;
  const supported = globalThis.PerformanceObserver?.supportedEntryTypes?.includes("event")
    && globalThis.PerformanceEventTiming
    && "interactionId" in PerformanceEventTiming.prototype;
  if (!supported || document.hidden) {
    const result = { status: supported ? "hidden" : "unsupported", interactions: null };
    console.info("Interaction sample", result);
    return result;
  }

  const start = performance.now();
  const groups = new Map();
  let interrupted = false;
  function visibilityChanged() {
    if (document.hidden) interrupted = true;
  }

  function capture(entries) {
    for (const entry of entries) {
      if (!entry.interactionId || entry.startTime < start || entry.startTime >= start + durationMs) continue;
      if (!groups.has(entry.interactionId)) groups.set(entry.interactionId, []);
      // Event durations are rounded. The residual is only an estimate.
      const inputDelay = entry.processingStart - entry.startTime;
      const processing = entry.processingEnd - entry.processingStart;
      groups.get(entry.interactionId).push({
        event: entry.name,
        startMs: Math.round(entry.startTime - start),
        durationMs: entry.duration,
        inputDelayMs: Math.round(inputDelay),
        processingMs: Math.round(processing),
        presentationEstimateMs: Math.max(0, Math.round(entry.duration - inputDelay - processing)),
      });
    }
  }

  const observer = new PerformanceObserver(list => capture(list.getEntries()));
  document.addEventListener("visibilitychange", visibilityChanged);
  try {
    observer.observe({ type: "event", durationThreshold: thresholdMs });
    console.info("Perform one action now. Collection lasts eight seconds.");
    await new Promise(resolve => setTimeout(resolve, durationMs));
    capture(observer.takeRecords());
  } finally {
    observer.disconnect();
    document.removeEventListener("visibilitychange", visibilityChanged);
  }

  // One paint can follow several events. A slow click handler can sit inside
  // the apparent paint delay of an earlier pointerdown.
  const interactions = [...groups.values()].map(events => ({
    durationMs: Math.max(...events.map(event => event.durationMs)),
    events: events.sort((a, b) => a.startMs - b.startMs),
  }));
  interactions.sort((a, b) => b.durationMs - a.durationMs);
  const result = {
    status: interrupted ? "interrupted" : interactions.length ? "observed" : "no-qualifying-events",
    durationMs,
    thresholdMs,
    interactions,
  };
  console.info("Interaction sample", result);
  return result;
})();
