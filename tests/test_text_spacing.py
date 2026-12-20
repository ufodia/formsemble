"""Opt-in Chrome fixtures for the scoped text spacing probe."""
import os
from pathlib import Path
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/formsemble/scripts/text_spacing.js"


@unittest.skipUnless(os.environ.get("FORMSEMBLE_TEST_CHROME") == "1", "opt-in local Chrome test")
class TextSpacingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        driver = sync_playwright().start()
        cls.addClassCleanup(driver.stop)
        cls.browser = driver.chromium.launch(channel="chrome")
        cls.addClassCleanup(cls.browser.close)
        cls.probe = "(" + SCRIPT.read_text(encoding="utf-8") + "\n)"

    def setUp(self):
        self.page = self.browser.new_page(offline=True, viewport={"width": 320, "height": 568})
        self.addCleanup(self.page.close)

    def test_distinguishes_new_and_existing_clipping_and_restores_view(self):
        page = self.page
        page.set_content("""<!doctype html>
          <style>
            body { height: 2000px }
            main { margin-top: 600px; max-height: 100px; overflow: auto }
            section { height: 250px }
            /* Allow for platform font descenders while retaining a 4px
               difference from the probe's 1.5 line height (30px). */
            p { margin: 0; font: 20px/26px monospace; overflow: hidden }
          </style>
          <main><section>
            <p style="height:26px">Private message</p>
            <p style="height:10px">Previously clipped</p>
            <p>Wrapping at 320 CSS pixels should be fine</p>
            <button>Next</button>
          </section></main>""")
        boxes = page.locator("p").evaluate_all(
            "ps => ps.map(p => [p.clientHeight, p.scrollHeight])"
        )
        self.assertEqual([scroll > height + 1 for height, scroll in boxes],
                         [False, True, False], boxes)
        self.assertGreater(boxes[2][0], 26, "the control must actually wrap")
        page.locator("button").focus()
        page.evaluate("window.scrollTo(0, 530); document.querySelector('main').scrollTop = 26")
        view = """() => [scrollY, document.querySelector('main').scrollTop,
            document.activeElement.localName, getComputedStyle(document.querySelector('p')).lineHeight,
            document.head.innerHTML, document.body.innerHTML]"""
        baseline = page.evaluate(view)
        result = page.locator("main").evaluate(self.probe)
        self.assertEqual(result["status"], "measured")
        self.assertEqual(result["checked"], 4)
        self.assertEqual(result["newClipping"], [{"index": 2, "axis": "y"}])
        self.assertEqual(result["existingClipping"], [{"index": 3, "axis": "y"}])
        self.assertNotIn("Private", str(result))
        self.assertEqual(page.evaluate(view), baseline)
        page.locator("p").first.evaluate("el => el.style.height = 'auto'")
        control = page.locator("main").evaluate(self.probe)
        self.assertEqual(control["status"], "measured")
        self.assertEqual(control["newClipping"], [])

    def test_spacing_can_clip_inside_a_wrapper_without_page_overflow(self):
        page = self.page
        page.set_content("""<!doctype html>
            <main style="font:20px monospace; overflow:clip; white-space:nowrap; width:10.5ch">
              <span>1234567890</span>
            </main>""")
        report = page.locator("main").evaluate(self.probe)
        self.assertEqual(report["newClipping"], [{"index": 0, "axis": "x"}])
        self.assertEqual(report["existingClipping"], [])
        self.assertEqual(page.evaluate("document.documentElement.scrollWidth"), 320)

    def test_cascade_block_and_partial_coverage(self):
        self.page.set_content("""<!doctype html><main>
          <p style="letter-spacing:0 !important">Blocked</p><div>Available</div>
          </main>""")
        main = self.page.locator("main")
        partial = main.evaluate(self.probe)
        self.assertEqual((partial["status"], partial["checked"], partial["blocked"]),
                         ("incomplete", 1, [1]))
        blocked = main.locator("p").evaluate(self.probe)
        self.assertEqual((blocked["status"], blocked["checked"], blocked["blocked"]),
                         ("not-tested", 0, [0]))
        self.assertEqual(self.page.locator("style").count(), 0)

    def test_csp_or_no_visible_text_cannot_pass(self):
        self.page.set_content("""<!doctype html>
          <meta http-equiv="Content-Security-Policy" content="style-src 'none'">
          <p>Details</p><section hidden>Hidden</section>""")
        for selector in ("p", "section"):
            with self.subTest(selector=selector):
                result = self.page.locator(selector).evaluate(self.probe)
                self.assertEqual(result["status"], "not-tested")
        self.assertEqual(self.page.locator("style").count(), 0)
