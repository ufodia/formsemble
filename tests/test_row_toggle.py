"""Exercise the same keyboard path against four simulated persistence outcomes."""
import os
from pathlib import Path
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/formsemble/scripts/row_toggle.js"


@unittest.skipUnless(os.environ.get("FORMSEMBLE_TEST_CHROME") == "1", "opt-in local Chrome test")
class RowToggleTests(unittest.TestCase):
    def test_focus_and_optimistic_state_can_hide_a_missing_or_misdirected_write(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page(offline=True)
            source = SCRIPT.read_text(encoding="utf-8")
            # Only the intercepted fixture can answer. Navigation reads the stored flags again.
            saved = {}
            writes = []

            def respond(route):
                request = route.request
                if request.url == "https://list.test/" and request.method == "GET":
                    route.fulfill(content_type="text/html", body="""<!doctype html>
                      <button id="open">Preview A</button>
                      <button id="star" aria-pressed="SAVED_B">Star B</button>
                      <dialog><button>Close</button></dialog>
                      <script>
                        const modal = document.querySelector("dialog");
                        document.querySelector("#open").onclick = () => modal.showModal();
                        document.querySelector("#star").onclick = async event => {
                          event.target.setAttribute("aria-pressed", "true");
                          if (window.targets.length) {
                            await fetch("/save", {method:"POST", body:JSON.stringify(window.targets)});
                          }
                          document.body.dataset.done = "yes";
                        };
                      </script>""".replace("SAVED_B", str(saved["B"]).lower()))
                elif request.url == "https://list.test/save" and request.method == "POST":
                    writes.append(request.post_data_json)
                    for key in writes[-1]:
                        saved[key] = True
                    route.fulfill(status=204)
                elif request.url == "https://list.test/flags" and request.method == "GET":
                    route.fulfill(json=list(saved.items()))
                else:
                    route.abort()

            page.route("**/*", respond)
            for targets, expected in [([], "unchanged"), (["A"], "other_only"),
                                      (["B", "A"], "also_others"), (["B"], "target_only")]:
                with self.subTest(targets=targets):
                    saved.update(A=False, B=False)
                    writes.clear()
                    page.goto("https://list.test/")
                    before = page.evaluate("async () => (await fetch('/flags')).json()")
                    page.evaluate("keys => {window.targets = keys}", targets)
                    page.keyboard.press("Tab")
                    page.keyboard.press("Enter")
                    page.wait_for_selector("dialog[open]")
                    page.keyboard.press("Escape")
                    page.wait_for_selector("dialog", state="hidden")
                    self.assertTrue(page.locator("#open").evaluate("el => el.matches(':focus')"))
                    page.keyboard.press("Tab")
                    self.assertTrue(page.locator("#star").evaluate("el => el.matches(':focus')"))
                    page.keyboard.press("Space")
                    page.wait_for_selector("body[data-done=yes]")
                    self.assertEqual(page.locator("#star").get_attribute("aria-pressed"), "true")
                    page.reload()
                    self.assertEqual(page.locator("#star").get_attribute("aria-pressed"), str("B" in targets).lower())
                    page.add_script_tag(content=source)
                    result = page.evaluate("""async before => {
                      const after = await (await fetch("/flags")).json();
                      return checkRowToggle("B", before, after.reverse());
                    }""", before)
                    self.assertEqual(result, {"status": expected, "targetChanged": "B" in targets,
                                              "otherChanges": int("A" in targets)})
                    self.assertEqual(writes, [targets] if targets else [])

    def test_invalid_or_unmatched_snapshots_return_no_verdict_or_identifiers(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page(offline=True)
            page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
            rows = [["private", True], ["B", False]]
            for invalid in (None, [], rows[:1], rows + [["C", True]], [rows[0], rows[0]],
                            [rows[0], ["C", True]], [rows[0], ["B", 1]], [rows[0], ["", False]]):
                for pair in ([invalid, rows], [rows, invalid]):
                    result = page.evaluate("pair => checkRowToggle('B', ...pair)", pair)
                    self.assertEqual(result, {"status": "incomplete"})
            self.assertEqual(page.evaluate("rows => checkRowToggle('absent', rows, rows)", rows),
                             {"status": "incomplete"})
            off = page.evaluate("rows => checkRowToggle('private', rows, [['B', false], ['private', false]])", rows)
            self.assertEqual(off, {"status": "target_only", "targetChanged": True, "otherChanges": 0})
