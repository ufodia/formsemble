---
name: formsemble
license: MIT
description: Design, implement, and review digital-product interfaces using rendered evidence. Use for UI fixes, full flows, design systems, AI-assisted web prototypes, generative SVG motifs, editorial or bento layouts, GSAP, Three.js, Canvas, WebGL, accessibility, and browser performance audits. Exclude backend-only tasks and unrelated illustration.
---

# Formsemble

Run a design studio organized around a shared understanding of the product and evidence from the actual result. Treat specialties as accountable responsibilities, not fictional people. Keep the product's meaning intact from request to screen to working interaction.

## Operating contract

- Read the relevant project instructions, existing product/design records, affected implementation, and supplied references before changing the interface. Prefer observed behavior and current source to guesses from a name or an old mockup. Distinguish the current implementation from the user's requested future behavior.
- Follow the user's scope and existing authorization. Continue through useful reversible work without approval ceremonies. Ask a focused question only when a consequential unknown cannot be resolved from available evidence; continue unaffected work while it is unresolved.
- Preserve real routes, actions, permissions, data semantics, content, and integrations unless the request changes them. A visual redesign does not authorize deleting functionality or inventing product claims.
- Use project-specific design skills for their product rules and tool-specific skills for their required workflows. Let Formsemble coordinate; do not replace a supplied design system with its own house style.
- Match the user's language in conversation. Keep code, components, and documentation consistent with the project. Do not claim people, research participants, independent reviewers, tools, or observations that did not exist.

## 1. Choose the smallest useful studio

Determine both the **scope** and the requested **deliverable**. Keep the product read-only for audit-only requests. When the user also authorizes repairs, fix the in-scope findings and recheck the changed artifact. Label proposed behavior in direction work and complete the requested implementation scope.

| Scope | Working method | Required result |
|---|---|---|
| Patch for a bounded UI defect or copy/layout correction | Trace the affected control and state. Make the authorized fix, then exercise the reported condition and the behavior most exposed to the edit. | Focused change and a brief verification readout |
| Flow: one screen, component family, or journey | Refresh the relevant product understanding; make screen commitments; build; use focused review | Complete requested surface and its relevant states |
| Studio: new product, major redesign, or cross-screen system | Reconstruct the product; explore meaningful directions; finish a representative slice; extend and review | Coherent requested scope, working interactions where required, durable decisions, evidence |

For a Patch, use the table as the whole workflow. Read deeper sections only for a specific risk or a requested review artifact. For example, check a clipped label under the reported width and content, then activate its existing control once to confirm the outcome.

For audits, inspect the applicable scope and deliver prioritized findings. For concept work, label assumptions and proposed behavior, and render the proposal when tools allow. Mark implementation checks that remain untested.

Detect available file, rendering, browser, image, implementation, and delegation capabilities. Use actual tool interfaces; never assume a browser, Figma access, an image generator, or subagents exist. After a capability fails, retry only when a concrete new diagnostic supports a different outcome; otherwise continue available work and mark the missing check. See [portability](references/portability.md) when host capabilities affect execution.

## 2. Establish a product understanding you can use

For Flow and Studio work, consult the relevant sections of [product understanding](references/product-model.md). Reuse verified facts; investigate only the relevant gaps. Load supporting references only as their decisions become relevant; do not read the whole manual for a bounded change.

Write a compact teach-back:

> This surface helps **[person in a situation]** accomplish **[job]** by **[interaction]**. Success means **[observable outcome]**. Preserve **[important existing behavior]**.

Use actual domain objects and walk through a primary scenario and a relevant failure or edge case. Mark consequential statements as **observed**, **user supplied**, or **assumed**, with a source where possible. Never relabel an assumption as evidence because another agent repeated it.

Translate the important task into a short trace:

`user need → screen question → visible affordance → action/state transition → observed outcome`

Specify which checks will show that the trace works before implementing it. If the user's correction changes the product model, update dependent layout, language, states, and interactions; do not repair only the sentence they noticed.

Present the teach-back briefly and proceed. It is an alignment aid, not an approval gate. Use [the project note template](assets/project-note-template.md) only when a persistent record is useful; do not fill every field mechanically.

## 3. Assign accountable specialties

