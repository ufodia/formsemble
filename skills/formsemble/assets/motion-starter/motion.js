"use strict";

const vertexSource = `#version 300 es
const vec2 corners[3] = vec2[3](vec2(-1.,-1.), vec2(3.,-1.), vec2(-1.,3.));
void main() {
  gl_Position = vec4(corners[gl_VertexID], 0., 1.);
}`;

const fragmentSource = `#version 300 es
precision highp float;
uniform vec2 uSize;
uniform float uTime;
uniform float uScroll;
uniform float uStory;
out vec4 color;

float ridge(vec2 point, vec2 center, vec2 shape) {
  vec2 offset = (point - center) * shape;
  return exp(-dot(offset, offset));
}

void main() {
  vec2 uv = gl_FragCoord.xy / uSize;
  vec2 p = (uv - .5) * vec2(uSize.x / uSize.y, 1.);
  p += vec2(.025 * sin(p.y * 12.), -.025 * sin(p.x * 15.));
  float elevation = ridge(p, vec2(-.28,.23), vec2(3.3,3.8));
  elevation += .83 * ridge(p, vec2(.31,.19), vec2(3.8,3.2));
  elevation += .45 * ridge(p, vec2(-.38,-.28), vec2(4.,4.3));
  elevation += .047 * sin(p.x * 15. + p.y * 3.) * sin(p.y * 12.);
  elevation -= .09 * p.y;

  float contour = elevation * 16.;
  float lineDistance = abs(fract(contour + .5) - .5);
  float line = 1. - smoothstep(.018, .05 + fwidth(contour), lineDistance);
  vec3 map = mix(vec3(.06,.19,.18), vec3(.51,.66,.34), clamp(elevation, 0., 1.));
  map = mix(map, vec3(.83,.89,.49), line * (.46 + .24 * elevation));

  float channelCenter = .19 * sin(p.y * 4.2 + .6) + .025 * sin(p.y * 19.);
  float channelDistance = abs(p.x - channelCenter);
  float stream = 1. - smoothstep(.004, .014, channelDistance);
  float ripple = smoothstep(.22, .85, sin(-p.y * 40. - uTime * 2.4 - uScroll * 1.9));
  map = mix(map, vec3(.23,.69,.68), stream * .65);
  map += stream * ripple * vec3(.04,.15,.18);
  if (uStory >= 0.) {
    float readingBand = 1. - smoothstep(.015, .15, abs(uv.y - (1. - uStory)));
    map = mix(map, vec3(.38,.92,.91), stream * readingBand * .9);
  }
  map *= 1. - .36 * smoothstep(.33, .72, length(p));
  color = vec4(map, 1.);
}`;

const imageSource = `#version 300 es
precision highp float;
uniform vec2 uSize;
uniform float uTime;
uniform float uScroll;
uniform float uImageAspect;
uniform sampler2D uImage;
out vec4 color;

void main() {
  float aspect = uSize.x / uSize.y;
  vec2 cover = min(vec2(aspect / uImageAspect, uImageAspect / aspect), 1.);
  vec2 uv = (gl_FragCoord.xy / uSize - .5) * cover * .975 + .5;
  float phase = uTime * 1.5 + uScroll * 3.4;
  uv += .005 * vec2(sin(12. * uv.y + phase), sin(10. * uv.x - phase));
  color = texture(uImage, uv);
}`;

function compile(gl, type, source) {
  const shader = gl.createShader(type);
  if (!shader) throw new Error("Shader allocation failed");
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
    gl.deleteShader(shader);
    throw new Error("Shader compilation failed");
  }
  return shader;
}

