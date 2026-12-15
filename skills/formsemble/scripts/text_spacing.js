// Select a stable light-DOM component, run this snippet, then await checkTextSpacing($0).
async function checkTextSpacing(root) {
  if (!(root instanceof HTMLElement) || !document.body?.contains(root) || !document.head) {
    throw new TypeError("Select an HTML component in the current document body.");
  }
  const result = { status: "not-tested", checked: 0, blocked: [], newClipping: [], existingClipping: [] };
  if (root.getElementsByTagName("*").length > 499) {
    throw new RangeError("Select a smaller component (500 elements or fewer).");
  }
  const nodes = [root, ...root.querySelectorAll("*")];
  const focus = document.activeElement;
  const positions = new Map();
  for (let parent = root.parentElement; parent; parent = parent.parentElement) {
    positions.set(parent, [parent.scrollLeft, parent.scrollTop]);
  }

  // Structural selectors keep IDs, class names and content out of the probe.
  function selector(node) {
    let path = "";
    while (node !== document.body) {
      let index = 1;
      for (let prev = node.previousElementSibling; prev; prev = prev.previousElementSibling) index++;
      path = " > :nth-child(" + index + ")" + path;
      node = node.parentElement;
    }
    return "body" + path;
  }

  function visible(node) {
    return node.getClientRects().length && getComputedStyle(node).visibility === "visible";
  }

  function clipping() {
    const boxes = [];
    nodes.forEach((node, index) => {
      if (!(node instanceof HTMLElement) || !visible(node)) return;
      const css = getComputedStyle(node);
      for (const [axis, size] of [["x", "Width"], ["y", "Height"]]) {
        if (!["hidden", "clip"].includes(css.getPropertyValue("overflow-" + axis))) continue;
        if (node["scroll" + size] > node["client" + size] + 1) boxes.push({ index, axis });
      }
    });
    return boxes;
  }

  const targets = [];
  const rules = [];
  nodes.forEach((node, index) => {
    if (!(node instanceof HTMLElement) || !visible(node)) return;
    positions.set(node, [node.scrollLeft, node.scrollTop]);
    const paragraph = node.localName === "p";
    if (!paragraph && !Array.from(node.childNodes).some(n => n.nodeType === 3 && /\S/.test(n.data))) return;
    const css = getComputedStyle(node);
    const size = parseFloat(css.fontSize);
    if (!(size > 0)) return;
    const ratios = { "line-height": 1.5, "letter-spacing": 0.12, "word-spacing": 0.16 };
    if (paragraph) ratios["margin-block-end"] = 2;
    const declarations = Object.entries(ratios).map(([property, ratio]) => {
      const current = parseFloat(css.getPropertyValue(property)) || 0;
      return property + ":" + Math.max(current, ratio * size) + "px !important";
    });
    targets.push({ node, index, ratios });
    rules.push(selector(node) + "{" + declarations.join(";") + "}");
  });
  if (!targets.length) return result;
  const before = clipping();
  const style = document.createElement("style");
  style.textContent = rules.join("\n");
  try {
    // Read synchronously to avoid leaving a test style active during user input.
    document.head.append(style);
    if (!style.sheet || style.sheet.disabled) {
      result.blocked = targets.map(target => target.index);
      return result;
    }
    for (const { node, index, ratios } of targets) {
      const css = getComputedStyle(node);
      const size = parseFloat(css.fontSize);
      const applied = visible(node) && size > 0 && Object.entries(ratios).every(([property, ratio]) =>
        parseFloat(css.getPropertyValue(property)) >= ratio * size - 0.01);
      if (applied) result.checked++;
      else result.blocked.push(index);
    }
    if (!result.checked) return result;
    result.status = result.blocked.length ? "incomplete" : "measured";
    result.existingClipping = before;
    result.newClipping = clipping().filter(box =>
      !before.some(old => box.index === old.index && box.axis === old.axis));
    return result;
  } finally {
    style.remove();
    void root.offsetHeight;
    if (focus?.isConnected && focus !== document.activeElement) focus.focus({ preventScroll: true });
    for (const [node, [left, top]] of positions) {
      if (node.isConnected && (node.scrollLeft !== left || node.scrollTop !== top)) {
        node.scrollTo({ left, top, behavior: "instant" });
      }
    }
  }
}
