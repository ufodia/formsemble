# Browser measurement and site scoring

Use this workflow for performance, animated web experiences, and requested design scorecards. Choose the actual deployed surface or a locally served production build. For a site with several distinct page types, audit an explicit representative URL for each type and describe any exclusions. Include meaningful error, focus, hover, reduced-motion, and narrow-screen states in the rendered body of evidence when they affect the review.

## Measure the site in a browser

Run [browser_audit.py](../scripts/browser_audit.py) from a private working directory for this review. Replace `<skill-directory>` with the absolute path to the installed Formsemble folder. Keep reports, ratings and screenshots in the working directory, outside the installed package. Use Python with Playwright and local Chromium, Chrome, or Edge. The help command works without Playwright.

For a site audit and review, collect a scorecard and its evidence in one new directory.

```sh
python3 "<skill-directory>/scripts/browser_audit.py" "http://127.0.0.1:8765/" --channel chrome --profile both --runs 3 --mobile-cpu-rate 4 --mobile-network slow-4g --scorecard "audit-home"
```

### Bundle files

- `scorecard.json` lists lab scores by profile, metric medians, ranges, available run counts, and the navigation and capture results. It starts with `null` values for the review estimate and field data.
- `browser-audit.json` records the raw repeats, final URLs, errors, browser settings, and scoring thresholds.
- `captures/` holds each requested viewport capture and a separate reduced-motion capture per profile. With `--reduced-motion reduce`, the numbered captures already use that preference and the card points at the first capture for each profile. Supplemental reduced-motion captures leave the primary lab scores as measured.

Rendered checks identify the document title and language, count headings at level one and main landmarks in the DOM, and measure horizontal overflow at the capture width. Open the images and read the navigation results before passing them to a reviewer. A challenge screen, login wall, or error page can return HTTP 200. Check visible focus, keyboard operation, accessibility, transition behavior, and rendered content against the actual task in the browser. Keep those findings in the review evidence.

`--scorecard` creates its own report and captures and rejects an existing directory, `--output`, or `--screenshots`. Use the raw measurement command to specify an output file.

```sh
python3 "<skill-directory>/scripts/browser_audit.py" "http://127.0.0.1:8765/" --channel chrome --profile both --runs 3 --output "audit.json"
```

Add `--screenshots "captures"` for local screenshot evidence. For a visible motion region, add `--motion-target '[data-webgl-state]'`. Choose the corresponding selector when measuring another project. For a separate reduced-motion run add `--reduced-motion reduce` and use different output paths. Match browser version, viewport, motion preference, capture window, throttle, and build type before comparing results. Changing one variable at a time makes a regression reproducible.

For an emulated mobile stress run add `--mobile-cpu-rate 4 --mobile-network slow-4g`. The network preset adds 150 ms latency and caps download at 1,600 kbps and upload at 750 kbps. Each limit is recorded in the JSON. The default uses no CPU or network throttling. Emulation does not represent a physical phone or network sample.

The report includes navigation outcomes, browser errors, repeats and medians by profile, and a weighted 0–100 **Formsemble lab score** with its thresholds in the JSON. Read the individual values and missing evidence alongside the score.

Exit 0 means all requested measurements and captures were collected. Exit 1 retains an incomplete report. Exit 2 signals invalid input, setup failure, or a write failure. Score levels are measurements of the declared lab conditions. Review errors and per-profile timings before using the score to support a release decision.

A profile gets a lab score when every requested repeat yields each required metric and resolves to a consistent final URL. A profile with missing data or mixed destinations retains its collected values and a null score. A missing capture can leave a measured score intact while the bundle remains incomplete. FCP and requested frame cadence stay visible as diagnostics alongside the three scored metrics.

| Observation | Interpretation |
|---|---|
| Lab LCP and CLS | Observe the largest paint candidate and the largest qualifying layout-shift session during the capture window |
| Post-FCP blocking | Sum the portions of long tasks exceeding 50 ms from first contentful paint through the declared stop time |
| Motion frame cadence | Sample `requestAnimationFrame` when the selected region is visible. Treat the result as callback cadence in that environment |
| Failed navigation or absent required measurements | Keep the errors and leave the profile score unavailable |

