# WebGL and motion starter

Use the [runnable starter](../assets/motion-starter/index.html) when motion clarifies a change, helps explain the product, or expresses an agreed creative direction. Start with one sequence on a representative screen. Select and adapt the relevant source files in the project rather than making the demo its design system.

## Run the example

Serve the [motion-starter folder](../assets/motion-starter/) on the loopback interface. Run this from the folder and open `http://127.0.0.1:8765/` in a browser.

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Use `py -3` if that is the host's Python command. The example has no JavaScript package or CDN dependency. Copy its associated files together and inspect the running copy after changes.

Open the root route for a procedural canvas, or [image.html](../assets/motion-starter/image.html) for a WebGL image plane. In the latter, `[data-plane-image]` marks the underlying image. Adapt its source, descriptive alternative text, and dimensions with the image. Keep the image available before texture loading, after context loss, and under reduced motion. Use an appropriately licensed same-origin or CORS-enabled image and verify the fallback when texture upload fails.

## Adapt the sequence

| Need | Starting point | Check in the product |
|---|---|---|
| Establish the first reading order | Stagger the opening copy and keep the primary action immediately usable | The layout makes sense before JavaScript and during the entrance |
| Explain a progression | Use a reveal that plays when its section enters the viewport | Scrolling, tabbing to a control, or following a fragment still reaches visible content |
| Acknowledge an action | Transition the control and show the native disclosure or state change | Keyboard, touch, and pointer all receive a clear state change |
| Illustrate a visual concept | Start with the shader and a static composition at the same size | Text remains legible, the page still makes sense with WebGL unavailable, and a narrow viewport holds up |
| Animate an existing image | Add a restrained shader effect over the image plane and keep the original image in the figure | Motion and resize stay in register with the image and leave its equivalent content accessible |

Keep meaning and interactive hit areas in HTML. Preserve the document's native scrolling and focus order. For a decorative scene, keep the canvas out of the accessibility tree and use the static background underneath it. For informative visuals, supply the equivalent explanation in the DOM.

Prefer `transform` and `opacity` for short UI transitions. Keep a documented end state under reduced motion. Continuous decorative motion needs a reachable pause control. Pause work offscreen and when the document is hidden. Bound device-pixel ratio, dispose of browser listeners and GPU resources on unmount in an application, and plan for context loss. For route changes in an existing framework, initialize from the route lifecycle and remove the old scene before mounting the next. Reuse the existing motion system where the project has one.

Replay normal motion, reduced motion, pause/resume, and the no-WebGL path. Test a keyboard visit and a narrow viewport. For a sustained scene, add a named [browser performance sample](browser-audit.md) where that scene is visible. Record observed frames with the test environment.

The starter is an original native implementation. Design inspiration came from the upstream [Awwwards WebGL reference](https://github.com/juliobsz/skills/blob/65131d38dc5206b7cac77464fe98b40137d1a5fc/awwwards/references/webgl.md) and [motion reference](https://github.com/juliobsz/skills/blob/65131d38dc5206b7cac77464fe98b40137d1a5fc/awwwards/references/motion.md).
