<p align="center">
  <img src="assets/studio.svg" width="100%" alt="Formsemble tracks a Save button as validation appears, then checks that the repaired button still receives a tap at the original point.">
</p>

<p align="center">
  <a href="https://ufodia.github.io/formsemble/">Visual walkthrough</a> ·
  <a href="#install">Install</a> ·
  <a href="#try-a-web-workflow">Web examples</a> ·
  <a href="skills/formsemble/references/generative-print.md">Print Studio</a> ·
  <a href="skills/formsemble/references/browser-audit.md">Browser checks</a> ·
  <a href="#verify-the-release">Verify the release</a>
</p>

# Formsemble

**When validation appears, does the next tap still hit Save?**

Formsemble helps AI coding assistants design and build interfaces, then check the result in a browser. Its reusable instructions and optional local tools cover a single interaction, a complete flow or a new visual direction.

In a sample form, a validation message pushes **Save** away from the user’s finger. Reserve space for the message and replay the interaction. **The original tap should still reach Save**, with the error readable and the form data intact.

```text
$formsemble Reproduce the jump when Save triggers validation. Trace the
tap target before and after a focused fix. Check keyboard access, mobile
and desktop, then show which interactions you actually tested.
```

After cloning, open [site/index.html](site/index.html) in your browser for the local walkthrough.

<p align="center">
  <a href="LICENSE"><strong>MIT</strong></a>
  &nbsp;·&nbsp; v1.14.0
  &nbsp;·&nbsp; Codex and Claude Code formats
  &nbsp;·&nbsp; Python is optional for the design workflow
</p>

## Start with one real task

For a larger change, describe the product, the outcome and the behavior you need to preserve.

~~~text
$formsemble Improve the equipment-return flow. First inspect the current user,
domain objects, save behavior, and relevant notes. Preserve the working
integration. Implement the requested flow and its relevant error and empty
states, then report which checks were actually performed.
~~~

In Claude Code, use `/formsemble` for a folder install or `/formsemble:formsemble` for the plugin. See [more task prompts](examples/prompts.md), including audit-only, direction-only, and corrected-product cases.

## One thread from need to proof

| Stage | Formsemble asks | Result |
|---|---|---|
| **Understand** | Who is doing what, with which real product objects and constraints? | A compact product model grounded in current source and supplied evidence |
| **Direct** | What must the screen make clear, and what action must it preserve? | Screen commitments linked to visible controls and outcomes |
| **Build** | What is the smallest representative slice that tests the hard decisions? | The requested interface and its relevant states, using the existing stack |
| **Check** | What can the available tools actually verify? | Rendered inspection, behavior and accessibility checks where possible, and an honest evidence record |

For work likely to continue, a small project-local design note keeps decisions and corrections available to the next session. It does not store project facts in the installed skill.

Open [Print Studio](skills/formsemble/assets/print-studio.html) locally to explore seeded artwork, scrub a loop and export any frame as a standalone SVG. See [how to adapt a study](skills/formsemble/references/generative-print.md). For interface reviews, the [text spacing probe](skills/formsemble/references/text-spacing.md) compares a component with and without reader spacing overrides and restores the original styles.

