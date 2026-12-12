# Validation scope

## Web workflows, 2026-12-12

In Windows Chrome 158, the editorial and bento layouts kept the selected ink and frame state through changes of layout. The local server test exercised widths from 320 to 1440 CSS pixels with and without the optional GSAP 3.15.1 modules. The downloaded 1200 × 1500 pine print had the same SHA-256 with the preview frame enabled and disabled. A separate 320 px case with a long Turkish title and 200% root text size exposed an overflowing layout switch. After wrapping the switch, both layouts fit.

An independent replay found that a delayed PNG export could leave the visitor waiting without feedback. After adding a pending message and recovery, a controlled delayed callback checked focus retention, duplicate activation, timeout, retry and a late result from the previous attempt. A failed encoding restored the save action.

The motion replay reversed the frame during its entrance, switched to reduced motion during playback, and checked cleanup and remount. A controlled 100 ms click handler appeared alongside pointer events in one interaction. The snippet retained the handler time and reported the longest event duration once. An idle run and an unavailable observer produced distinct results.

The terrain replay exercised Three.js 0.187.0, a missing module, unavailable WebGL, context loss and restoration, keyboard input, emulated touch and reduced motion. At 70 metres, the 3D and overhead paths reported 82% of samples underwater. At pixel ratios 1 and 2 the drawing buffer stayed within 1200 × 1000. The mobile checks used desktop emulation. Physical phone timing and screen-reader behavior remain unmeasured.

## Motion recipes and scorecard verification, 2026-12-04

Windows Chrome 158 confirmed the native shared-element transition from the field-guide thumbnail to the map page. The test observed the browser's transition lifecycle on a keyboard-initiated navigation and checked ordinary navigation with reduced motion, JavaScript disabled, Back, and opening in a new tab. The scroll story changed the rendered WebGL pixels and progress cue as the chapter advanced. Its content remained reachable with reduced motion, WebGL disabled, and JavaScript disabled. The WebGL exercises used software rendering.

The scorecard CLI captured the live Decision Recheck homepage in Chrome with three fresh contexts per desktop and mobile profile, plus one reduced-motion capture per profile. The mobile lab profile used 4× CPU slowdown and Slow 4G emulation. One shorter desktop collection missed a paint and left the profile score unavailable. A separate run with a 2,600 ms settle window collected every requested sample. The bundle retained raw measurements, profile scores, and capture fingerprints. A local 404 stayed unscored, and rerunning into its existing bundle directory preserved the first result. A review of the rendered homepage and demo states exercised the separate weighted rating attachment. Keyboard navigation, evidence links, and local invalid-import recovery were also exercised on the demo. These checks cover an emulated mobile viewport and a bounded local lab run.

## Web motion and site audit verification, 2026-11-30

Windows Chrome 158 exercised both local starter routes at 320 and 1440 CSS pixels. On the normal-motion runs, successive canvas captures changed, keyboard pause held the image steady, and resume restarted the loop. The guide destination and native disclosure remained keyboard reachable. Reduced motion and disabled WebGL preserved the image-plane illustration; the page also rendered with JavaScript disabled. The WebGL interaction checks used Chrome's software renderer.

The audit CLI collected three fresh repeats per profile for the procedural route. The mobile preset used a 390 × 844 viewport, 4× CPU slowdown, and Slow 4G emulation. The report retained paint and shift values, motion callback cadence, and verified PNG hashes. A 404 produced an incomplete report with no score. A separate loopback fixture exercised layout shifts, blocking after first contentful paint, and a navigation change during capture.

An independent first-viewport review of the initial starter exercised the weighted site score with observations from actual images. It identified a duplicate map marker and copy inconsistent with the illustration. The score described that initial review. The lab measurements and the review estimate serve different questions. Physical phone performance and screen-reader speech are outside these checks.

## Replayable interaction smoke check

In a synthetic appointment form at 390 × 740 CSS px in local Chrome 158 on Windows, the retry control initially left the error unchanged. The checker still accepted the older screenshot-only report format. Adding an `interaction` declaration required a runtime log or notes for a passed check.

After repairing the retry handler, the keyboard path showed pending feedback and disabled the control while the request was in progress. It then showed confirmation, re-enabled the control, and retained the input. The same sequence completed with normal and reduced motion. The checker accepted the recorded interaction and retained the five unrelated criteria as untested.

## Comparable visual repair smoke check, 2026-11-30

In a synthetic appointment form in local Chrome 158 on Windows, the invalid-code message covered the retry button at 320 × 700 CSS px. The untouched fixture left the button usable at 880 × 700 CSS px. The checker accepted ordinary evidence references for both files under the legacy format and rejected the differing widths when the record described them as a comparison.

After a CSS fix, the 320 × 700 captures showed the message moving above an unobscured button. The checker accepted the paired record, and a corrected submission reached the confirmation. Screen-reader behavior and general design quality were outside this check.