Compare against a previous matched run or a stated product budget. Browser lab runs use local profiles and a bounded observation window. For real-user Core Web Vitals use field data, including INP and percentile coverage. For reproducible motion evidence also replay the actual scroll, toggle, or interaction and use the [review's interaction record](review.md#replay-important-interactions). See [Google’s Web Vitals guide](https://web.dev/articles/vitals) and [blocking time definition](https://web.dev/articles/tbt).

### Verify the screen before scoring

When the intended screen has a distinctive, pointer-reachable element above the fold, require it in every run. For example, a synthetic quote screen has a unique cost button. A login page at the same URL can return HTTP 200 and earn 100 for speed even though that button is absent.

```sh
python3 "<skill-directory>/scripts/browser_audit.py" "http://127.0.0.1:8765/plans" --channel chrome --expect-visible '#quote' --scorecard "audit-plans"
```

Choose a stable, non-sensitive CSS selector in the main document. The report records it. Check each breakpoint separately if the markers differ. Immediately before capture, the probe looks for a single rendered match and tests the center of its intersection with the viewport. The hit must be the element or a descendant. The probe never scrolls, signs in, dismisses prompts or activates a control.

Read `expected_content.status` in each run. A missing or duplicate match gives `missing` or `ambiguous`. An offscreen or invisible box gives `hidden`. A failed hit gives `covered`, which can also indicate clipping or pointer rules. Fix an `invalid_selector` or investigate an `unavailable` probe before retrying. Any of these failures gives `unexpected_content`, an incomplete collection and exit 1. A failed primary repeat withholds that profile’s score. A failed supplemental reduced-motion capture leaves the primary score intact. Inspect the local captures, including any unexpected screen, before sharing evidence.

An `ok` result checks a single point at one moment. Inspect the actual image for misleading content and overlays that pass pointer events through. The check does not reach into frames or shadow roots. Without this option use the existing manual review.

For scorecards and motion sampling, read `browser.webgl_status`. A browser reporting SwiftShader or a similar software path gives `software_reported`. Report the limitation alongside frame timing. `enabled` alone cannot establish hardware acceleration. `disabled` and `unknown` describe browser diagnostics. The check samples browser settings once after measurement, stores no device name, and cannot identify the renderer of an individual canvas. It leaves the score unchanged.

[Jury’s evidence checks](https://github.com/juliobsz/skills/blob/f8ffba28b94a5ca20c5c75821af1c5fce5557a27/jury/SKILL.md) (MIT) inspired these independent checks.

### Check images before rating a capture

Read `rendered_checks.viewport_images` on each scorecard run and reduced-motion capture. A page can score 100 for speed while its product photo is missing. For example, one loaded photo, one incomplete request and one failed image with a source give `loaded: 1`, `pending: 1`, `no_size: 1` and `no_source: 0`. Use the first eight flagged examples' one-based positions in `document.images` to locate them in the same page state. The check stores no image URLs.

- `pending` means the browser has not finished the image. Compare with a separate run using a longer settling interval before diagnosing a failure.
- `loaded` means complete with positive intrinsic dimensions. Inspect the screenshot for the expected content. A placeholder can also load successfully.
- `no_size` means complete without both positive dimensions and with a declared or selected source. Inspect the response and responsive source selection. `no_source` means the same dimension check failed and no source candidate was found.

The probe samples intersecting top-document HTML images after the timing window and just before capture. It excludes fully clipped, hidden and transparent boxes. Overlays, CSS backgrounds, shadow trees and frames need separate inspection. The page can change before the screenshot. An unavailable observer or timeout gives `status: "unavailable"`. Older reports may omit the field. Neither case establishes that images were present. The counts leave performance scores and collection exit codes unchanged.

[Impeccable's lazy image fix](https://github.com/pbakaus/impeccable/commit/357fdeef53b49aa031b498ad0954bc55fb78ed30) (Apache-2.0) motivated this independent diagnostic. Formsemble keeps the scroll position and loading attributes intact and does not wait for downloads.

## Check a neighboring control on hover

Use `--hover-pair` on an authorized page where hovering is safe. Supply two CSS selectors in order, the trigger and the neighboring control. Each must match one separate element in the main document with its center reachable in the initial desktop viewport.

```sh
python3 "<skill-directory>/scripts/browser_audit.py" "http://127.0.0.1:8765/" --channel chrome --profile desktop --runs 1 --hover-pair '#preview' '#use' --scorecard "audit-controls"
```

Open the desktop run's `hover` data and the reduced-motion capture's equivalent. After the screenshots, the probe moves the pointer onto the trigger and back out without clicking. It samples the neighbor's bounds and displacement (`dx`, `dy` in CSS pixels) before entry, during hover and after exit. At each point `hit` checks whether the neighbor or its descendant owns the **original** center. Choose `--hover-ms` (50–3000, default 350) for the delay after each move. Repeat at a shorter delay to inspect a transition. Three observations can miss movement between samples.

For example, if expanding Preview shifts Use draft by 92 pixels and `hit` changes from true to false, inspect what covers that location. Reserve room for the label and rerun the same pair. Small decorative movement with an intact target alone warrants no defect. A lost hit signals a risk to verify along the actual pointer path. It cannot prove which click handler would run.

Missing or ambiguous controls and an unobserved hover produce incomplete evidence (exit 1). A measured shift or lost hit is a completed observation. Review it separately from the lab score. With `--profile both` only desktop runs move the pointer. Test touch and keyboard behavior separately.

The [Impeccable hover audit](https://github.com/pbakaus/impeccable/commit/f5e649fd4a80af87e7dcb55c089f30b62cb2565c) inspired this original fixed-point check.

## Measure an action on a device

Use [interaction_sample.js](../scripts/interaction_sample.js) as a browser DevTools snippet on the inspected page. For a physical device, use an already authorized debugging connection. Record the hardware, browser, build, viewport, motion preference, network, starting state and action. Label desktop emulation explicitly when that is the available environment.

Run the snippet with the tab visible. Near the start of its eight-second window, click, tap or press a key once and let the page settle. Choose an action that stays in the document. Repeat from the same state on both builds. Record completion and any error separately. For a navigation or a continuous drag, inspect a performance trace covering the whole journey.

The snippet groups events by nonzero interaction ID and reports the longest event duration in each group. The reporting threshold is 16 ms. Durations are rounded. Inspect all events in a group together. A slow click handler can occupy the apparent presentation delay of an earlier pointer event waiting for the same paint. Adding these overlapping durations inflates latency.

A blank sample can mean an action was below threshold, the event was unavailable, or it missed the window. Repeat interrupted runs. An unsupported observer needs another profiling method. This short trace cannot establish field INP or a percentile.

| Dominant time | Check next |
|---|---|
| Input delay | Work already occupying the main thread before the event handler starts |
| Processing | Cost inside the event dispatch, such as synchronous conversion or a large state update |
| Presentation estimate | Style, layout and paint after dispatch. Inspect a trace for overlapping work and rounding error |

Use the same visible action and product outcome for the recheck. For example, deferring export may improve the button response while delaying the file itself. Time both and open the file.

See [Event Timing thresholds](https://developer.mozilla.org/en-US/docs/Web/API/PerformanceObserver/observe), [interaction latency phases](https://web.dev/articles/optimize-inp) and [Addy Osmani's Core Web Vitals skill](https://github.com/addyosmani/web-quality-skills/blob/afa8da942115f2961fdbfa80807ea0b232ff6c00/skills/core-web-vitals/SKILL.md).

## Check media seeking through the host

For a player or scroll-driven media scrub, try seeking beyond the buffered portion and verify that the browser actually reaches the requested playback time or frame. Keep the target time, buffered state, and observed result in the replay record. A `seeked` event can occur even if the playhead lands elsewhere.

If a local seek fails, inspect the media request for `Range` and its response for `206 Partial Content` and the expected `Content-Range`. If the host returns the whole file, repeat with the same media and interaction on a deployment-like host that handles ranges before changing the player. The starter's basic static server is suitable for its HTML, scripts, styles, and image assets. [HTTP range semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-14.2) · [Jury's local media serving fix](https://github.com/juliobsz/skills/commit/79e5a72129e3ebe37b8cd3d61a23419062703615)

## Produce a review estimate

When a rating is requested, give a fresh reviewer rendered captures, a minimal visitor task, and the measurements. Hold back implementation rationale, prior scores, and the builder’s verdict until the first reading. A builder rating their own work records `self`. When an area lacks evidence, leave it unrated.

| Dimension | Weight | Evidence to inspect |
|---|---:|---|
| Design | 40% | Hierarchy, typography, composition, color, and consistency across visible states |
| Usability | 30% | Task completion, ease of orientation, mobile and keyboard use, feedback, and observed performance |
| Creativity | 20% | A distinctive idea expressed through composition and behavior that fits this specific audience |
| Content | 10% | Relevant, specific, credible copy and media that support the visitor’s decision |

Use 1–10 for each rated dimension. Scores 1–3 indicate serious defects, 4–6 indicate usable work with important gaps or an interchangeable solution, 7–8 indicate a coherent and well-executed result, and 9–10 require unusually strong evidence across the reviewed states. Include what kept the score from being higher. Keep the six optional technical observations separate. Cite rendered captures or runtime evidence for those where available. Use URL, source, or accessibility tool evidence where the claim needs it, such as canonical metadata or semantics.

Copy [the rating template](../assets/site-score-template.json) to `rating.json` in the review directory and set `surface` to the URL and version. Replace each supported `null` with an object containing a numeric `rating`, a `reason`, and an `evidence` list identifying specific observations, captures, or logs. The scorer checks the record and calculates the weighted estimate. It does not inspect images or verify evidence bytes. Use the [review checker](review.md#use-the-optional-checker) when file-backed evidence needs verification.

```sh
python3 "<skill-directory>/scripts/score_review.py" "rating.json"
```

To attach the reviewer estimate to the existing scorecard, set `surface` to the exact `requested_url` in the card and cite evidence from that run. The command checks the URL and the raw lab report fingerprint and emits the combined card to standard output. Save it as a new file in the bundle directory so its relative evidence paths still resolve.

```sh
python3 "<skill-directory>/scripts/score_review.py" "rating.json" --scorecard "audit-home/scorecard.json" > "audit-home/reviewed-scorecard.json"
```

The combined card reports each 0–100 lab score, the 1–10 reviewer estimate with its evidence, and field data availability. An incomplete browser collection or missing required rating returns exit 1 and retains the available data.

Exit 0 indicates an aggregate was computed. Exit 1 indicates incomplete ratings, with a null total. Exit 2 indicates an invalid input or read failure. Label the result as a Formsemble estimate and name the reviewer basis. The published [Awwwards weights](https://www.awwwards.com/about-evaluation/) and the upstream [Jury rubric](https://github.com/juliobsz/skills/blob/65131d38dc5206b7cac77464fe98b40137d1a5fc/jury/references/quality-bar.md) informed this workflow. Formsemble is independent of both. Keep unresolved task, accessibility, and performance findings visible and prioritize fixes by their effect on users. An aggregate has no approval or award status.