When a button jumps after a tap, [trace its hit area](skills/formsemble/references/review.md#trace-a-jump-after-input) through the response. The probe records changes to the center and size separately, along with scroll offsets. An optional [interaction reviewer](agents/ufodia-interaction-reviewer.toml) compares the original behavior with the repair. The [personal installer](docs/personal-install.md) checks and installs the Ufodia skills listed in its guide and this reviewer from reviewed GitHub revisions.

The [WebGL and motion starter](skills/formsemble/references/web-motion.md) ships runnable procedural and image scenes, scroll chapters, and a shared-element page transition with ordinary links. [When frames keep stalling](skills/formsemble/references/web-motion.md#keep-slow-scenes-usable), the examples lower the drawing resolution, then switch to still artwork if needed. Chapter links and keyboard navigation stay available.

The [browser scorecard](skills/formsemble/references/browser-audit.md) collects repeatable lab measurements and desktop, mobile, and reduced-motion captures. A fast page can still have an empty product photo. [Check the image counts](skills/formsemble/references/browser-audit.md#check-images-before-rating-a-capture) beside each capture to find pending images or missing dimensions without scrolling the page. Add observations from a rendered-evidence review to calculate a separate weighted design rating.

A sign-in screen can load quickly and return HTTP 200. Add [`--expect-visible '#quote'`](skills/formsemble/references/browser-audit.md#verify-the-screen-before-scoring) to require your own page-specific marker. A missing or covered quote button leaves the score open for that profile. For WebGL comparisons, check whether the browser reported software rendering.

## Try a web workflow

| Goal | Working example |
|---|---|
| Compare an editorial composition and a bento grid | [Tide Studies](skills/formsemble/references/web-composition.md) preserves ink and frame selections across layouts and exports a real PNG. [Optional GSAP motion](skills/formsemble/references/web-motion.md#interrupt-and-reverse-a-transition) handles reversal and live preference changes. |
| Explain spatial data | [Rising water](skills/formsemble/references/interactive-scenes.md) renders the same terrain in Three.js and Canvas 2D with a keyboard-accessible water level. |
| Turn an AI prototype into a working feature | [Brief and handoff](skills/formsemble/references/prototype-to-product.md) traces an interaction to a saved record and tests a lost response. |
| Diagnose slow input | [Interaction sampling](skills/formsemble/references/browser-audit.md#measure-an-action-on-a-device) separates queueing, handler work and estimated time to presentation on an inspected device. |
| Compare control motion | [Trace animation timing](skills/formsemble/references/review.md#compare-motion-on-a-control) with `await watchTarget($0, 3000, { motion: true })`. Compare duration and easing under normal and reduced motion even when the button stays in place. |
| Check adjacent controls | [Hover sampling](skills/formsemble/references/browser-audit.md#check-a-neighboring-control-on-hover) measures movement and checks whether the original pointer location still reaches the intended control. |
| Investigate a blocked tap | [Watch a persistent control](skills/formsemble/references/review.md#check-the-action-behind-a-notification) while a notification appears and fades. |
| Find lost keyboard focus | [Trace the opener](skills/formsemble/references/review.md#check-focus-after-a-dialog-closes) with `{ focus: true }`. After Escape the button can be clickable again while keyboard focus has fallen back to the page. |
| Check what still hides a focused button | [Replay Tab or Escape](skills/formsemble/references/review.md#check-aria-hidden-during-focus) with `{ ariaHidden: true }`. A dialog can return focus while its opener still sits under `aria-hidden="true"`. |
| Catch a save on the wrong row | [Compare saved flags](skills/formsemble/references/review.md#verify-which-row-changed) with `checkRowToggle`. Starring B can appear to succeed while a fresh read shows that only A changed. |
| Reproduce a jumping button | [Trace displacement after input](skills/formsemble/references/review.md#trace-a-jump-after-input) and check whether the original point still reaches the control. |

## What makes the workflow distinct

- **Product truth drives the design.** Current routes, data, actions, permissions, and source behavior inform the interface; a brand name or old mockup is not treated as proof.
- **The process fits the scope.** A patch gets a focused inspection and check. A flow gets the relevant states. A studio-scale request gets discovery, a meaningful direction, implementation, and review.
- **Behavior stays visible.** A visual change does not silently remove routes, integrations, data meaning, or recovery paths.
- **Responsibilities do not become pretend people.** UX, art direction, content, engineering, and quality are coverage areas. Delegate only when an appropriate independent reviewer or tool is actually available.
- **Evidence stays honest.** Source inspection, simulated behavior, exercised interactions, rendered images, and human research are kept separate. Missing tools are reported as untested.
- **Corrections reach dependent decisions.** When the user corrects the premise, revisit the affected hierarchy, content, states, and interactions—not just one label.

These choices are intended to make each deliverable more specific to its product and easier to inspect. They do not establish worldwide novelty, guaranteed originality, measured superiority, or improved conversion.

## Choose the amount of work

| Request | Formsemble's shape | Expected result |
|---|---|---|
| **Patch** | Inspect the affected area, make a bounded fix, check nearby behavior | A focused change with honest verification |
| **Flow** | Refresh product understanding, define screen commitments, implement and review | The requested screen or journey with relevant states |
| **Studio** | Reconstruct the product, explore meaningful directions, implement and extend | A coherent multi-screen or system-level result |
| **Audit only** | Read the relevant implementation and evidence without editing | Prioritized findings with evidence and limits |
| **Direction only** | Propose a visual approach and render it when tools allow | A clearly labeled design proposal, without claims of integration |

## Install

The portable skill is the complete <strong>skills/formsemble/</strong> folder. Keep its MIT license, SKILL.md, references, assets, scripts, and optional agent metadata together. Python 3.9 or newer is needed only for the helper tools.

### Windows

From the extracted release directory, preview the planned user-level install and then install:

~~~powershell
py -3 tools\install_skill.py --host both --scope user --dry-run
py -3 tools\install_skill.py --host both --scope user
~~~

### macOS or Linux

~~~bash
python3 tools/install_skill.py --host both --scope user --dry-run
python3 tools/install_skill.py --host both --scope user
~~~

For project-level installation, use <code>--scope project</code> and provide the absolute path with <code>--project-root</code>. Replace <code>both</code> with <code>codex</code> or <code>claude</code> for one host. The installer copies local files only: it does not change host settings or permissions, and it leaves a different existing installation untouched. Manual copy is also supported. See [INSTALL.md](INSTALL.md) for locations, updates, and the offline Windows folder creator.

| Host | User scope | Project scope | Invocation |
|---|---|---|---|
| Codex CLI / IDE | <code>~/.agents/skills/formsemble/</code> | <code>&lt;project&gt;/.agents/skills/formsemble/</code> | <code>$formsemble</code> |
| Claude Code | <code>~/.claude/skills/formsemble/</code> | <code>&lt;project&gt;/.claude/skills/formsemble/</code> | <code>/formsemble</code> |

Local installation is separate from ChatGPT-managed skills and Claude account or cloud installation. The project was prepared for these documented formats; native execution inside both hosts has not been established by the package tooling tests.

**Claude Code plugin**

~~~text
/plugin marketplace add ufodia/formsemble
/plugin install formsemble@formsemble
~~~

Invoke `/formsemble:formsemble`. Choose one Claude Code installation method to avoid loading duplicate copies. The optional TOML reviewer in `agents/` is for Codex and requires separate setup.

To [update the plugin](https://code.claude.com/docs/en/plugins/install), run `claude plugin update formsemble@formsemble` in your terminal, then `/reload-plugins` in the session. This repository uses the Git revision as the plugin version. Claude Code may warn about the omitted version during validation.

## Verify the release

Run from the release root:

~~~powershell
py -3 -B tools\verify_package.py
py -3 -B -m unittest discover -s tests -v
~~~

To include the browser checks, set `$env:FORMSEMBLE_TEST_CHROME='1'` in PowerShell before running the suite. These checks use an installed Chrome and Python Playwright. The motion test uses the starter with a simulated clock and graphics driver to repeat slow frames at mobile and desktop widths.

On macOS or Linux, use python3 -B with the same script paths. The verifier checks the release inventory and SHA-256 fingerprints. The standard-library test suite exercises the optional evidence checker, local installer, package verifier, and offline Windows bundle generator. Tests do not benchmark model design quality or prove that a documented observation actually occurred.

For a Windows clone created before the repository pinned LF line endings, use a fresh checkout when verifying the package. A Git pull can leave unchanged files with their previous CRLF line endings.

For a review record created during product work, the optional read-only checker can verify file fingerprints and declared evidence consistency:

~~~bash
python3 skills/formsemble/scripts/check_review.py path/to/review.json --project-root path/to/project
~~~

Exit 0 means the record is valid and its recorded checks are satisfied; 1 means a valid record retains unresolved checks or findings; 2 means the report is malformed, stale, or missing files. A passing record is not a design-quality score or an accessibility certification. See the [quality model](docs/QUALITY.md) and [validation scope](docs/VALIDATION.md).

## Package map

| Path | Purpose |
|---|---|
| [skills/formsemble/LICENSE](skills/formsemble/LICENSE) | MIT terms travel with the installed skill copy |
| [skills/formsemble/SKILL.md](skills/formsemble/SKILL.md) | Portable workflow and routing to the relevant guidance |
| [skills/formsemble/references/](skills/formsemble/references/) | Product model, studio responsibilities, visual direction, implementation, review, memory, and host portability |
| [skills/formsemble/assets/](skills/formsemble/assets/) | Project notes, review templates and runnable layout, motion and 3D examples |
| [skills/formsemble/scripts/interaction_sample.js](skills/formsemble/scripts/interaction_sample.js) | Local DevTools snippet for observed input, processing and presentation timing |
| [skills/formsemble/scripts/check_review.py](skills/formsemble/scripts/check_review.py) | Read-only consistency and file-hash checker for review records |
| [skills/formsemble/scripts/browser_audit.py](skills/formsemble/scripts/browser_audit.py) | Real-browser measurements, captures, and scorecard with optional Python Playwright |
| [skills/formsemble/scripts/score_review.py](skills/formsemble/scripts/score_review.py) | Weighted estimate from cited reviewer ratings with optional scorecard attachment |
| [tools/install_skill.py](tools/install_skill.py) | Conservative Codex and Claude Code local installer |
| [tools/build_windows_bundle.py](tools/build_windows_bundle.py) | Offline Windows folder-creator source |
| [tools/verify_package.py](tools/verify_package.py) | Release inventory and fingerprint check |
| [docs/](docs/) and [examples/](examples/) | Quality limits, evaluation protocol, validation notes, and realistic use patterns |

## Limits and sources

Formsemble can only use the files, tools, renderers, browsers, image readers, and independent reviewers available in the active session. It does not create those capabilities, install dependencies for the product, or itself prove that an interface works. Its review checker validates the record's structure, declared paths, hashes, and method/status rules; it cannot inspect image pixels, establish the truth of an observation, judge visual quality, or certify accessibility. A model-based screen reading is a diagnostic perspective, not user research.

No conversion lift, user-research result, guaranteed design quality, global uniqueness, or trademark clearance is claimed. Read [validation scope](docs/VALIDATION.md) for the checks performed and what remains unestablished.

Host discovery guidance was checked against the official [OpenAI skill documentation](https://learn.chatgpt.com/docs/build-skills) and [Claude Code skill documentation](https://code.claude.com/docs/en/skills) on 2026-11-17. Accessibility review guidance links to the [W3C WCAG 2.2 standard](https://www.w3.org/TR/WCAG22/). Formsemble is independently maintained and is not affiliated with or endorsed by OpenAI, Anthropic, or W3C.

## Help keep it useful

Found an unclear step or a reproducible edge case? [Open a focused issue](https://github.com/ufodia/formsemble/issues/new) with the host and version, sanitized task context, reproduction steps, expected and actual behavior, and the checks you performed. A safe before/after artifact helps others reproduce it. Remove private project information before sharing. Contributions should preserve evidence boundaries and avoid invented performance claims.

If you would like to support independent open-source tools, [buy me a coffee](https://www.buymeacoffee.com/ufodia).
