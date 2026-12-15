# Check text spacing on a rendered component

Use a stable, authorized preview when labels, inline errors or instructions might disappear as a reader increases spacing. Include the enclosing box and the next action in the selection. A page can have no horizontal overflow while a nested label is cut off.

## Compare the same state

1. Open the relevant state with realistic content, settle fonts and animation, and record width, locale and intended outcome. Use 320 CSS pixels for a narrow reflow trial where relevant. Record actual browser zoom separately.
2. In DevTools select the component, run [text_spacing.js](../scripts/text_spacing.js) as a snippet and call `await checkTextSpacing($0)`. In Python Playwright use the same script on a locator.

```python
from pathlib import Path

source = Path("skills/formsemble/scripts/text_spacing.js").read_text(encoding="utf-8")
component = page.locator("main")  # Replace with a bounded component in your preview.
report = component.evaluate("(" + source + "\n)")
print(report)
```

3. Inspect each flagged box. Index 0 means the selected element. Higher indices follow document order in `[root, ...root.querySelectorAll("*")]`. For example, with the original root still selected in DevTools, index 2 maps to `$0.querySelectorAll("*")[1]`. Recheck if the DOM changed.
4. For a visual check, apply the same four overrides in a disposable preview using browser styles, take a screenshot and follow the action with the keyboard. Inspect wrapping, overlap, truncation and visible focus. Remove the test styles and replay after repair. The probe removes its temporary style before it returns, so a later screenshot alone cannot show the stressed state.

The [WCAG text spacing check](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html) changes four values together where the writing system supports them. The probe requests line height of 1.5 times the font size, letter spacing of 0.12 em, word spacing of 0.16 em and a paragraph end margin of 2 em. It retains larger measured values. These are test settings. A production design can use different defaults.

## Read the result

- `measured` means the computed minimums were present on all sampled targets. `checked` counts those targets. `incomplete` flags partial coverage. `not-tested` means none were verified. Check the `blocked` indices for stronger rules, transitions or hidden content. Respect stylesheet restrictions and run a controlled fixture if needed.
- `existingClipping` lists baseline overflow risks. `newClipping` lists newly affected box and axis pairs. Look for content in a box with hidden or clipped overflow extending more than one CSS pixel past its inner size. Verify any actual loss. A decorative crop may be intentional. A risk already present on the same axis can worsen without appearing again.
- Example control pair at 20 px font size. A 22 px tall error message with hidden overflow and 20 px line height can lose the bottom of a 30 px line. Let the box grow and retest. Confirm the full instruction remains readable and the next action works.
- The probe reads direct text containers and paragraphs within a light-DOM selection of up to 500 elements. It reports indices and geometry signals only. It restores the temporary stylesheet change, focus and measured scroll offsets on exit. Use a quiet fixture because page observers may respond to style changes. Check shadow content, frames, generated text, placeholder text, animations, overlaps, clipped ancestors outside the selection and assistive technology separately. This sample cannot establish conformance.

## Check forced colors separately

In a fresh Playwright page use [`page.emulate_media(forced_colors="active")`](https://playwright.dev/python/docs/api/class-page#page-emulate-media) and confirm `page.evaluate("matchMedia('(forced-colors: active)').matches")`. If false, mark the check untested. Tab through the same actions in a default and emulated view. Compare focus, selection and disabled boundaries. A shadow-only focus ring can disappear when [forced colors suppress shadows](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/forced-colors). Compare a control with a visible outline. Keep user colors active, verify the repair visually and close the disposable page. Record emulation separately from an operating-system test.

Method references include [the WCAG audit skill's spacing sequence](https://github.com/mrKanoh/wcag-accessibility-audit-skill/blob/7150217d316f7923694bc85331138d5d48d85823/references/reflow-zoom-and-text-spacing.md#L89-L92) and [Microsoft's forced colors review](https://github.com/microsoft/a11y-llm-eval/blob/ebc49d67943694396ff9abc860725f0675dd6764/config/skills/building-accessible-ui/references/contrast-forced-colors.md#L14-L37).