function createRenderer(canvas, image) {
  const gl = canvas.getContext("webgl2", {
    alpha: false, antialias: false, depth: false, powerPreference: "low-power",
    failIfMajorPerformanceCaveat: true,
  });
  if (!gl) return null;
  const program = gl.createProgram();
  if (!program) return null;
  const shaders = [];
  let texture;
  try {
    shaders.push(compile(gl, gl.VERTEX_SHADER, vertexSource));
    shaders.push(compile(gl, gl.FRAGMENT_SHADER, image ? imageSource : fragmentSource));
    for (const shader of shaders) gl.attachShader(program, shader);
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error("Program linking failed");
    if (image) {
      texture = gl.createTexture();
      if (!texture) throw new Error("Texture allocation failed");
      gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      if (gl.getError() !== gl.NO_ERROR) throw new Error("Texture upload failed");
    }
  } catch {
    if (texture) gl.deleteTexture(texture);
    gl.deleteProgram(program);
    return null;
  } finally {
    for (const shader of shaders) gl.deleteShader(shader);
  }

  const boardSize = gl.getUniformLocation(program, "uSize");
  const phase = gl.getUniformLocation(program, "uTime");
  const scroll = gl.getUniformLocation(program, "uScroll");
  const story = gl.getUniformLocation(program, "uStory");
  const imageAspect = image ? gl.getUniformLocation(program, "uImageAspect") : null;
  const imageSampler = image ? gl.getUniformLocation(program, "uImage") : null;
  return {
    draw(width, height, time, scrollPosition, storyPosition) {
      if (canvas.width !== width || canvas.height !== height) {
        canvas.width = width;
        canvas.height = height;
      }
      gl.viewport(0, 0, width, height);
      gl.useProgram(program);
      gl.uniform2f(boardSize, width, height);
      gl.uniform1f(phase, time);
      gl.uniform1f(scroll, scrollPosition);
      if (story !== null) gl.uniform1f(story, storyPosition);
      if (texture) {
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D, texture);
        gl.uniform1i(imageSampler, 0);
        gl.uniform1f(imageAspect, image.naturalWidth / image.naturalHeight);
      }
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    },
    dispose() {
      if (texture) gl.deleteTexture(texture);
      gl.deleteProgram(program);
    },
  };
}

