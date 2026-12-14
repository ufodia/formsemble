"""Optional, local-only Chrome checks for the DevTools target sampler."""
import os
from pathlib import Path
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/formsemble/scripts/target_watch.js"


@unittest.skipUnless(os.environ.get("FORMSEMBLE_TEST_CHROME") == "1", "opt-in local Chrome test")
class TargetWatchTests(unittest.TestCase):
    def test_transparent_overlay_and_moving_control(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page(offline=True, viewport={"width": 360, "height": 640})
            page.set_content("""<!doctype html>
                <button><span>Save</span></button>
                <aside hidden style="position:fixed;inset:0;opacity:0"></aside>""")
            page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
            result = page.evaluate("""async () => {
              const button = document.querySelector("button");
              const overlay = document.querySelector("aside");
              const next = () => new Promise(resolve => requestAnimationFrame(resolve));
              const pending = watchTarget(button);
              overlay.hidden = false;
              await next();
              overlay.hidden = true;
              button.style.marginLeft = "120px";
              await next();
              button.style.display = "none";
              await next();
              button.style.display = "block";
              button.style.transform = "translateY(800px)";
              await next();
              button.replaceWith(button.cloneNode(true));
              return pending;
            }""")
            self.assertEqual(result["status"], "detached")
            self.assertEqual([row["state"] for row in result["changes"]],
                             ["hit", "blocked", "hit", "empty", "outside"])
            page.locator("button").evaluate("el => el.removeAttribute('style')")
            stable = page.locator("button").evaluate("el => watchTarget(el, 500)")
            self.assertEqual(stable["status"], "ok")
            self.assertEqual([row["state"] for row in stable["changes"]], ["hit"])
            self.assertGreater(stable["samples"], 1)
