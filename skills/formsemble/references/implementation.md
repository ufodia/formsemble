# Build an interface that retains its meaning

## Inspect the implementation contract

Read relevant project instructions and establish the current framework, routing, component library, tokens, data flow, form handling, permissions, and existing checks. Locate the smallest useful change boundary. Inspect the working tree and preserve unrelated user work.

For a visual redesign, list the few behaviors at risk: a form's submission handler, map selection semantics, filters, stored choices, authorization, calculation meaning, or navigation destinations. Treat them as invariants unless the user requests otherwise. Fix demonstrated defects within scope; do not entrench them as requirements.

Do not replace real data with mock data in a working product or silently invent new APIs. In a prototype, make representative data and simulated behavior explicit in the handoff. Never present a decorative control as implemented functionality.

## Finish a representative slice early

Choose a slice that tests the difficult design decisions, not merely the easiest hero section. Include:

- Realistic content and the primary task.
- A meaningful transition and completion/feedback state.
- Important loading, empty, error, or permission conditions.
- The target device constraints and a narrower or denser case where relevant.
- The shared primitives and tokens that later work will depend on.

Render and inspect it. Correct its significant problems before expanding the pattern. Then complete all requested screens or states; the slice is a learning step, not an excuse to stop early.

## Preserve architecture proportionately

Use the project's framework and component conventions. Prefer semantic controls and existing accessible primitives. Centralize repeated tokens when useful. Keep interaction/state logic separate enough from styling to avoid changing behavior accidentally.

Avoid framework migrations, dependency additions, global resets, wholesale component-library replacement, or deployment changes unless needed for the authorized goal. If a missing capability affects only optional polish, use a sensible existing alternative. Respect lockfiles and existing install/test commands.

Do not commit, publish, deploy, contact people, or change external account settings solely because this skill is running. Follow the user's actual request and the host's authorization rules.

## Design states and content together

Build the applicable states into the component model. Preserve values and provide recovery after errors. Keep disabled, unavailable, loading, and empty meanings distinct. Announce relevant state changes with platform-appropriate semantics; color alone must not convey an essential distinction.

Use realistic stress content: long Turkish labels when relevant, accented characters, long names, large counts, missing imagery, wrapping error messages, and zero results. Avoid lorem ipsum that hides the actual layout problem. Do not invent testimonials, prices, numerical outcomes, or product capabilities.

For multilingual scope, check the actual supported translations, text expansion, locale-aware dates/numbers/units, and right-to-left layout when applicable. Prefer logical layout properties where the existing stack supports them. Do not claim an RTL or localization review without the relevant rendered content and interactions.

For web layouts, inspect actual viewport behavior and content reflow. For native apps, inspect the relevant device, platform navigation, text scaling, safe areas, keyboard behavior, and orientation requirements. A web screenshot cannot establish native behavior.

When animation changes meaning or control availability, verify its timing and interruption. Respect reduced-motion preferences where relevant. Do not make essential content depend on motion, hovering, or a gesture without an appropriate alternative.

## Preserve edits to generated drafts

When a product lets people revise a generated artifact, show which draft they are editing and whether their changes are saved. Keep the relevant source visible when a claim needs verification. Preserve saved edits when the person leaves and returns. Offer a way to revise or undo a targeted change without discarding unrelated edits. If regeneration is available, make its effect on the user's edits clear before replacing a saved revision.

When the workflow requires review or approval, bind that decision to the revision the person inspected. Show any newer revision and its pending decision. If the workflow records edit reasons, distinguish a correction backed by evidence, a preference, and a change to the request. Leave a reason unknown when evidence is missing.

For example, in a generated repair estimate, correct an unsupported completion date and separately rephrase a heading. Leave and reopen the draft. Both edits should survive. Undo the heading change and verify that the corrected date remains. If a new revision was saved after the estimate was approved, reopen the old approval and verify it identifies the earlier revision and shows the current revision's actual decision status.

[Pinned editable draft reference](https://github.com/magnus919/agent-skills/blob/62effe6a354a41eb9352905dce21b592ac7e037d/product-design-and-ux/references/ai-interaction-and-uncertainty.md#worked-example-editing-a-reviewable-draft)

## Use assets deliberately

Use supplied or authorized product assets and check their fit. Prefer real typography and controls over rasterized UI text. Use image-generation or retrieval tools for appropriate artwork when available and authorized by the task; they do not generate evidence of a running interface.

If final assets are missing, use a clearly identified temporary treatment without inventing brand facts. State whether external fonts or images introduce a runtime dependency. Avoid new remote requests when local assets meet the task.

For a preview with temporary content, mark it where a viewer could take it for real and keep the source location easy to edit. In the handoff, identify each material placeholder by surface and say what would replace it, such as approved project photos, a verified metric, or a real contact destination. Check any exported page or share preview that includes it. Keep the list in the project record only when it helps the next owner.

## Check performance risks introduced by the design

When the change adds large images, fonts, animation, expensive rendering, or a long list, inspect the relevant loading and interaction costs. Use appropriately sized assets, reserve image space to reduce layout movement, and avoid unnecessary font variants or perpetual animation. Preserve existing list/windowing behavior when it matters. Measure with available project tools when a concrete risk warrants it; do not invent timings, require a new performance service, or apply one universal score as a design gate.

## Verify the changed risk

Run existing relevant checks for the change, such as a build, type checks, or a focused behavior test. Do not write trivial tests that only restate a padding value. Add a focused regression test when a demonstrated behavior bug merits one.

Exercise the primary interaction and relevant recovery path. Inspect the final rendered version after fixes. If a shared component changed, check its other materially affected contexts. Keep build/static validation, interaction observations, and visual inspection distinct in the handoff.

If rendering or runtime execution is unavailable, continue with useful source-level work and identify the unverified checks. Do not alter a status to passed because the tools needed to check it are missing.
