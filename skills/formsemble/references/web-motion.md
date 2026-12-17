# WebGL and motion starter

Use the [runnable starter](../assets/motion-starter/index.html) when motion clarifies a change, helps explain the product, or expresses an agreed creative direction. Start with one sequence on a representative screen. Select and adapt the relevant source files in the project rather than making the demo its design system.

## Run the example

Serve the [motion-starter folder](../assets/motion-starter/) on the loopback interface. Run this from the folder and open `http://127.0.0.1:8765/` in a browser.

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Use `py -3` if that is the host's Python command. The example has no JavaScript package or CDN dependency. Copy its associated files together and inspect the running copy after changes.

| Open | Runnable workflow | Adapt |
|---|---|---|
| [index.html](../assets/motion-starter/index.html) | Procedural WebGL, a staggered entrance, a section reveal, and native disclosure feedback | Use one visual signature and keep the primary action available from first paint. |
| [image.html](../assets/motion-starter/image.html) | DOM-backed WebGL image plane and a shared-element route transition | Keep the source image, dimensions, and alternative text. Use an appropriately licensed same-origin or CORS-enabled image. |
| [story.html](../assets/motion-starter/story.html) | Native-scroll chapters with one progress value driving a WebGL highlight and a visual progress cue | Put the complete explanation in HTML. Scope the sticky scene and progress to the relevant section. |

### Keep slow scenes usable

The three examples ask the browser to decline WebGL when it reports a major performance caveat. If it declines, the existing artwork and links still work. If a running scene stalls, the starter measures visible animation callbacks before clamping the simulation clock.

1. Four consecutive gaps above 90 ms halve each drawing dimension. The canvas keeps its CSS size and draws about one quarter as many pixels.
2. Four more consecutive slow gaps at that resolution stop rendering and reveal the artwork underneath. The chapter layout stays in place. If the pause button had focus, the caption receives it. The scene stays static for this mount.
3. A timely callback, pause, visibility change or motion preference change breaks the streak. Test resuming after a long pause. Confirm that the first callback back starts a fresh sample.

These thresholds belong to this decorative example. Callback gaps can reflect other work on the page. Compare the same section, scroll position and device before changing a real scene's resolution. Recheck the image, the next chapter link, keyboard focus and reduced motion. A steady callback rate after switching to a poster does not measure shader speed.

