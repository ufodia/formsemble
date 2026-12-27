#!/usr/bin/env python3
"""Collect repeatable lab measurements in an actual local Chromium browser."""

import argparse
import hashlib
import json
import platform
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urldefrag, urlsplit


PROFILES = {
    "desktop": {"width": 1440, "height": 900, "device_scale_factor": 1, "is_mobile": False},
    "mobile": {"width": 390, "height": 844, "device_scale_factor": 2, "is_mobile": True},
}
SLOW_4G = {"preset": "slow-4g", "latency_ms": 150, "download_kbps": 1600, "upload_kbps": 750}
SCORED_METRICS = {
    "lcp_ms": {"weight": 45, "good": 2500, "poor": 4000},
    "cls": {"weight": 30, "good": 0.10, "poor": 0.25},
    "blocking_ms": {"weight": 25, "good": 200, "poor": 600},
}
METRICS = ("lcp_ms", "cls", "blocking_ms", "fcp_ms")
AUDIT_REPORT_NAME = "browser-audit.json"
SCORECARD_NAME = "scorecard.json"
SCORE_MODEL = {
    "id": "formsemble-browser-lab-v1",
    "metrics": SCORED_METRICS,
    "rule": (
        "Each component is 100 at or below good, 0 at or above poor, and linear between. "
        "Round the weighted mean to a whole number. Require every scored metric in every requested run "
        "and a consistent final URL within each profile."
    ),
    "scope": (
        "Local Chromium lab performance. LCP and CLS are scoped to the navigation observation window. "
        "Blocking time is a post-FCP long-task proxy. The score is independent of design judging."
    ),
}
COLLECTOR = """
(() => {
  if (self !== top) return;
  let lcp = null;
  let cls = null;
  let firstShift = -Infinity;
  let lastShift = -Infinity;
  let windowScore = 0;
  let blocking = null;
  let motionResult;
  const tasks = [];
  const observers = [];
  const supported = self.PerformanceObserver?.supportedEntryTypes ?? [];

  function observe(type, record) {
    if (!supported.includes(type)) return false;
    const observer = new PerformanceObserver(list => list.getEntries().forEach(record));
    observer.observe({type, buffered: true});
    observers.push({observer, record});
    return true;
  }

  observe('largest-contentful-paint', entry => {
    lcp = entry.startTime;
  });
  if (observe('layout-shift', entry => {
    if (entry.hadRecentInput) return;
    if (entry.startTime - lastShift >= 1000 || entry.startTime - firstShift >= 5000) {
      firstShift = entry.startTime;
      windowScore = 0;
    }
    lastShift = entry.startTime;
    windowScore += entry.value;
    cls = Math.max(cls, windowScore);
  })) cls = 0;
  const supportsLongTasks = observe('longtask', entry => tasks.push(entry));

  function snapshot() {
    observers.forEach(({observer, record}) => observer.takeRecords().forEach(record));
    const cutoff = performance.now();
    const fcp = performance.getEntriesByName('first-contentful-paint', 'paint')[0]?.startTime ?? null;
    if (supportsLongTasks && fcp !== null) {
      blocking = 0;
      for (const task of tasks) {
        const start = Math.max(task.startTime + 50, fcp);
        const end = Math.min(task.startTime + task.duration, cutoff);
        blocking += Math.max(0, end - start);
      }
    }
    const nav = performance.getEntriesByType('navigation')[0];
    return {
      lcp_ms: lcp, cls, blocking_ms: blocking, fcp_ms: fcp,
      observed_until_ms: cutoff,
      dom_content_loaded_ms: nav?.domContentLoadedEventEnd || null,
      load_event_ms: nav?.loadEventEnd || null,
      viewport: {width: innerWidth, height: innerHeight, device_pixel_ratio: devicePixelRatio}
    };
  }

  function imageState(image) {
    if (!image.complete) return 'pending';
    if (image.naturalWidth && image.naturalHeight) return 'loaded';
    const picture = image.parentElement;
    const hasCandidate = image.currentSrc || image.getAttribute('src')?.trim() ||
      image.srcset.trim() || (picture?.localName === 'picture' &&
        Array.from(picture.querySelectorAll('source')).some(source => source.srcset.trim()));
    return hasCandidate ? 'no_size' : 'no_source';
  }

  // Observe the existing viewport after the metric cutoff. Scrolling or changing
  // loading attributes would exercise a different page from the one being rated.
  async function viewportImages(budget) {
    const images = Array.from(document.images);
    const result = {status: 'ok', loaded: 0, pending: 0, no_size: 0, no_source: 0, examples: []};
    if (!images.length) return result;
    const unavailable = {status: 'unavailable'};
    let observer, timer;
    try {
      const entries = await new Promise(resolve => {
        observer = new IntersectionObserver(resolve);
        timer = setTimeout(() => resolve(null), budget);
        for (const image of images) observer.observe(image);
      });
      if (!entries || entries.length !== images.length) return unavailable;
      for (const {target, intersectionRect: rect} of entries) {
        if (!target.isConnected || !rect.width || !rect.height ||
            !target.checkVisibility({checkOpacity: true, checkVisibilityCSS: true,
                                     contentVisibilityAuto: true})) continue;
        const state = imageState(target);
        result[state]++;
        if (state !== 'loaded' && result.examples.length < 8) {
          result.examples.push({position: images.indexOf(target) + 1, state});
        }
      }
      return result;
    } catch {
      return unavailable;
    } finally {
      clearTimeout(timer);
      observer?.disconnect();
    }
  }

  async function pageEvidence(budget = 1500) {
    const images = await viewportImages(budget);
    const root = document.documentElement;
    return {
      title: document.title.slice(0, 300),
      document_language: root.lang.slice(0, 80) || null,
      main_landmarks: document.querySelectorAll('main, [role="main"]').length,
      primary_headings: document.querySelectorAll('h1, [role="heading"][aria-level="1"]').length,
      horizontal_overflow_px: Math.max(0, root.scrollWidth - root.clientWidth),
      viewport_images: images,
      reduced_motion: matchMedia('(prefers-reduced-motion: reduce)').matches
    };
  }

  function sampleMotion({selector, duration}) {
    if (motionResult !== undefined) return motionResult;
    if (document.visibilityState !== 'visible') return {status: 'not_visible'};
    let elements;
    try { elements = document.querySelectorAll(selector); }
    catch { return {status: 'invalid_selector'}; }
    if (elements.length !== 1) return {status: elements.length ? 'ambiguous' : 'missing'};
    const target = elements[0];
    const rect = target.getBoundingClientRect();
    const style = getComputedStyle(target);
    if (!rect.width || !rect.height || rect.bottom <= 0 || rect.top >= innerHeight ||
        rect.right <= 0 || rect.left >= innerWidth || style.visibility !== 'visible') {
      return {status: 'not_visible'};
    }

    motionResult = null;
    let frame;
    let previous;
    const intervals = [];
    const started = performance.now();
    function collect(now) {
      if (previous !== undefined) intervals.push(now - previous);
      previous = now;
      if (now - started < duration) frame = requestAnimationFrame(collect);
    }
    frame = requestAnimationFrame(collect);
    setTimeout(() => {
      cancelAnimationFrame(frame);
      const renderState = target.getAttribute('data-webgl-state')?.slice(0, 80) ?? null;
      if (!intervals.length || !target.isConnected || document.visibilityState !== 'visible') {
        motionResult = {status: 'unavailable', render_state: renderState};
        return;
      }
      const total = intervals.reduce((sum, interval) => sum + interval, 0);
      const sorted = intervals.sort((left, right) => left - right);
      motionResult = {
        status: 'ok', render_state: renderState, frame_intervals: sorted.length,
        sampled_elapsed_ms: performance.now() - started,
        fps: total > 0 ? 1000 * sorted.length / total : null,
        p95_frame_ms: sorted[Math.ceil(sorted.length * 0.95) - 1]
      };
    }, duration);
    return null;
  }

  Object.defineProperty(self, '__formsembleBrowserAuditV1', {
    value: Object.freeze({snapshot, pageEvidence, sampleMotion})
  });
})()
"""


