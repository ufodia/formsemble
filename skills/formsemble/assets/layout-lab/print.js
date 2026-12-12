const inks = { cobalt: "#153eac", pine: "#135545", plum: "#682554" };
const paper = "#fff7e1";
const canvas = document.querySelector("canvas");
const frame = document.querySelector(".frame");
const save = document.querySelector(".save");
const statusLine = document.querySelector('[role="status"]');
let pendingExport = null;

function drawPrint(ink) {
  const ctx = canvas.getContext("2d");
  if (!ctx) return false;
  const colour = inks[ink];
  ctx.fillStyle = paper;
  ctx.fillRect(0, 0, 1200, 1500);

  ctx.save();
  ctx.beginPath();
  ctx.rect(68, 68, 1064, 1364);
  ctx.clip();
  ctx.fillStyle = "#ec5428";
  ctx.beginPath();
  ctx.arc(747, 488, 306, 0, Math.PI * 2);
  ctx.fill();

  // Each contour is a filled silhouette, occluding the previous one.
  // Vary the phase across the page so the ridges converge into dark seams.
  for (let row = 0; row < 94; row++) {
    const phase = row / 94;
    ctx.beginPath();
    ctx.moveTo(0, 1600);
    for (let x = 0; x <= 1200; x += 4) {
      const rise = 125 * Math.sin(x / 235 + 5 * phase - 1);
      const swell = 63 * Math.sin(x / 103 - 4 * phase);
      const ripple = 23 * Math.cos(x / 52 + phase * 9);
      ctx.lineTo(x, 558 + 1100 * phase + rise + swell + ripple);
    }
    ctx.lineTo(1200, 1600);
    ctx.closePath();
    ctx.fillStyle = row % 2 === 0 ? colour : paper;
    ctx.fill();
  }
  ctx.restore();
  canvas.setAttribute("aria-label", "A red sun over " + ink + " tidal ridges");
  return true;
}

function selectInk() {
  const current = document.querySelector('[name="ink"]:checked').value;
  const available = drawPrint(current);
  save.disabled = frame.disabled = !available;
  if (!pendingExport) {
    statusLine.textContent = available ? "" : "This browser could not draw the print.";
  }
}

for (const swatch of document.querySelectorAll('[name="ink"]')) {
  swatch.style.setProperty("--swatch", inks[swatch.value]);
  swatch.addEventListener("change", selectInk);
}
selectInk();

function changeLayout() {
  document.body.dataset.layout = document.querySelector('[name="layout"]:checked').value;
}
document.querySelector(".switch").addEventListener("change", changeLayout);
changeLayout();

frame.addEventListener("click", () => {
  const framed = document.body.toggleAttribute("data-framed");
  frame.setAttribute("aria-pressed", String(framed));
});

save.addEventListener("click", () => {
  if (pendingExport) return;
  const ink = document.querySelector('[name="ink"]:checked').value;
  save.setAttribute("aria-disabled", "true");
  statusLine.textContent = "Preparing a PNG with " + ink + " ink…";
  const job = {};
  pendingExport = job;

  function finish(blob) {
    // Ignore callbacks from a timed-out export after a retry.
    if (pendingExport !== job) return;
    clearTimeout(job.timeout);
    pendingExport = null;
    save.removeAttribute("aria-disabled");
    if (!blob) {
      statusLine.textContent = "The PNG could not be created. Try again.";
      return;
    }
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "tide-" + ink + ".png";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
    statusLine.textContent = "PNG prepared with " + ink + " ink.";
  }

  job.timeout = setTimeout(() => finish(null), 15000);
  try {
    canvas.toBlob(finish, "image/png");
  } catch {
    finish(null);
  }
});
