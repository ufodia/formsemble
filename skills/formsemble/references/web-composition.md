# Choose a web composition

## Make the first view specific

Before writing the layout, name the visitor's immediate decision and the strongest real material available for it. A product screenshot, dated schedule, original image and long testimony each call for a different opening. Check the most unusual piece of content at its real dimensions. Reserve space for tomorrow's plausible variant. Leave unsupported proof out of the composition.

Sketch the page in nouns and verbs. For a print studio, show a proof, select an ink and save the result. If the sketch would also sell an unrelated service, trace one decision back to the actual object. The studio's paper aspect ratio can determine the grid. The chosen ink can appear on both the proof and the exported file. Preserve an existing brand or requested direction.

Choose the layout by the work it supports.

| First task | Structure worth trying | Stress test |
|---|---|---|
| Understand one object or story | Editorial spread with an anchoring visual, strong title, short measure and a clear reading path | Swap a landscape photo for a portrait, use a longer title and check the crop at the first column break |
| Compare or manipulate independently useful groups | Bento with a prominent working area and smaller groups for controls, evidence or results | Remove a group, wrap the longest label and check that keyboard order still follows the task |
| Find one entry among many | Compact index with aligned attributes and a selected detail | Try a missing value, a long name and a narrow screen. Keep column meanings and selection visible |

For data panels, write the question answered by each tile. Keep the unit, denominator, time zone, comparison period and data freshness with the value. Compare elapsed portions of partial periods. Show the difference between zero, unavailable and stale data. Check a change of filter across the total, breakdown and linked detail.

## Direct the typography

Use the actual longest label, headline, number and translated pair to choose type roles. Check glyphs such as İ, ı, Ş and Ğ when Turkish is supported. Inspect line breaks before and after web fonts load. Use tabular figures where users compare numbers. Tune the heading and body scale independently. Record a page-specific exception alongside the shared tokens and the condition that warrants it.

Start narrow with semantic source order. Set the breakpoint where content loses its intended relationship. Let rows grow with their text. On larger screens place related regions with grid areas, avoiding dense packing and visual reordering of focusable controls. At small widths, keep the result near the control that changes it. Check real tab stops, text enlargement, visible focus and the final action in both directions of the layout switch.

## Run the comparison

Open [Tide Studies](../assets/layout-lab/index.html) from a local server. Copy [layout-lab](../assets/layout-lab/) to an empty preview directory and run the following inside it. On Windows substitute `py -3` for `python3`.

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

At [the preview](http://127.0.0.1:8765/) use the keyboard to select Pine and preview the frame. Switch from Editorial to Bento. The same canvas and form stay mounted. Editorial gives the print first attention. Bento groups the choices into separate work areas. Switch back and confirm the selected ink and frame. **Save print** should produce a 1200 × 1500 PNG named `tide-pine.png` containing the selected ink without a frame. Inspect the saved file. The basic example works without a package install. See [optional GSAP motion](web-motion.md#interrupt-and-reverse-a-transition).

Compare the same content, state, viewport and motion preference. Ask a fresh reader to locate the ink selection, predict what is saved and perform the task. Record the misunderstanding or extra navigation that would change the choice. Promote the winning structure in the destination project, remove comparison-only controls and repeat the task on that build. A single walkthrough is qualitative evidence.

## Sources

- [Frontend Design](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/frontend-design/SKILL.md), [Hallmark](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/SKILL.md) and [Taste Skill](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/skills/taste-skill/SKILL.md) informed the link between subject matter, available assets and structure.
- The comparison and refinement steps draw on [Emil Kowalski's prototypes](https://github.com/emilkowalski/skills/blob/8191efe18fc813cc77854c0b7dc10960d18130fa/skills/prototype/SKILL.md), [Impeccable](https://github.com/pbakaus/impeccable/blob/576d05a77ec2ef4751301f5d1d557880b3234391/.agents/skills/impeccable/SKILL.md) and [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/24355cfcc5296872bd9ebda9fe523f8b92230075/.claude/skills/ui-ux-pro-max/SKILL.md).
- [Dashboard Design](https://github.com/abdiraimov-otabek/dashboard-design-skill/blob/16253ae8fdb9a04c397baa3f58afc1de90b82d06/skills/dashboard-design/SKILL.md) informed the comparison-period and missing-data checks.