def ranged_number(minimum, maximum, cast=int):
    def check(value):
        try:
            value = cast(value)
        except ValueError as error:
            raise argparse.ArgumentTypeError("expected a number") from error
        if not minimum <= value <= maximum:
            raise argparse.ArgumentTypeError(f"expected a value from {minimum} to {maximum}")
        return value
    return check


def page_url(value):
    try:
        parts = urlsplit(value)
        if (parts.scheme in ("http", "https") and parts.hostname
                and parts.username is None and not any(char.isspace() for char in value)):
            return value
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("provide a complete HTTP(S) page URL without credentials")


def args_for_run(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", type=page_url, help="authorized public or local HTTP(S) page")
    parser.add_argument("--output", type=Path, help="JSON path (standard output by default)")
    parser.add_argument("--screenshots", type=Path, help="directory for viewport PNG captures")
    parser.add_argument("--scorecard", type=Path, metavar="NEW_DIRECTORY",
                        help="write raw browser data, screenshots, and a lab scorecard into a new directory")
    parser.add_argument("--channel", choices=("chrome", "msedge", "chromium"), default="chromium")
    parser.add_argument("--profile", choices=("desktop", "mobile", "both"), default="both")
    parser.add_argument("--runs", type=ranged_number(1, 5), default=3, help="fresh contexts per profile")
    parser.add_argument("--timeout-ms", type=ranged_number(1000, 30000), default=15000,
                        help="timeout for each navigation")
    parser.add_argument("--settle-ms", type=ranged_number(0, 5000), default=1200,
                        help="observation time after DOMContentLoaded")
    parser.add_argument("--mobile-cpu-rate", type=ranged_number(1, 8, float), default=1,
                        help="optional Chrome DevTools CPU slowdown for the mobile profile")
    parser.add_argument("--mobile-network", choices=("unshaped", "slow-4g"), default="unshaped",
                        help="optional 150ms / 1600kbps down / 750kbps up mobile network profile")
    parser.add_argument("--reduced-motion", choices=("reduce", "no-preference"), default="no-preference")
    parser.add_argument("--motion-target", help="CSS selector for one visible element on the page")
    parser.add_argument("--expect-visible", metavar="CSS",
                        help="require one visible, pointer-reachable page marker before scoring")
    parser.add_argument("--motion-ms", type=ranged_number(250, 3000), default=1000,
                        help="duration of the optional requestAnimationFrame sample")
    parser.add_argument("--hover-pair", nargs=2, metavar=("TRIGGER", "NEIGHBOR"),
                        help="desktop CSS selectors for a hover trigger and a neighboring control")
    parser.add_argument("--hover-ms", type=ranged_number(50, 3000), default=350,
                        help="delay in ms after pointer entry and exit for --hover-pair")
    args = parser.parse_args(argv)
    if args.expect_visible is not None and not args.expect_visible.strip():
        parser.error("--expect-visible needs a nonempty CSS selector")
    if args.hover_pair and (args.profile == "mobile" or not all(s.strip() for s in args.hover_pair)):
        parser.error("--hover-pair needs two CSS selectors and a desktop profile")
    if args.scorecard and (args.output or args.screenshots):
        parser.error("--scorecard already writes the report and screenshots")
    return args


def summarize(samples, *, include_ranges=False):
    values = {name: [] for name in (*METRICS, "motion_fps", "motion_p95_frame_ms")}
    final_urls = []
    for sample in samples:
        if sample["outcome"] != "ok":
            continue
        final_url = sample.get("final_url")
        if final_url and final_url not in final_urls:
            final_urls.append(final_url)
        motion = sample.get("motion") or {}
        observed = {**sample["metrics"], "motion_fps": motion.get("fps"),
                    "motion_p95_frame_ms": motion.get("p95_frame_ms")}
        for name, collected in values.items():
            if observed.get(name) is not None:
                collected.append(observed[name])
    medians = {
        name: round(statistics.median(collected), 5 if name == "cls" else 3) if collected else None
        for name, collected in values.items()
    }
    counts = {name: len(collected) for name, collected in values.items()}

    components = {}
    for metric, scale in SCORED_METRICS.items():
        if counts[metric] != len(samples) or not samples or len(final_urls) > 1:
            components[metric] = None
            continue
        fraction = (scale["poor"] - medians[metric]) / (scale["poor"] - scale["good"])
        components[metric] = round(100 * max(0, min(1, fraction)), 3)
    score = None
    if all(component is not None for component in components.values()):
        score = round(sum(components[name] * SCORED_METRICS[name]["weight"] for name in components) / 100)
    summary = {"medians": medians, "sample_counts": counts, "final_urls": final_urls,
               "lab_score": score, "score_components": components}
    if include_ranges:
        summary["ranges"] = {
            name: [round(min(collected), 5), round(max(collected), 5)] if collected else None
            for name, collected in values.items()
        }
    return summary


def collect_metric_result(page, args):
    # A driver-side wait keeps a stalled page from holding the evaluator indefinitely.
    return page.wait_for_function(
        "() => self.__formsembleBrowserAuditV1?.snapshot()", timeout=min(args.timeout_ms, 5000),
    ).json_value()


def optional_motion(page, args, browser_error):
    try:
        return page.wait_for_function(
            "options => self.__formsembleBrowserAuditV1?.sampleMotion(options)",
            arg={"selector": args.motion_target, "duration": args.motion_ms},
            polling=50, timeout=args.motion_ms + 3000,
        ).json_value()
    except browser_error as error:
        return {"status": "measurement_error", "error": str(error).splitlines()[0][:400]}


HOVER_READER = """selectors => {
  function unique(selector) {
    const matches = document.querySelectorAll(selector);
    if (matches.length !== 1) throw Error('Each selector must match exactly one control');
    return matches[0];
  }
  const [trigger, neighbor] = selectors.map(unique);
  if (trigger.contains(neighbor) || neighbor.contains(trigger))
    throw Error('Select two separate controls');
  const center = r => [r.x + r.width / 2, r.y + r.height / 2];
  const start = neighbor.getBoundingClientRect();
  const aim = center(start);
  const pointer = center(trigger.getBoundingClientRect());
  const hits = (el, point) => el.contains(document.elementFromPoint(...point));
  if (!hits(trigger, pointer) || !hits(neighbor, aim))
    throw Error('Both centers must be reachable in the initial viewport');
  return () => {
    if (unique(selectors[0]) !== trigger || unique(selectors[1]) !== neighbor)
      throw Error('The selected controls changed during the sample');
    const {x, y, width, height} = neighbor.getBoundingClientRect();
    return {x, y, width, height, dx: x - start.x, dy: y - start.y, hit: hits(neighbor, aim),
            hovered: trigger.matches(':scope:hover'), pointer};
  };
}"""


def optional_hover(page, args, browser_error):
    result = {"status": "measurement_error"}
    try:
        # Keep the original viewport coordinates. A locator would follow the moving target.
        page.mouse.move(-1, -1)
        reader = page.evaluate_handle(HOVER_READER, args.hover_pair)
        for phase in ("before", "during", "after"):
            if phase != "before":
                point = result["before"]["pointer"] if phase == "during" else (-1, -1)
                page.mouse.move(*point)
                page.wait_for_timeout(args.hover_ms)
            state = reader.evaluate("read => read()")
            result[phase] = state
            if state["hovered"] != (phase == "during") or (phase == "before" and not state["hit"]):
                result["error"] = f"Could not establish the {phase} state"
                return result
        result["status"] = "ok"
    except browser_error as error:
        result["error"] = str(error).splitlines()[0][:400]
    return result


def add_diagnostic(errors, text):
    if len(errors) < 12:
        errors.append(str(text)[:500])


def mobile_emulation(context, page, args):
    if args.mobile_cpu_rate == 1 and args.mobile_network == "unshaped":
        return
    cdp = context.new_cdp_session(page)
    if args.mobile_cpu_rate > 1:
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": args.mobile_cpu_rate})
    if args.mobile_network == "slow-4g":
        cdp.send("Network.emulateNetworkConditionsByRule", {"matchedNetworkConditions": [{
            "urlPattern": "",
            "latency": SLOW_4G["latency_ms"],
            "downloadThroughput": SLOW_4G["download_kbps"] * 1000 / 8,
            "uploadThroughput": SLOW_4G["upload_kbps"] * 1000 / 8,
        }]})


def navigation_changed(sample, page, later_documents):
    if not later_documents and urldefrag(page.url).url == urldefrag(sample["final_url"]).url:
        return False
    sample["final_url"] = page.url
    sample["http_status"] = later_documents[-1] if later_documents else None
    sample["outcome"] = "unstable_navigation"
    sample["errors"].append("The page navigated during the evidence collection.")
    return True


CONTENT_CHECK = """selector => {
  let matches;
  try { matches = document.querySelectorAll(selector); }
  catch { return {status: 'invalid_selector'}; }
  if (!matches.length) return {status: 'missing'};
  if (matches.length !== 1) return {status: 'ambiguous'};
  const target = matches[0];
  const box = target.getBoundingClientRect();
  const left = Math.max(box.left, 0), right = Math.min(box.right, innerWidth);
  const top = Math.max(box.top, 0), bottom = Math.min(box.bottom, innerHeight);
  if (left >= right || top >= bottom || getComputedStyle(target).visibility !== 'visible')
    return {status: 'hidden'};
  for (let node = target; node; node = node.parentElement) {
    const style = getComputedStyle(node);
    if (Number(style.opacity) === 0 || style.contentVisibility === 'hidden')
      return {status: 'hidden'};
  }
  const hit = document.elementFromPoint((left + right) / 2, (top + bottom) / 2);
  return {status: target.contains(hit) ? 'ok' : 'covered'};
}"""


def check_content(page, sample, args, browser_error):
    # Take a snapshot without locator retries, scrolling or clicking through a gate.
    try:
        result = page.wait_for_function(
            CONTENT_CHECK, arg=args.expect_visible, timeout=min(args.timeout_ms, 5000),
        ).json_value()
    except browser_error:
        result = {"status": "unavailable"}
    sample["expected_content"] = result
    if result["status"] != "ok":
        sample["outcome"] = "unexpected_content"
        add_diagnostic(sample["errors"], "Expected page marker failed: " + result["status"])


def record_sample(browser, browser_error, args, profile, index, *, reduced_capture=False):
    viewport = PROFILES[profile]
    emulated_viewport = {"width": viewport["width"], "height": viewport["height"]}
    sample = {"run": index, "final_url": None, "http_status": None, "outcome": "navigation_error",
              "metrics": None, "errors": [], "page_errors": []}
    measure_motion = args.motion_target and not reduced_capture
    if measure_motion:
        sample["motion"] = None
    if args.screenshots:
        sample["screenshot"] = None
    if args.scorecard:
        sample["page_evidence"] = None

    with browser.new_context(
        viewport=emulated_viewport, device_scale_factor=viewport["device_scale_factor"],
        is_mobile=viewport["is_mobile"], has_touch=viewport["is_mobile"],
        reduced_motion="reduce" if reduced_capture else args.reduced_motion,
        accept_downloads=False,
    ) as context:
        context.add_init_script(COLLECTOR)
        page = context.new_page()
        page.on("pageerror", lambda error: add_diagnostic(sample["page_errors"], error))
        try:
            if profile == "mobile":
                mobile_emulation(context, page, args)
            response = page.goto(args.url, wait_until="domcontentloaded", timeout=args.timeout_ms)
            sample["final_url"] = page.url
            if not response:
                sample["errors"].append("Navigation returned no HTTP response.")
                return sample
            sample["http_status"] = response.status
            if not response.ok:
                sample["outcome"] = "http_error"
                sample["errors"].append(f"Final HTTP status was {response.status}.")
                return sample
            later_documents = []

            def note_later_document(other_response):
                request = other_response.request
                if request.is_navigation_request() and request.frame == page.main_frame:
                    later_documents.append(other_response.status)

            page.on("response", note_later_document)
            sample["outcome"] = "measurement_error"
            page.wait_for_timeout(args.settle_ms)
            metrics = collect_metric_result(page, args)
            if navigation_changed(sample, page, later_documents):
                return sample
            sample["metrics"] = metrics
            sample["outcome"] = "ok"
        except browser_error as error:
            sample["final_url"] = page.url
            add_diagnostic(sample["errors"], error)
            return sample

        if measure_motion:
            sample["motion"] = optional_motion(page, args, browser_error)
        if args.scorecard:
            try:
                timeout = min(args.timeout_ms, 5000)
                sample["page_evidence"] = page.wait_for_function(
                    "budget => self.__formsembleBrowserAuditV1?.pageEvidence(budget)",
                    arg=min(timeout // 2, 1500), timeout=timeout,
                ).json_value()
            except browser_error as error:
                add_diagnostic(sample["errors"], error)
        if args.expect_visible:
            check_content(page, sample, args, browser_error)
        if args.screenshots:
            label = "reduced" if reduced_capture else f"{index:02}"
            path = args.screenshots / f"formsemble-{profile}-{label}.png"
            try:
                if path.exists():
                    raise FileExistsError(f"Screenshot already exists: {path}")
                png = page.screenshot(timeout=5000)
                with path.open("xb") as file:
                    file.write(png)
                sample["screenshot"] = {"path": str(path.resolve()), "sha256": hashlib.sha256(png).hexdigest()}
            except (browser_error, OSError) as error:
                add_diagnostic(sample["errors"], error)
        if (sample["outcome"] == "ok" and args.hover_pair and profile == "desktop"
                and not navigation_changed(sample, page, later_documents)):
            sample["hover"] = optional_hover(page, args, browser_error)
        if sample["outcome"] == "ok":
            navigation_changed(sample, page, later_documents)
        return sample


def webgl_status(browser, browser_error):
    """Classify browser diagnostics without retaining hardware identifiers."""
    try:
        session = browser.new_browser_cdp_session()
        try:
            gpu = session.send("SystemInfo.getInfo")["gpu"]
            feature = gpu.get("featureStatus", {}).get("webgl", "").lower()
            renderer = gpu.get("auxAttributes", {}).get("glRenderer", "").lower()
        finally:
            session.detach()
    except (browser_error, KeyError, AttributeError, TypeError):
        return "unknown"
    if feature in ("disabled_off", "unavailable_off", "disabled", "unavailable"):
        return "disabled"
    software = ("swiftshader", "llvmpipe", "softpipe", "microsoft basic render driver")
    if "software" in feature or any(marker in renderer for marker in software):
        return "software_reported"
    return "enabled" if feature == "enabled" else "unknown"


def audit(browser_driver, browser_error, args):
    profiles = tuple(PROFILES) if args.profile == "both" else (args.profile,)
    report = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "url": args.url,
        "settings": {
            "runs_per_profile": args.runs, "timeout_ms": args.timeout_ms, "settle_ms": args.settle_ms,
            "reduced_motion": args.reduced_motion, "motion_target": args.motion_target,
            "motion_ms": args.motion_ms if args.motion_target else None,
            "capture_window": "Document navigation through settle interval after DOMContentLoaded.",
            "motion_scope": "Viewport rAF cadence while the selected target is visible.",
        },
        "score_model": SCORE_MODEL,
        "profiles": {},
    }
    if args.hover_pair:
        report["settings"].update(hover_pair=args.hover_pair, hover_ms=args.hover_ms)
    if args.expect_visible:
        report["settings"]["expect_visible"] = args.expect_visible
    with browser_driver.chromium.launch(channel=args.channel) as browser:
        report["browser"] = {
            "engine": "chromium", "channel": args.channel, "version": browser.version,
            "headless": True, "host_os": platform.system(),
        }
        for name in profiles:
            samples = [record_sample(browser, browser_error, args, name, index) for index in range(1, args.runs + 1)]
            report["profiles"][name] = {
                "viewport": PROFILES[name], "cpu_rate": args.mobile_cpu_rate if name == "mobile" else 1,
                "network": SLOW_4G if name == "mobile" and args.mobile_network == "slow-4g" else {"preset": "unshaped"},
                "samples": samples, **summarize(samples, include_ranges=bool(args.scorecard)),
            }
        if args.scorecard and args.reduced_motion != "reduce":
            report["reduced_motion_captures"] = {
                name: record_sample(browser, browser_error, args, name, 1, reduced_capture=True)
                for name in profiles
            }
        if args.motion_target or args.scorecard:
            report["browser"]["webgl_status"] = webgl_status(browser, browser_error)
    return report


def evidence_reference(sample):
    screenshot = sample.get("screenshot")
    return {
        "run": sample["run"], "outcome": sample["outcome"], "final_url": sample["final_url"],
        "screenshot": (
            {"path": f"captures/{Path(screenshot['path']).name}", "sha256": screenshot["sha256"]}
            if screenshot else None
        ),
        "rendered_checks": sample.get("page_evidence"),
        **({"expected_content": sample["expected_content"]} if "expected_content" in sample else {}),
        **({"hover": sample["hover"]} if "hover" in sample else {}),
        "diagnostics": sample["errors"],
        "page_errors": sample["page_errors"],
    }


def metric_band(metric, median, component):
    if component is None:
        return "unavailable"
    scale = SCORED_METRICS[metric]
    if median <= scale["good"]:
        return "good"
    if median >= scale["poor"]:
        return "poor"
    return "needs_improvement"


def scorecard(report, audit_hash, exit_code):
    profiles = {}
    for name, profile in report["profiles"].items():
        metrics = {}
        optional = ("motion_fps", "motion_p95_frame_ms") if report["settings"]["motion_target"] else ()
        for metric in (*METRICS, *optional):
            median = profile["medians"][metric]
            metrics[metric] = {
                "median": median, "range": profile["ranges"][metric],
                "observed_runs": profile["sample_counts"][metric],
            }
            if metric in SCORED_METRICS:
                component = profile["score_components"][metric]
                metrics[metric].update(band=metric_band(metric, median, component), score=component)
        reduced = report.get("reduced_motion_captures", {}).get(name)
        if report["settings"]["reduced_motion"] == "reduce":
            reduced = profile["samples"][0]
        profiles[name] = {
            "lab_score": profile["lab_score"], "metrics": metrics, "viewport": profile["viewport"],
            "cpu_rate": profile["cpu_rate"], "network": profile["network"],
            "final_urls": profile["final_urls"],
            "runs": [evidence_reference(sample) for sample in profile["samples"]],
            "reduced_motion_capture": evidence_reference(reduced) if reduced else None,
        }
    return {
        "schema_version": 1, "kind": "formsemble_site_scorecard",
        "requested_url": report["url"], "generated_at": report["generated_at"],
        "browser": report["browser"], "settings": report["settings"], "score_model": report["score_model"],
        "collection_status": "complete" if exit_code == 0 else "incomplete",
        "profiles": profiles,
        "browser_audit": {"path": AUDIT_REPORT_NAME, "sha256": audit_hash},
        "field_data": None, "review_estimate": None,
    }


def collection_exit_code(report, args):
    if args.hover_pair:
        desktop = list(report["profiles"]["desktop"]["samples"])
        if "reduced_motion_captures" in report:
            desktop.append(report["reduced_motion_captures"]["desktop"])
        if any(sample.get("hover", {}).get("status") != "ok" for sample in desktop):
            return 1
    for profile in report["profiles"].values():
        if profile["lab_score"] is None:
            return 1
        for sample in profile["samples"]:
            if ((args.screenshots and not sample["screenshot"])
                    or (args.motion_target and (sample["motion"] or {}).get("status") != "ok")
                    or (args.scorecard and not sample["page_evidence"])):
                return 1
    for sample in report.get("reduced_motion_captures", {}).values():
        if (sample["outcome"] != "ok" or not sample["screenshot"]
                or not (sample["page_evidence"] or {}).get("reduced_motion")):
            return 1
    return 0


def json_text(value):
    return json.dumps(value, indent=2, allow_nan=False) + "\n"


def main():
    args = args_for_run()
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        print("Playwright is required. Use a Python environment with Playwright and an installed Chrome, Edge, or Chromium.", file=sys.stderr)
        return 2

    try:
        if args.scorecard:
            args.scorecard.mkdir(parents=True, exist_ok=False)
            args.screenshots = args.scorecard / "captures"
        if args.screenshots:
            args.screenshots.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as driver:
            report = audit(driver, Error, args)
        exit_code = collection_exit_code(report, args)
        content = json_text(report)
        if args.scorecard:
            raw = content.encode("utf-8")
            (args.scorecard / AUDIT_REPORT_NAME).write_bytes(raw)
            card = scorecard(report, hashlib.sha256(raw).hexdigest(), exit_code)
            (args.scorecard / SCORECARD_NAME).write_bytes(json_text(card).encode("utf-8"))
        elif args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(content, encoding="utf-8")
        else:
            print(content, end="")
    except (Error, OSError) as error:
        print(f"Browser audit could not complete: {error}", file=sys.stderr)
        return 2

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
