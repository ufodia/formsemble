const stage = document.querySelector("#stage");
const plan = document.querySelector("#plan");
const drawing = plan.getContext("2d");
const relief = document.querySelector("#relief");
const controls = document.querySelector("#controls");
const slider = document.querySelector("#height");
const view = document.querySelector("#view");
const level = document.querySelector("#level");
const coverage = document.querySelector("#coverage");
const size = plan.width;
const palette = ["#d9c78e", "#bfc477", "#99b86d", "#70a16d", "#438766",
  "#2a6952", "#355444", "#746958", "#a59479", "#d6ceb8", "#f8f4e9"];
const water = "#1675c8";

// Sample one fictional valley for both views. Rows run from back to front.
const samples = Array.from({ length: size * size }, (_, i) => {
  const x = (i % size) / (size - 1) * 2 - 1;
  const z = Math.floor(i / size) / (size - 1) * 2 - 1;
  const distance = x - 0.18 * Math.sin(4 * z);
  const ridge = Math.exp(-9 * (Math.abs(distance) - 0.66) ** 2);
  const peak = Math.exp(-2 * (z + 0.34 - x * 0.26) ** 2);
  const folds = Math.cos(11 * z + x * 5) * Math.cos(x * 9) * 7;
  const height = Math.max(0, Math.round(5 - z * 7 + ridge * (29 + 65 * peak) + folds));
  return { height, color: palette[Math.min(palette.length - 1, Math.floor(height / 10))] };
});

function mount() {
  if (!drawing) return () => {};
  const events = new AbortController();
  const { signal } = events;
  let scene;
  let showPlan = false;
  let frame = 0;

  function render() {
    frame = 0;
    const height = slider.valueAsNumber;
    let wet = 0;
    relief.hidden = !scene || showPlan;
    plan.hidden = !relief.hidden;
    view.hidden = !scene;
    view.textContent = showPlan ? "View in 3D" : "View from above";
    for (const [index, cell] of samples.entries()) {
      const flooded = cell.height < height;
      if (flooded) wet++;
      if (!plan.hidden) {
        drawing.fillStyle = flooded ? water : cell.color;
        drawing.fillRect(index % size, Math.floor(index / size), 1, 1);
      }
    }
    if (!relief.hidden) scene.draw(height);
    const percent = Math.round(wet / samples.length * 100);
    level.textContent = height + " m";
    slider.setAttribute("aria-valuetext", height + " metres, " + percent + "% of samples underwater");
    coverage.textContent = percent + "% of terrain samples underwater";
  }

  function invalidate() {
    if (!frame) frame = requestAnimationFrame(render);
  }

  function release() {
    scene?.dispose();
    scene = undefined;
  }

  function enable(THREE) {
    if (signal.aborted) return;
    const context = relief.getContext("webgl2", { alpha: true, antialias: true });
    if (!context || context.isContextLost()) return;
    scene = createRelief(THREE, context);
    invalidate();
  }

  slider.addEventListener("input", invalidate, { signal });
  view.addEventListener("click", () => {
    showPlan = !showPlan;
    invalidate();
  }, { signal });
  const resize = new ResizeObserver(invalidate);
  resize.observe(stage);
  stage.hidden = false;
  controls.hidden = false;
  render();

  relief.addEventListener("webglcontextlost", event => {
    event.preventDefault();
    if (document.activeElement === view) slider.focus();
    release();
    invalidate();
  }, { signal });

  import("./node_modules/three/build/three.module.js").then(THREE => {
    if (signal.aborted) return;
    relief.addEventListener("webglcontextrestored", () => enable(THREE), { signal });
    enable(THREE);
  }).catch(error => console.warn("Using the overhead map.", error));

  return () => {
    events.abort();
    resize.disconnect();
    cancelAnimationFrame(frame);
    release();
  };
}

function createRelief(THREE, context) {
  const renderer = new THREE.WebGLRenderer({ canvas: relief, context, alpha: true });
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-1.55, 1.55, 1.29, -1.29, 0.1, 16);
  camera.position.set(2.5, 3.4, 5);
  camera.lookAt(0, 0.28, 0);

  const terrain = new THREE.PlaneGeometry(2, 2, size - 1, size - 1);
  terrain.rotateX(-Math.PI / 2);
  const colors = new Float32Array(samples.length * 3);
  const swatch = new THREE.Color();
  samples.forEach(({ height, color }, index) => {
    terrain.attributes.position.setY(index, height / 135);
    swatch.set(color).toArray(colors, index * 3);
  });
  terrain.setAttribute("color", new THREE.BufferAttribute(colors, 3));
  const land = new THREE.Mesh(terrain, new THREE.MeshStandardMaterial({
    vertexColors: true, flatShading: true,
  }));
  // Close the cut edges of the terrain down to the base of the water.
  const edge = [];
  for (let i = 0; i < size - 1; i++) edge.push(i);
  for (let i = 1; i < size; i++) edge.push(i * size - 1);
  for (let i = 1; i < size; i++) edge.push(size * size - i);
  for (let i = size - 1; i > 0; i--) edge.push(i * size);
  const positions = terrain.attributes.position;
  const sides = new THREE.PlaneGeometry(1, 1, edge.length, 1);
  for (const [index, point] of [...edge, edge[0]].entries()) {
    const x = positions.getX(point);
    const z = positions.getZ(point);
    sides.attributes.position.setXYZ(index, x, positions.getY(point), z);
    sides.attributes.position.setXYZ(index + edge.length + 1, x, -0.08, z);
  }
  const walls = new THREE.Mesh(sides, new THREE.MeshStandardMaterial({
    color: 0x8f704d, flatShading: true, side: THREE.DoubleSide,
  }));
  // Leave a small gap between coplanar faces to avoid depth flicker.
  const lake = new THREE.Mesh(new THREE.BoxGeometry(2.001, 1, 2.001),
    new THREE.MeshStandardMaterial({ color: water }));
  const sun = new THREE.DirectionalLight(0xfff6db, 2.6);
  sun.position.set(-3, 4, 1);
  scene.add(land, lake, walls, sun, new THREE.HemisphereLight(0xeaf3ff, 0xe6cbaa, 1.8));

  return {
    draw(height) {
      const width = stage.clientWidth;
      if (!width) return;
      const pixels = Math.min(1200, Math.round(width * Math.min(devicePixelRatio, 2)));
      if (relief.width !== pixels) renderer.setSize(pixels, Math.round(pixels * 5 / 6), false);
      lake.scale.y = 0.08 + (height - 0.01) / 135;
      lake.position.y = lake.scale.y / 2 - 0.08;
      lake.visible = height > 0;
      renderer.render(scene, camera);
    },
    dispose() {
      for (const mesh of [land, lake, walls]) {
        mesh.geometry.dispose();
        mesh.material.dispose();
      }
      renderer.dispose();
    },
  };
}

let unmount = mount();
window.addEventListener("pagehide", () => unmount());
window.addEventListener("pageshow", event => {
  if (event.persisted) unmount = mount();
});