function mountTerrain(figure) {
  const art = figure.querySelector(".terrain-art");
  const canvas = figure.querySelector("canvas");
  const image = figure.querySelector("[data-plane-image]");
  const toggle = figure.querySelector("[data-motion-toggle]");
  const story = figure.closest("[data-scroll-story]");
  const chapters = story ? [...story.querySelectorAll(".story-chapter")] : [];
  const events = new AbortController();
  const { signal } = events;
  const mediaQuery = "(prefers-reduced-motion: reduce)";
  let motionPreference = matchMedia(mediaQuery);
  let renderer;
  let frame;
  let lastTime;
  let slowFrames = 0;
  let resolution = 1;
  let elapsed = 0;
  let scrollPosition = 0;
  let chapterStops = [];
  let width = 0;
  let height = 0;
  let visible = !("IntersectionObserver" in window);
  let paused = false;
  let suspended = false;

  function draw() {
    if (!renderer || !width || !height || ((image || story) && motionPreference.matches)) return;
    if (story && (!visible || document.hidden || suspended)) return;
    // Bound both density and total raster work irrespective of the display DPR.
    const ratio = resolution * Math.min(devicePixelRatio, 1.5, Math.sqrt(500000 / (width * height)));
    const storyPosition = story && !motionPreference.matches ? scrollPosition : -1;
    renderer.draw(Math.max(1, Math.floor(width * ratio)), Math.max(1, Math.floor(height * ratio)), elapsed, scrollPosition, storyPosition);
  }

  function loop(timestamp) {
    if (motionPreference.matches || !visible || document.hidden || suspended || paused || !renderer) {
      update();
      return;
    }
    // Evaluate actual callback gaps before clamping the simulation clock.
    // One bad frame (or returning from a pause) shouldn't change the picture.
    const gap = lastTime === undefined ? 0 : timestamp - lastTime;
    slowFrames = gap > 90 && width > 0 && height > 0 ? slowFrames + 1 : 0;
    if (slowFrames >= 4) {
      slowFrames = 0;
      if (resolution === 1) {
        resolution = 0.5;
      } else {
        // Stay on the underlying artwork for this mount. Retrying on each
        // resize or preference change would repeatedly stall the page.
        resolution = 0;
        renderer.dispose();
        renderer = null;
        update();
        return;
      }
    }
    elapsed += Math.min(gap, 50) / 1000;
    lastTime = timestamp;
    draw();
    frame = requestAnimationFrame(loop);
  }

  function measureChapterStops() {
    if (chapters.length < 2) return;
    const inset = Number.parseFloat(getComputedStyle(chapters[0]).scrollMarginBlockStart) || 0;
    const lastScroll = document.documentElement.scrollHeight - innerHeight;
    const firstScroll = Math.max(0, Math.min(lastScroll, scrollY + story.getBoundingClientRect().top));
    chapterStops = chapters.map(chapter => {
      const target = scrollY + chapter.getBoundingClientRect().top - inset;
      return Math.max(firstScroll, Math.min(lastScroll, target));
    });
  }

  function readScroll() {
    if (chapterStops.length) {
      const nextChapter = chapterStops.findIndex(stop => scrollY + .5 < stop);
      if (nextChapter === -1) {
        scrollPosition = 1;
      } else if (nextChapter === 0) {
        scrollPosition = 0;
      } else {
        const start = chapterStops[nextChapter - 1];
        const end = chapterStops[nextChapter];
        const fraction = Math.max(0, (scrollY - start) / (end - start));
        scrollPosition = (nextChapter - 1 + fraction) / (chapterStops.length - 1);
      }
      figure.style.setProperty("--story-progress", scrollPosition);
      return;
    }
    const bounds = art.getBoundingClientRect();
    scrollPosition = Math.max(0, Math.min(1, (innerHeight - bounds.top) / (innerHeight + bounds.height)));
  }

  function update() {
    cancelAnimationFrame(frame);
    frame = undefined;
    lastTime = undefined;
    slowFrames = 0;

    const reduced = motionPreference.matches;
    figure.toggleAttribute("data-still-layout", resolution === 0 && !reduced);
    const animate = Boolean(renderer && !reduced && !paused && visible && !document.hidden && !suspended);
    figure.dataset.webglState = renderer && !((image || story) && reduced) ? "ready" : "fallback";
    figure.dataset.motionState = reduced ? "reduced" : paused ? "paused" : animate ? "running" : "static";
    const hideToggle = !renderer || reduced;
    if (hideToggle && document.activeElement === toggle) toggle.parentElement.focus({ preventScroll: true });
    toggle.hidden = hideToggle;
    toggle.setAttribute("aria-pressed", String(paused));

    if (reduced) {
      elapsed = 0;
      scrollPosition = 0;
    } else if (animate) {
      measureChapterStops();
      readScroll();
    }
    draw();
    if (animate) frame = requestAnimationFrame(loop);
  }

  function resize() {
    width = art.clientWidth;
    height = art.clientHeight;
    if (story && frame !== undefined) {
      measureChapterStops();
      readScroll();
    }
    draw();
  }

  function initialize() {
    try {
      const imageAvailable = !image || image.naturalWidth;
      const useWebGL = resolution > 0 && imageAvailable && !(motionPreference.matches && (image || story));
      renderer = useWebGL ? createRenderer(canvas, image) : null;
    } catch {
      renderer = null;
    }
    resize();
    update();
  }

  const intersection = "IntersectionObserver" in window && new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    update();
  });
  const resizing = "ResizeObserver" in window && new ResizeObserver(resize);
  if (intersection) intersection.observe(art);
  if (resizing) resizing.observe(art);
  if (resizing && story) resizing.observe(story);
  addEventListener("resize", resize, { signal });
  addEventListener("scroll", () => {
    if (frame !== undefined) readScroll();
  }, { passive: true, signal });
  document.addEventListener("visibilitychange", update, { signal });
  function updatePreference() {
    if ((image || story) && !renderer && !motionPreference.matches) initialize();
    else update();
  }
  function listenForPreference() {
    // Bind after the first rendered layout so this watcher sees live media changes.
    requestAnimationFrame(() => {
      if (signal.aborted) return;
      motionPreference = matchMedia(mediaQuery);
      motionPreference.addEventListener("change", updatePreference, { signal });
      if (motionPreference.matches !== (figure.dataset.motionState === "reduced")) updatePreference();
    });
  }
  toggle.addEventListener("click", () => {
    paused = !paused;
    update();
  }, { signal });
  canvas.addEventListener("webglcontextlost", (event) => {
    event.preventDefault();
    renderer = null;
    update();
  }, { signal });
  canvas.addEventListener("webglcontextrestored", initialize, { signal });
  addEventListener("pagehide", (event) => {
    suspended = true;
    update();
    if (event.persisted) return;
    if (resizing) resizing.disconnect();
    if (intersection) intersection.disconnect();
    renderer?.dispose();
    events.abort();
  }, { signal });
  addEventListener("pageshow", () => {
    if (!suspended) return;
    suspended = false;
    update();
  }, { signal });

  if (image && !image.complete) {
    image.addEventListener("load", initialize, { once: true, signal });
    update();
  } else {
    initialize();
  }
  if (document.readyState === "complete") listenForPreference();
  else addEventListener("load", listenForPreference, { once: true, signal });
}

document.querySelectorAll("[data-webgl-state]").forEach(mountTerrain);

// The section is always present. Intersection adds a short arrival transition
// rather than withholding content until script or a scroll gesture runs.
if ("IntersectionObserver" in window) {
  const reveals = new IntersectionObserver((entries, observer) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.dataset.reveal = "entered";
      observer.unobserve(entry.target);
    }
  }, { threshold: 0.15 });
  document.querySelectorAll("[data-reveal]").forEach(section => reveals.observe(section));
}
