# From an AI-assisted prototype to a working route

## Give the builder a testable slice

Use this for a new web prototype or a handoff from a visual builder into an existing repository. Choose one path where the interface and the underlying behavior must agree. Reuse the current design system and inspect the repository's own routes, fixtures, data types, permissions and test commands. Supply a short, self-contained brief to the chosen builder or coding assistant. Use approved public or synthetic material for a hosted tool.

```text
Outcome: [person] can [action] on [route], verified by [observable result].
Starting state: [account role, language, realistic input, existing record].
Visual anchor: [real asset or domain pattern, type roles, narrow layout].
Keep: [existing components, navigation, contract, user edits].
Connect: [handler, input shape, validation, response states, durable effect].
Preview only: [explicit simulated boundaries and how to recognize them].
Replay: [normal action], [failure and retry], [reopen or independent read].
Deliver: [working files and checks, scope of remaining assumptions].
```

For a visual tool such as Lovable or v0, anchor one route in actual content and one decisive interaction. For a repository agent such as Cursor, Codex or Claude Code, add the actual file paths, entry point, recognized component names, test command and a narrowly scoped change. Keep the brief portable across tools. Use their current documented import and export paths when needed. [Lovable prompting](https://docs.lovable.dev/prompting/prompting-one) · [v0 full-stack applications](https://v0.dev/docs/full-stack-apps)

## Inspect one complete path

Follow the rendered control through its event handler, request, validation, server operation, persisted state and subsequent read. Record the last boundary actually exercised. Confirm which preview changes are represented in source and which depend on a provider session, generated fixture or private service. Compare environment variable names, migrations and dependency locks with project conventions. Keep privileged operations server-side.

| Observation | Next useful check |
|---|---|
| Success appears immediately | Block the request in an isolated test. Confirm whether the screen distinguishes local progress from durable completion. |
| Changes disappear after reopening | Compare the submitted ID and version with a fresh authorized read. Check local state, cache keys and stale responses. |
| A second action overtakes the first | Delay the earlier reply. Preserve the newest selection or edit. Verify the saved state separately. |
| Only the builder preview works | Start the exported application with its documented command, load the deep link directly and exercise the handler outside the builder session. |

For a prototype, demonstrate the intended transition with labeled test data. For an authorized implementation, replace each simulated boundary needed for the requested outcome and rerun from a clean entry. If deployment placement, caching or retry guarantees affect the result, use the project's route checks or IntentWeft's edge and serverless review when available.

## Worked handoff

A print studio lets a signed-in editor save a print preset. Start with a synthetic draft using cobalt ink. Choose pine, enable the frame, save and reopen. The thumbnail, ink label and frame preference must all describe that preset. The downloadable image contains only the print.

In a disposable local fixture, let the first save commit and lose its acknowledgement. Keep the draft editable and indicate the uncertain result. Reconcile by operation ID before retrying. Verify one durable preset after recovery. Then reject a different edit and confirm the last saved preset stays intact while the unsaved choice remains available to correct.

The [layout example](web-composition.md#run-the-comparison) covers selection and local download. Persistent presets in this exercise are a separate full-stack scenario. For each repair give the builder the precise failing state, action, expected and observed results, and the invariant to preserve. Inspect the diff and rerun that case plus the previously working path.