## Patch and handoff smoke check, 2026-11-26

A synthetic Turkish appointment form reproduced a clipped submit label at 320 CSS px in local Chrome 158 on Windows. After a CSS-only change, the label fit at 320 and 880 CSS px. Tab reached the existing submit button. Pressing Enter with an invalid appointment code showed feedback and kept the entered text. Clicking submit with the corrected code showed confirmation through the existing handler.

The fingerprint command captured the form, a screenshot, and runtime notes. The resulting handoff validated as incomplete with visual inspection marked `not_tested`. The checker rejected the same handoff after the form file changed. Screen-reader behavior and visual craft were outside this smoke check.

The generated offline Windows installer extracted 30 files, all verified against the package manifest. The installer copied the 13-file skill into an isolated test project's Codex and Claude folders with matching file bytes in both.

## Version 1.2.0 workspace verification

Prepared on 2026-11-17 in the Windows workspace.

The release inventory and fingerprint check was run after the final package files were assembled:

    py -3 -B tools\verify_package.py

The standard-library suite was run with:

    py -3 -B -m unittest discover -s tests -v

This run used Python 3.12.10. The package verifier reported a valid inventory of 29 files with no errors. The test suite ran 70 methods with 58 passing, 12 skipped, and no failures.

The Windows sandbox refused symlink creation with WinError 1314, so symlink-focused cases were skipped rather than treated as passing. A nonregular-file fixture and a Windows-inapplicable filename fixture were also skipped. These environment-dependent checks still need a host that supports the relevant filesystem operations.

The skill-creator quick validator could not run because its PyYAML import is not installed in this Python environment. The simple skill frontmatter and Codex metadata were checked manually against the allowed fields and stated length/name constraints; full YAML parser validation remains untested here.

## Version 1.1.0 baseline evidence

Prepared on 2026-11-17.

## Executed checks

The release tooling was exercised on Linux with Python 3.12.14. The repeatable command is:

```bash
python -B -m unittest discover -s tests -v
```

The run completed with **70 passing test methods**:

| Area | Test methods | What was exercised |
|---|---:|---|
| Evidence-record checker | 29 | Required fields, methods/statuses, observations, missing/stale files, hashes, traversal, links, duplicate keys/IDs, simulation honesty, read-only behavior, CLI exit codes, UTF-8 BOM |
| Local skill installer | 23 | Host/scope selection, exact file copies, dry run, existing-tree protection, link rejection, preflight, staging, ordinary rollback, concurrent-change protection |
| Release inventory verifier | 6 | Current inventory, altered/missing/unlisted files, ignored caches, unsafe paths, links, duplicate manifest keys |
| Windows bundle generator | 12 | Reproducibility, decoded payload byte equality, checksum corruption, Unicode/special names, traversal/reserved names, symlinks, case conflicts, output protection, static wrapper properties |

Some test methods include several input variants. Counts describe test methods, not independent product-quality experiments. Tests use clearly synthetic fixtures; synthetic image bytes are only a test of the checker's declared metadata contract, not visual evidence.

The canonical installed skill also passed its skill-format validator. Relative documentation references and portable metadata were checked during packaging. The release manifest is generated from the final file inventory; `tools/verify_package.py` can verify the resulting package without changing it.

## Workflow exercises

Three fresh task contexts were used during development:

- A narrow-screen button-label defect received a bounded CSS change without unrelated redesign.
- A staff-duty interface was understood from current source despite outdated parent-portal notes; assignment, conflict, removal, and storage behavior were preserved through a redesign.
- A source-only audit respected its no-edit scope and separated source findings from unperformed runtime and visual checks.

The redesigned example's actual script was exercised with a minimal DOM and storage simulation. Local browser launch was unavailable in the environment. These exercises therefore do not establish rendered layout quality, real keyboard behavior, screen-reader behavior, or improvement in real-user outcomes.

## Static review

A separate reviewer inspected the design method, portability, scope boundaries, and optional checker semantics. A focused review also examined the Windows wrapper's quoting, self-read markers, PowerShell syntax, byte handling, staging, idempotence, and cleanup.

The Windows carrier is intended for Windows PowerShell 5.1. The Python helpers target Python 3.9 or later. The release was not run on every supported Python version or operating system.

## Not established by this release

- Actual execution of the generated CMD/PowerShell folder creator on Windows.
- Direct writing to the user's Windows desktop from the preparation environment.
- Native end-to-end execution of the skill inside both Claude Code and Codex.
- A rendered-UI benchmark or controlled comparison of model design quality.
- Human usability research, conversion improvement, or full accessibility conformance.
- Worldwide uniqueness, trademark clearance, or guaranteed design quality.

The host installation conventions were checked against current official documentation. Tooling tests support the tooling guarantees described above; they do not turn the design method into a quality certification.
