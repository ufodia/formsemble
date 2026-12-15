# A repeatable visual identity

Open [Print Studio](../assets/print-studio.html) in a browser. This single HTML file works offline with no packages or fonts to fetch. It starts paused. Choose a study, palette and seed, then drag **Loop position** to inspect a frame. **Export SVG** stops playback and saves the current frame as vector geometry. The SVG has no script, font or external resource dependency.

## Choose a visual rule

- **Orbit** places tilted elliptical sections around a ring. Change the twist count for a different silhouette. Check the negative space inside the ring at the intended display size.
- **Strata** draws successive Bézier profiles under a sun. Adjust the peak and horizon in tandem. Use this as an abstract landscape. Do not imply measured data.
- **Bloom** varies the distance and curvature of radial petals. Check the dense center and thin strokes at small sizes. Lower the density for small avatars or marks.

For a series, hold the ink and study constant. Assign a seed per edition and vary one parameter at a time. For a product-specific identity, replace geometry or colors with a rule grounded in its subject. Inspect a real instance next to its headline and action, with a stable intrinsic size. Use empty alt text for purely decorative images. Provide the meaning in text if a graphic is informative.

## Reproduce a frame

Keep the generator revision and five numeric settings. A link fragment such as `#study=1&ink=2&seed=317&density=80&phase=120` restores a composition on another copy of the same file. Share the fragment or exported SVG, keeping local file paths private. The SVG's metadata includes the settings. Study and ink indexes start at zero. The seed ranges from 0 to 9999, density from 24 to 144 and phase from 0 to 359 degrees.

For automation, call `svgAt({study:1, ink:2, seed:317, density:80, phase:120})` in the loaded studio with validated settings. To sample a loop with N frames use `phase = 360 * i / N` for `0 <= i < N`. Each frame is computed directly. Check that seeking away and back produces the same geometry. Inspect the wrap and the static frame separately. Keep motion optional and avoid animating dense paths on constrained devices without measuring the actual target.

The design draws on [seeded exploration in Algorithmic Art](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/algorithmic-art/SKILL.md) and [frame selection in Generative Illustration](https://github.com/iart-ai/generative-illustration-skills/blob/0663e9c405ebb3d9f06bdfbe212ab977a096ddd5/skills/generative-illustration/SKILL.md). The geometry, interface and export code are original.
