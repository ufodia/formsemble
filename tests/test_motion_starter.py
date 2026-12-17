"""Exercise the real story and controls with deterministic frames and a GPU stub."""
import os
from pathlib import Path
import unittest


STORY = Path(__file__).resolve().parents[1] / "skills/formsemble/assets/motion-starter/story.html"

# Keep the starter's rendering and lifecycle code. Only the clock and WebGL driver
# are synthetic, so these checks work on hosts without hardware acceleration.
DRIVER = """
window.pending = new Map();
let serial = 0, now = 0;
window.requestAnimationFrame = fn => { pending.set(++serial, fn); return serial; };
window.cancelAnimationFrame = id => pending.delete(id);
window.advance = gaps => {
  for (const gap of gaps) {
    now += gap;
    const batch = [...pending.values()];
    pending.clear();
    for (const fn of batch) fn(now);
  }
  const canvas = document.querySelector('canvas');
  return [canvas.width, canvas.height];
};
window.geometry = () => {
  const art = document.querySelector('.terrain-art');
  return [art.clientWidth, art.clientHeight, ...Array.from(
    document.querySelectorAll('.story-chapter'), chapter => chapter.offsetTop)];
};
HTMLCanvasElement.prototype.getContext = (kind, options) => {
  if (kind !== 'webgl2') return null;
  window.caveat = options.failIfMajorPerformanceCaveat;
  const noop = () => {};
  return {
    createProgram: () => ({}), createShader: () => ({}), getUniformLocation: () => ({}),
    getShaderParameter: () => true, getProgramParameter: () => true,
    shaderSource: noop, compileShader: noop, attachShader: noop, linkProgram: noop,
    deleteShader: noop, deleteProgram: noop, useProgram: noop, drawArrays: noop,
    viewport: noop, uniform2f: noop, uniform1f: noop
  };
};
"""


@unittest.skipUnless(os.environ.get("FORMSEMBLE_TEST_CHROME") == "1", "opt-in local Chrome test")
class MotionStarterTests(unittest.TestCase):
    def test_story_adapts_only_to_sustained_slow_frames(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            for width in (390, 1280):
                with self.subTest(width=width):
                    page = browser.new_page(offline=True, reduced_motion="no-preference",
                                            viewport={"width": width, "height": 844})
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.set_default_timeout(5000)
                    page.add_init_script(DRIVER)
                    page.goto(STORY.as_uri() + "#chapters")
                    page.locator('figure[data-motion-state="running"]').wait_for()
                    self.check_story(page)
                    self.assertEqual(errors, [])
                    page.close()

    def check_story(self, page):
        def frames(*gaps):
            return page.evaluate("gaps => advance(gaps)", gaps)

        toggle = page.get_by_role("button", name="Pause motion")
        geometry = page.evaluate("geometry()")
        full = frames(16)
        self.assertEqual(frames(120, 16, 90, 120, 120, 120), full)
        toggle.click()
        self.assertEqual(page.evaluate("pending.size"), 0)
        toggle.click()
        # A long pause must not count as a slow frame or preserve an old streak.
        self.assertEqual(frames(3000, 120, 120, 120), full)
        half = [size // 2 for size in full]
        self.assertEqual(frames(120), half)
        self.assertEqual(page.evaluate("geometry()"), geometry)
        self.assertEqual(frames(120, 120, 120), half)
        toggle.focus()
        frames(120)
        self.assertEqual(page.evaluate("pending.size"), 0)
        still = page.locator('figure[data-webgl-state="fallback"][data-motion-state="static"]')
        self.assertTrue(still.is_visible())
        self.assertTrue(toggle.is_hidden())
        self.assertEqual(page.evaluate("document.activeElement.localName"), "figcaption")
        self.assertEqual(page.evaluate("geometry()"), geometry)
        page.get_by_role("link", name="Next chapter · The valley").click()
        self.assertEqual(page.evaluate("location.hash"), "#valley")
        self.assertTrue(page.evaluate("window.caveat"))