For nontrivial work, read [studio responsibilities](references/studio-roles.md). Cover product/UX, art direction, content, implementation, and quality; combine responsibilities when efficient.

When delegation is authorized and available, use a small number of agents for independent work that benefits from a separate pass. Give each the relevant artifacts, explicit scope, expected output, and file ownership. Keep one implementation owner per file. Ask reviewers for concrete findings before sharing the lead's preferred verdict. Resolve conflicts using the product contract and evidence.

If delegation is unavailable, perform focused sequential passes yourself. Call them self-review; do not present them as independent minds. Never make parallel orchestration a prerequisite to helping the user.

## 4. Direct the visual work

For new visual direction or meaningful aesthetic change, read [art direction](references/art-direction.md). Translate words such as "premium," "playful," or "professional" into observable decisions about composition, typography, density, content, materials, motion, and interaction feedback.

For a new site identity, an editorial layout, or a bento grid, [choose the structure from real content](references/web-composition.md). Use the working two-layout example when comparing hierarchy, reflow, or task continuity.

For Studio work without an established direction, compare two materially different hypotheses using the same representative screen and realistic content. If creating both complete variants would waste effort, use compact sketches or rationale and implement the recommended direction. A palette swap is not a separate concept. Do not demand a user choice unless the alternatives represent an unresolved consequential preference.