The independent implementation draws on [Meng To's scene profiling guidance](https://github.com/MengTo/Skills/blob/30252786b11773f8249648198b13e3a5cdf2c408/agent-skills/game-development/optimize-threejs-games/SKILL.md) and [React Three Fiber's adaptive performance examples](https://github.com/pmndrs/react-three-fiber/blob/d23a8b4b6415ba8df3516a37d379c076c5343e28/docs/advanced/scaling-performance.mdx). The starter uses native browser APIs.

### Shared-element handoff

Open **Follow the drainage** in the field guide and activate **View the drainage map**. The thumbnail and the destination media have the same unique `view-transition-name` in [transitions.css](../assets/motion-starter/transitions.css). Both documents opt into cross-document transitions. The browser runs the handoff on a supported same-origin navigation and the same link works without that enhancement. Keep direct URLs, Back, modified link activation, and direct keyboard navigation working. If multiple thumbnails share a destination role, assign the shared name to the actual departing and arriving pair only.

An image plane uploads the underlying `[data-plane-image]` into WebGL and overlays the canvas within the same figure. Check that the original image stays visible before texture upload, after an upload failure or context loss, and under reduced motion.

### Scroll-driven sequence

Start **Read the chapters** and move from the ridge through the valley to the outlet. One progress value drives both the shader highlight and progress cue. Its stops follow reachable native chapter anchors, including the viewport's last scroll position when a final anchor cannot reach the top. Adapt the stops against the content's actual reading sequence. Native scrolling and fragment links remain available. In a framework, use its existing layout and lifecycle hooks and reuse one scroll driver for synchronized effects. Avoid delaying access to prose or controls until an animation reaches its final frame.

## Interrupt and reverse a transition

Make the state change immediately. Give the animation one job, such as showing which object acquired a frame. Keep frequent, time-sensitive input immediate. Prefer a CSS transition for a simple reversible change. For a coordinated sequence, reuse one playhead. Assign each animated property to one owner. Start the reverse from the current position. Check that closing a half-open view, changing route, or switching motion preference also cancels pending callbacks and restores the right focus.

In a [working copy of the layout lab](web-composition.md#run-the-comparison), the basic controls change instantly. To try the optional version, run these commands inside the copy and open [the GSAP example](http://127.0.0.1:8765/?motion=gsap).

```sh
npm install --no-save --ignore-scripts --no-audit --no-fund gsap@3.15.1
python3 -m http.server 8765 --bind 127.0.0.1
```

[motion.mjs](../assets/layout-lab/motion.mjs) takes the root, GSAP and ScrollTrigger as arguments. Call it after binding the real controls. Retain its returned disposer and call it on unmount. In an application use the host's compatible GSAP modules. The sample imports dependencies locally only for the optional preview. Check the [GSAP license](https://gsap.com/standard-license/) for distribution.

1. At a narrow width, scroll the print into view and back. The mount follows the scroll position over 16 CSS pixels of travel. Switch layouts, resize and verify the start and end positions. Recalculate trigger geometry after late font or image changes that move the section.
2. Press **Preview frame** twice during its 320 ms transition. Check that the outline reverses smoothly and reaches zero. Press again and switch to reduced motion during playback. The pressed state and full frame must agree immediately. Verify that saving the PNG still works.
3. Disable reduced motion and remount. Check the number of active triggers owned by this component. This example contributes one when enabled and zero when disabled or disposed. Other page animations must keep working.

For site navigation, reserve directional movement for a meaningful sequence, such as forward and back in an ordered journey. For a tab change, a short crossfade or immediate replacement can preserve place. Exercise native Back, focus, interruption and changed content under both motion preferences.

Further reading includes [GSAP media contexts](https://gsap.com/docs/v3/GSAP/gsap.matchMedia()/), [ScrollTrigger](https://github.com/greensock/gsap-skills/blob/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-scrolltrigger/SKILL.md), [Emil Kowalski on interrupting UI](https://github.com/emilkowalski/skills/blob/8191efe18fc813cc77854c0b7dc10960d18130fa/skills/interrupt-ui/SKILL.md) and [Vercel's view transitions](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/react-view-transitions/SKILL.md).

## Adapt the sequence

| Need | Starting point | Check in the product |
|---|---|---|
| Establish the first reading order | Stagger the opening copy and keep the primary action immediately usable | The layout makes sense before JavaScript and during the entrance |
| Explain a progression | Use a reveal that plays when its section enters the viewport | Scrolling, tabbing to a control, or following a fragment still reaches visible content |
| Acknowledge an action | Transition the control and show the native disclosure or state change | Keyboard, touch, and pointer all receive a clear state change |
| Illustrate a visual concept | Start with the shader and a static composition at the same size | Text remains legible, the page still makes sense with WebGL unavailable, and a narrow viewport holds up |
| Animate an existing image | Add a restrained shader effect over the image plane and keep the original image in the figure | Motion and resize stay in register with the image and leave its equivalent content accessible |
| Preserve place between documents | Use a named shared image or control between two real routes | The next page loads directly, Back works, and unsupported or reduced-motion browsers navigate normally |
| Explain chapters in spatial context | Pass one section progress value to the scene and its related UI cue | Chapter links and reading order work independently of GPU access and animation |

Keep meaning and interactive hit areas in HTML. Preserve the document's native scrolling and focus order. For a decorative scene, keep the canvas out of the accessibility tree and use the static background underneath it. For informative visuals, supply the equivalent explanation in the DOM.

Prefer `transform` and `opacity` for short UI transitions. Keep a documented end state under reduced motion. Continuous decorative motion needs a reachable pause control. Pause work offscreen and when the document is hidden. Bound device-pixel ratio, dispose of browser listeners and GPU resources on unmount in an application, and plan for context loss. For route changes in an existing framework, initialize from the route lifecycle and remove the old scene before mounting the next. Reuse the existing motion system where the project has one.

Replay normal motion, reduced motion, pause/resume, and the no-WebGL path. Check keyboard visits, direct fragment links, and a narrow viewport. Compare the rendered scene before and after a chapter change. Confirm a shared-element transition actually began in an engine that supports it; reaching the next URL alone verifies only navigation. For a sustained scene, add a named [browser performance sample](browser-audit.md) where that scene is visible. Record observed frames with the test environment.

The starter is an original native implementation. Design inspiration came from the upstream [Awwwards WebGL reference](https://github.com/juliobsz/skills/blob/65131d38dc5206b7cac77464fe98b40137d1a5fc/awwwards/references/webgl.md) and [motion reference](https://github.com/juliobsz/skills/blob/65131d38dc5206b7cac77464fe98b40137d1a5fc/awwwards/references/motion.md).
