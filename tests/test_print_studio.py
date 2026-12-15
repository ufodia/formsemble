"""Exercise the actual, dependency-free file in local Chrome."""
import json
import os
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET


STUDIO = Path(__file__).resolve().parents[1] / "skills/formsemble/assets/print-studio.html"


@unittest.skipUnless(os.environ.get("FORMSEMBLE_TEST_CHROME") == "1", "opt-in local Chrome test")
class PrintStudioTests(unittest.TestCase):
    def setUp(self):
        from playwright.sync_api import sync_playwright
        driver = sync_playwright().start()
        self.addCleanup(driver.stop)
        browser = driver.chromium.launch(channel="chrome")
        self.addCleanup(browser.close)
        self.page = browser.new_page(offline=True, reduced_motion="reduce",
                                     viewport={"width": 320, "height": 740})
        self.page.set_default_timeout(5000)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.goto(STUDIO.as_uri())

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def svg(self):
        return self.page.locator("#art").inner_html()

    def test_replay_after_moving_and_export_with_controls(self):
        page = self.page
        self.assertEqual(page.evaluate("document.documentElement.scrollWidth"), 320)
        self.assertEqual(page.locator("#play").inner_text(), "Play loop")
        original = self.svg()
        page.locator("#next").click()
        self.assertNotEqual(original, self.svg())
        page.locator("#prev").click()
        self.assertEqual(original, self.svg())
        page.locator("#studies label").filter(has_text="Strata").click()
        page.locator("#inks label").filter(has_text="Porcelain").click()
        page.locator("#density").press("End")
        page.locator("#phase").press("Home")
        expected = self.svg()
        page.reload()
        self.assertEqual(expected, self.svg())
        with tempfile.TemporaryDirectory() as tmp:
            with page.expect_download() as request:
                page.locator("#export").click()
            download = request.value
            self.assertEqual(download.suggested_filename, "Strata-Porcelain-727-144-0.svg")
            target = Path(tmp) / "frame.svg"
            download.save_as(target)
            root = ET.parse(target).getroot()
            self.assertEqual(root.attrib["viewBox"], "0 0 960 960")
            self.assertEqual(len(root.findall(".//{*}path")), 144)
            recipe = json.loads(root.find("{*}metadata").text)
            self.assertEqual(recipe, dict(study=1, ink=2, seed=727, density=144, phase=0))
            self.assertTrue(all(el.tag.split("}")[-1] in
                                {"svg", "title", "metadata", "rect", "g", "path", "circle"}
                                for el in root.iter()))
        page.locator("#reset").click()
        self.assertEqual(original, self.svg())

    def test_seek_across_loop_and_reject_invalid_fragment(self):
        page = self.page
        original = self.svg()
        page.goto(STUDIO.as_uri() + "#study=9&seed=-1&ink=99&density=0&phase=na")
        page.reload()
        self.assertEqual(self.svg(), original)
        for study in range(3):
            recipe = dict(study=study, ink=1, seed=0, density=97, phase=27)
            first = page.evaluate("x => svgAt(x)", recipe)
            self.assertNotEqual(first, page.evaluate("x => svgAt({...x, phase: 122})", recipe))
            self.assertEqual(first, page.evaluate("x => svgAt(x)", recipe))
            wrap = page.evaluate("x => svgAt({...x, phase: 387})", recipe)
            self.assertEqual(first.split("</metadata>")[1], wrap.split("</metadata>")[1])
        page.locator("#play").click()
        page.wait_for_function("document.querySelector('#phase').value !== '36'")
        page.locator("#play").click()
        self.assertEqual(page.locator("#play").inner_text(), "Play loop")