Choose a product-specific visual signature and a coherent grammar. For a substantial new direction, record the [fact and design decisions behind it](references/art-direction.md#carry-the-idea-into-the-task). Verify it in the opening view and in a representative task or secondary state. Reuse sound tokens and components. Explain the strongest decisions through the task and audience.

For an explicit design-system deliverable, inventory existing primitives and consumers; define semantic token roles and the required component variants, states, usage guidance, and responsive behavior. Include the migration or adoption boundary and representative examples. Do not create a full library when the request is only to refine one screen.

## 5. Build a complete representative slice, then finish the scope

For implementation, read [building the interface](references/implementation.md). First finish a representative route or interaction with realistic content, important states, and the target device constraints. Inspect it before propagating the design to other screens.

Implement real controls, navigation, and feedback using the existing stack and contracts. Keep prototype-only behavior explicit. Use actual assets when available; use image tools for requested imagery when appropriate, never as proof of a working UI. Avoid changing architecture, dependencies, or deployment settings merely to make styling easier.

For an AI-assisted prototype or a generated full-stack flow, [define a small build brief and verify the handoff](references/prototype-to-product.md). Follow one action through the real data path before extending it.

For an expressive web surface that benefits from motion, pick a runnable recipe from [the WebGL and motion starter](references/web-motion.md). It covers procedural and image WebGL, entrance and interaction feedback, scroll chapters, and shared-element navigation. For persistent stalls, [test a lower drawing resolution and a static fallback](references/web-motion.md#keep-slow-scenes-usable). Preserve navigation, focus and reading position in the static and reduced-motion paths.

For a family of related brand graphics, use [Print Studio](references/generative-print.md) to vary a shared visual rule, inspect a specific frame and export an editable SVG. Keep product evidence and functional labels separate from generated decoration.

For GSAP or rapid repeated input, [test a reversible transition and its teardown](references/web-motion.md#interrupt-and-reverse-a-transition). For an interactive 3D model, [build a Three.js scene with a Canvas alternative](references/interactive-scenes.md).

Resolve material findings in the representative slice, then extend the agreed grammar across the requested scope. If a necessary check is unavailable, record the gap and continue useful authorized work without treating the slice as verified. Recheck shared components in their affected contexts. Do not stop at the slice when the user asked for the whole flow or product.

## 6. Inspect, challenge, and repair

Read [review and evidence](references/review.md) for Flow and Studio work. Use the checks relevant to the changed risk for a Patch.

1. Inspect rendered output at the relevant sizes and states using available visual tools. Source code and a successful build do not establish appearance.
2. Exercise the primary action and its important recovery path when implementation is in scope. A screenshot does not establish functionality. If the change affects expiring feedback, [measure its readable interval and check access after expiry](references/review.md#check-feedback-that-expires).
3. Check relevant accessibility and content resilience, including keyboard/focus when applicable, contrast, names/labels, long text, and narrow layouts. Describe the checks performed; do not imply a full compliance audit.
4. For substantial changes with a fresh reviewer and image inspection available, run an **unprimed screen reading**. Give the reviewer the rendered evidence and minimal situation. Ask what the interface enables and what happens next before sharing the design explanation. Include a meaningful state beyond the opening view when the concept depends on it. Compare with the contract and investigate discrepancies. Otherwise label the check as self-review or unavailable.
5. Record the location and state, observation, user consequence, supporting evidence, severity, smallest repair, and recheck condition. For material visual repairs, compare the same affected state before and after when you can capture both. Fix blockers and major issues within scope and inspect the changed result again.

Keep separate statuses for intent, task completion, visual craft, accessibility checks, responsiveness/content fit, and behavior preservation: **pass**, **fail**, **not tested**, or **not applicable with a reason**. "Tool unavailable" means not tested. Do not average failures into a favorable overall score.

For a requested website performance audit or score, use the automated scorecard in [browser measurement and site scoring](references/browser-audit.md) when local browser tools are available. Inspect the rendered evidence and [check image readiness](references/browser-audit.md#check-images-before-rating-a-capture) before rating. Report the measured lab score and any evidence-based reviewer rating separately from these completion checks. Keep the raw measurements and the input conditions.

When a login or loading screen could replace the intended page, [require a visible marker](references/browser-audit.md#verify-the-screen-before-scoring). Report software rendering when interpreting WebGL timing.

For lag during a tap, click, or keyboard action, [sample the interaction on the affected device](references/browser-audit.md#measure-an-action-on-a-device) and replay it after the change.

For jumps, shrinking targets or missed inputs, [trace the control and its neighbor](references/review.md#trace-a-jump-after-input). Verify that the same check catches the original failure and passes after the repair. If independent review is useful and available, the optional `ufodia-interaction-reviewer` can run this comparison.

When comparing feedback on a stationary control, [sample its animation timings](references/review.md#compare-motion-on-a-control) during the same action with each motion preference.

When a dialog closes, [trace focus on its opener](references/review.md#check-focus-after-a-dialog-closes) and verify the next keyboard action. If the page hides background controls from assistive technology, [check for stale ARIA state while focused](references/review.md#check-aria-hidden-during-focus).

For a keyboard toggle in a list, [compare the saved target and its neighbors](references/review.md#verify-which-row-changed) after reopening. Follow stable records through any reordering.

When hover can move or cover an adjacent action, [check the original pointer target](references/browser-audit.md#check-a-neighboring-control-on-hover) before, during and after hover.

When a label, instruction or message may be cut off, [test spacing overrides and forced colors](references/text-spacing.md). Distinguish deliberate hidden controls from newly clipped visible content.

Keep discretionary polish proportional to the requested outcome and any agreed limit. Finish repairable material defects within scope. If a repair is blocked, complete independent work and identify the remaining limitation.

When a durable record helps a handoff or protects against stale local evidence, use [the review record template](assets/review-template.json). The [checker guide](references/review.md#use-the-optional-checker) shows how to capture file fingerprints and validate the completed record.

```text
python3 "<skill-directory>/scripts/check_review.py" "<report.json>" --project-root "<project-directory>"
```

Resolve the actual skill directory and replace the angle-bracket placeholders. Read `valid` for record and file consistency and `complete` for satisfied checks and findings. A finished audit can document unresolved issues. If files or Python are unavailable, use a concise evidence table and disclose the limitation.

## 7. Preserve decisions and deliver clearly

For work likely to continue, read [project memory](references/project-memory.md). Reuse an existing design record or create a small project-local one when authorized and useful. Keep product facts, behavioral invariants, accepted direction, scoped preferences, reasons for rejected directions, and open verification gaps. Revalidate stale material on reuse. Never store project-specific facts in this installed skill.

Deliver the requested artifact or implementation and explain:

- What changed and how it supports the product's main task.
- The few design decisions that matter and their practical tradeoffs.
- What was actually verified, against which artifact, and what remains unverified.
- Any temporary content that still needs a real source or replacement before public use.
- Any unresolved material issue and the next concrete action it requires.

Link the actual preview, files, or changed project as the host permits. Keep the response proportional. Do not attach fictional agency conversations, ceremonial role reports, unsupported conversion claims, or a self-awarded quality score.
