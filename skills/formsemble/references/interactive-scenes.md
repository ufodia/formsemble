# Build an interactive 3D explanation

Choose a moment when changing perspective or manipulating an object answers a real question. Sketch its decisive frame first. Set a focal silhouette, the light direction, the color that carries meaning and the space for the task. Check that the answer survives a small still and a text description. For atmospheric shaders or a scroll sequence, use [web motion](web-motion.md).

## Run Rising water

Copy the three files in [scene-starter](../assets/scene-starter/) into an empty working directory outside the installed skill. Run these commands there for the full demo and open [the local page](http://127.0.0.1:8765/). Use `py -3` on Windows if needed.

```sh
npm install --no-save --ignore-scripts --no-audit --no-fund three@0.187.0
python3 -m http.server 8765 --bind 127.0.0.1
```

The [page](../assets/scene-starter/index.html) uses a local Three.js ES module. Its [scene code](../assets/scene-starter/basin.js) draws an interactive overhead map with Canvas 2D even when that module or WebGL 2 is unavailable. HTML carries the explanation without scripting. In a bundled application use the project's compatible locked `three` dependency and dynamic `import("three")`. Ship only the required build output and preserve the dependency's MIT notice.

Raise the water with touch or the arrow keys. Compare the illuminated slopes with the flat map using **View from above**. A single grid of 96 × 96 synthetic elevations drives the two views and the accessible slider value. The displayed percentage counts samples strictly below the selected height. At 0, 25 and 70 metres expect 0%, 38% and 82%. This simple level plane can fill disconnected hollows. Use it for illustration only.

## Adapt a scene

- Bind the native control and the alternative view to the same underlying state. Keep its units, selected part and consequence available without a drag gesture or color discrimination. For a parts viewer, pair canvas picking with a keyboard-accessible parts list and check selection in both directions.
- For a supplied glTF or GLB, inspect model rights, scale, up axis, pivot, bounds, materials and animation clips. Fit the camera to the selected object at the narrowest aspect. Match loaders and any required decoders to the project's Three.js version and serve approved assets locally. Simulate a missing model or late load after navigation. Preserve the useful fallback and release resources for abandoned loads.
- Set the budget from the real device and task. This sample caps the drawing buffer at 1200 × 1000 and pixel ratio at 2. It uses three meshes, no external textures and no idle animation. Render on invalidation. For continuous motion, add pause, hidden/offscreen handling and a reduced-motion end state before extending the sequence.
- Inspect `renderer.info.render` after a representative frame. Compare calls, triangles, buffer dimensions and a measured interaction trace under the same conditions. Lower resolution to test fill cost, simplify geometry for vertex cost or instance repeated parts for submission cost. Recheck image quality and the task after each change.

## Replay before handoff

Try keyboard and touch, reduced motion, narrow resize and normal scrolling. Block the module, disable GPU access, then lose and restore the context during a selection. Check that the number and control still work. Reopen the route and verify one update per input. Disconnect observers, cancel pending frames and release owned geometry, materials, textures and renderer on teardown. Check repeated mounts for accumulating resources. A desktop viewport emulation leaves real-device timing unverified.

The composition exercise draws on [Anthropic Canvas Design](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/canvas-design/SKILL.md). Performance checks draw on [CloudAI-X Three.js skills](https://github.com/CloudAI-X/threejs-skills/blob/0e181866f095b5f06d005133876e926515390d95/skills/threejs-performance/SKILL.md). See the Three.js manuals on [on-demand rendering](https://github.com/mrdoob/three.js/blob/r187/manual/pages/rendering-on-demand.html) and [resource cleanup](https://github.com/mrdoob/three.js/blob/r187/manual/pages/cleanup.html).
