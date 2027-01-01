"""Optional, local-only Chrome checks for the DevTools target sampler."""
import os
from pathlib import Path
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/formsemble/scripts/target_watch.js"


@unittest.skipUnless(os.environ.get("FORMSEMBLE_TEST_CHROME") == "1", "opt-in local Chrome test")
class TargetWatchTests(unittest.TestCase):
    def test_tab_reaches_a_control_under_aria_hidden_before_and_after_repair(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            for width, reduced in ((390, True), (1366, False)):
                page = browser.new_page(offline=True, viewport={"width": width, "height": 780},
                                        reduced_motion="reduce" if reduced else "no-preference")
                for hidden in (True, False):
                    with self.subTest(width=width, hidden=hidden):
                        page.set_content("""<!doctype html><main aria-hidden="true">
                            <button aria-hidden="false" id="privateID">privateLabel</button>
                            <span aria-hidden="true">Decorative</span></main>""")
                        page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
                        page.evaluate("""hidden => {
                          if (!hidden) document.querySelector("main").removeAttribute("aria-hidden");
                          document.querySelector("button").onfocus = function () {
                            window.trace = watchTarget(this, 350, {ariaHidden:true});
                          };
                        }""", hidden)
                        page.keyboard.press("Tab")
                        result = page.evaluate("window.trace")
                        self.assertEqual(result["status"], "ok", result)
                        self.assertEqual([x["state"] for x in result["changes"]], ["hit"])
                        focus = result["focus"]
                        self.assertTrue(focus["startWithin"] and focus["endWithin"])
                        self.assertEqual(focus["status"], "ok")
                        self.assertEqual(focus["ariaHidden"], {"observed": hidden, "end": hidden})
                        self.assertNotIn("private", str(result))
                page.close()

    def test_aria_hidden_samples_follow_slots_and_distinguish_unobserved_focus(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page(offline=True)
            page.set_content('<x-panel><button>Save</button></x-panel><button aria-hidden="true">Other</button>')
            page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
            result = page.evaluate("""async () => {
              const root = document.querySelector("x-panel").attachShadow({mode:"open"});
              root.innerHTML = '<div aria-hidden="true"><slot></slot></div>';
              const [save, other] = document.querySelectorAll("button");
              save.focus();
              const watch = el => watchTarget(el, 450, {ariaHidden:true});
              const reports = [watch(save), watch(other)];
              root.firstChild.removeAttribute("aria-hidden");
              await Promise.all(reports);
              save.setAttribute("aria-hidden", "true");
              reports.push(watch(save));
              return Promise.all(reports);
            }""")
            self.assertEqual(result[0]["focus"]["ariaHidden"], {"observed": True, "end": False})
            self.assertEqual(result[1]["focus"]["ariaHidden"], {"observed": None, "end": None})
            self.assertEqual(result[2]["focus"]["ariaHidden"], {"observed": True, "end": True})

    def test_keyboard_dialog_focus_returns_or_falls_back_to_body(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            for restore in (True, False):
                with self.subTest(restore=restore):
                    page = browser.new_page(offline=True)
                    page.set_content("""<!doctype html><button id="privateID">Open</button>
                        <dialog><button>privateText</button></dialog>""")
                    page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
                    page.evaluate("""restore => {
                      const trigger = document.querySelector("button");
                      const dialog = document.querySelector("dialog");
                      trigger.onclick = () => {
                        window.trace = watchTarget(trigger, 1000, {focus:true, motion:true});
                        dialog.showModal();
                      };
                      if (!restore) dialog.onclose = () => trigger.blur();
                    }""", restore)
                    page.keyboard.press("Tab")
                    page.keyboard.press("Enter")
                    page.wait_for_function("document.querySelector('dialog button').matches(':focus')")
                    page.evaluate("""() => new Promise(done =>
                      requestAnimationFrame(() => requestAnimationFrame(() => done())))""")
                    page.keyboard.press("Escape")
                    result = page.evaluate("window.trace")
                    self.assertEqual(page.evaluate("document.activeElement.tagName"), "BUTTON" if restore else "BODY")
                    self.assertEqual(result["status"], "ok", result)
                    self.assertEqual(result["motion"]["status"], "ok")
                    self.assertEqual([item["state"] for item in result["changes"]], ["hit", "blocked", "hit"])
                    self.assertEqual(result["focus"], dict(status="ok", startWithin=True, endWithin=restore,
                                                           departures=1, returns=int(restore)))
                    self.assertNotIn("private", str(result))
                    page.close()

    def test_focus_within_shadow_tree_and_interrupted_sampling(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page(offline=True)
            page.set_content("<x-panel></x-panel><button>Outside</button>")
            page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
            report = page.evaluate("""async () => {
              const host = document.querySelector("x-panel");
              const root = host.attachShadow({mode:"open"});
              root.innerHTML = '<button>First</button><button>Second</button>';
              const [first, second] = root.children;
              const next = () => new Promise(requestAnimationFrame);
              const within = watchTarget(host, 700, {focus:true});
              const inner = watchTarget(first, 700, {focus:true});
              first.focus();
              await next();
              second.focus();
              await next();
              first.focus();
              await next();
              return Promise.all([within, inner]);
            }""")
            for count, result in zip((0, 1), report):
                # First arrival from outside never counts as a return.
                self.assertEqual(result["focus"], dict(status="ok", startWithin=False, endWithin=True,
                                                       departures=count, returns=count))
            for stop, status in (("blur", "ok"), ("hidden", "interrupted"), ("removed", "detached")):
                with self.subTest(stop=stop):
                    result = page.locator("x-panel").evaluate("""async (el, stop) => {
                      const trace = watchTarget(el, 350, {ariaHidden:true});
                      if (stop === "blur") document.hasFocus = () => false;
                      if (stop === "hidden") document.dispatchEvent(new Event("visibilitychange"));
                      if (stop === "removed") el.remove();
                      const report = await trace;
                      delete document.hasFocus;
                      return report;
                    }""", stop)
                    self.assertEqual(result["status"], status)
                    self.assertEqual(result["focus"]["status"], "incomplete")
                    self.assertIsNone(result["focus"]["endWithin"])
                    self.assertIsNone(result["focus"]["ariaHidden"]["end"])

    def test_opacity_timing_with_and_without_reduced_motion(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            for width, reduced in ((390, False), (390, True), (1366, False), (1366, True)):
                with self.subTest(width=width, reduced=reduced):
                    page = browser.new_page(offline=True, viewport={"width": width, "height": 780},
                                            reduced_motion="reduce" if reduced else "no-preference")
                    page.set_content("""<!doctype html>
                        <style>
                          button { width:100px; height:44px; transition:opacity 240ms ease-out }
                          button.busy { opacity:.35 }
                          @media(prefers-reduced-motion:reduce) { button { transition:none } }
                        </style><button>Save</button>""")
                    page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
                    result = page.get_by_role("button").evaluate("""async el => {
                      await new Promise(requestAnimationFrame);
                      const trace = watchTarget(el, 450, {motion:true});
                      el.classList.add("busy");
                      return trace;
                    }""")
                    self.assertEqual(result["status"], "ok", result)
                    self.assertEqual(page.locator("button").evaluate("el => getComputedStyle(el).opacity"), "0.35")
                    self.assertEqual([row["state"] for row in result["changes"]], ["hit"])
                    self.assertEqual((result["peakMovement"]["dx"], result["peakMovement"]["dy"]), (0, 0))
                    self.assertIsNone(result["peakResize"])
                    motion = result["motion"]
                    self.assertEqual(motion["status"], "ok", motion)
                    self.assertIs(motion["reducedMotion"], reduced)
                    self.assertFalse(motion["truncated"])
                    self.assertEqual(len(motion["effects"]), 0 if reduced else 1, motion)
                    if not reduced:
                        effect = motion["effects"][0]
                        self.assertEqual(effect["kind"], "transition")
                        self.assertAlmostEqual(effect["durationMs"], 240)
                        self.assertEqual(effect["easing"], "ease-out")
                    page.close()

    def test_motion_scope_privacy_and_unsupported_browser(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page(offline=True)
            page.set_content("""<!doctype html>
                <style>
                  @keyframes privatePulse {
                    from { opacity:.5; --note:privateValue }
                    to { opacity:1; --note:privateOther }
                  }
                  button { animation:privatePulse 2s 50ms infinite }
                  span { animation:privatePulse 3s infinite }
                </style><button id="privateID"><span>privateText</span></button>""")
            page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
            button = page.get_by_role("button")
            result = button.evaluate("el => watchTarget(el, 300, {motion:true})")
            self.assertNotIn("private", str(result))
            effects = result["motion"]["effects"]
            self.assertEqual(len(effects), 1, effects)
            self.assertEqual(effects[0]["kind"], "animation")
            self.assertAlmostEqual(effects[0]["durationMs"], 2000)
            self.assertAlmostEqual(effects[0]["delayMs"], 50)
            unavailable = button.evaluate("""async el => {
              await new Promise(requestAnimationFrame);
              Element.prototype.getAnimations = undefined;
              return watchTarget(el, 800, {motion:true});
            }""")
            self.assertEqual(unavailable["status"], "ok", unavailable)
            self.assertEqual(unavailable["motion"]["status"], "unsupported")
            self.assertTrue(unavailable["peakMovement"]["originalHit"])

    def test_motion_caps_and_read_failure_leave_geometry_available(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page(offline=True)
            page.set_content("<button>Review</button>")
            page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
            button = page.locator("button")
            result = button.evaluate("""el => {
              const frames = Array.from({length: 12}, (_, i) => ({opacity:i/12, easing:'ease-in'}));
              for (let i = 0; i < 25; i++) el.animate(frames, 1500).pause();
              return watchTarget(el, 350, {motion:true});
            }""")
            motion = result["motion"]
            self.assertTrue(motion["truncated"])
            self.assertEqual(len(motion["effects"]), 24)
            first = motion["effects"][0]
            self.assertEqual(first["kind"], "web")
            self.assertEqual(first["playState"], "paused")
            self.assertTrue(first["moreSegments"])
            self.assertEqual(first["segmentEasings"], ["ease-in"] * 8)
            failed = button.evaluate("""async el => {
              await new Promise(requestAnimationFrame);
              el.getAnimations = () => { throw new Error('Unavailable'); };
              return watchTarget(el, 800, {motion:true});
            }""")
            self.assertEqual(failed["motion"]["status"], "incomplete")
            self.assertEqual(failed["status"], "ok")
            self.assertTrue(failed["peakMovement"]["originalHit"])

    def test_distinguish_scroll_from_resize_and_changed_scroll_context(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page(offline=True, viewport={"width": 390, "height": 780})
            page.set_content("""<!doctype html>
                <body style="height:1800px;padding-top:150px">
                <section style="overflow:auto;height:300px;text-align:center">
                  <div style="height:800px;padding-top:100px">
                    <button style="width:160px;height:44px">Open</button>
                  </div>
                </section>""")
            page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
            button = page.locator("button")
            scroll = button.evaluate("""async el => {
              // Start on a presented layout, after the new document begins painting.
              await new Promise(requestAnimationFrame);
              const result = watchTarget(el, 500);
              window.scrollBy(0, 40);
              el.closest('section').scrollTop = 30;
              return result;
            }""")
            self.assertEqual(scroll["status"], "ok", scroll)
            peak = scroll["peakMovement"]
            self.assertEqual((peak["dx"], peak["dy"]), (0, -70))
            self.assertEqual(peak["windowScroll"], {"dx": 0, "dy": 40})
            self.assertEqual(peak["ancestorScroll"], {"dx": 0, "dy": 30})
            self.assertFalse(peak["originalHit"])
            self.assertIsNone(scroll["peakResize"])
            resize = button.evaluate("""el => {
              const result = watchTarget(el, 500);
              el.style.width = '100px';
              return result;
            }""")
            self.assertEqual(resize["status"], "ok", resize)
            self.assertEqual(resize["peakMovement"]["dx"], 0)
            self.assertEqual(resize["peakResize"]["dw"], -60)
            self.assertEqual(resize["peakResize"]["dh"], 0)
            moved = button.evaluate("""el => {
              const result = watchTarget(el, 500);
              document.body.prepend(el);
              return result;
            }""")
            self.assertEqual(moved["status"], "ok", moved)
            self.assertNotEqual(moved["peakMovement"]["dy"], 0)
            self.assertIsNone(moved["peakMovement"]["ancestorScroll"])

    def test_validation_moves_the_button_without_losing_its_current_center(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page(offline=True, viewport={"width": 390, "height": 780})
            for reserve in (False, True):
                with self.subTest(reserve=reserve):
                    page.set_content("""<!doctype html><div></div>
                        <button style="width:160px;height:44px">Submit</button>""")
                    page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
                    page.evaluate("""reserve => {
                      const button = document.querySelector("button");
                      const notice = document.querySelector("div");
                      if (reserve) notice.style.height = "64px";
                      button.onclick = () => {
                        window.trace = watchTarget(button, 650);
                        notice.style.height = "64px";
                        notice.textContent = "Missing name";
                      };
                    }""", reserve)
                    page.locator("button").click()
                    result = page.evaluate("() => window.trace")
                    self.assertEqual(result["status"], "ok")
                    self.assertEqual([item["state"] for item in result["changes"]], ["hit"])
                    self.assertEqual(result["peakMovement"]["dy"], 0 if reserve else 64)
                    self.assertEqual(result["peakMovement"]["originalHit"], reserve)
                    if reserve:
                        self.assertEqual(result["layoutShifts"], [])
                    else:
                        self.assertTrue(any(row["hadRecentInput"] and row["targetListed"]
                                            for row in result["layoutShifts"]))
            unsupported = page.evaluate("""() => {
              window.PerformanceObserver = undefined;
              return watchTarget(document.querySelector("button"), 250);
            }""")
            self.assertIsNone(unsupported["layoutShifts"])
            self.assertEqual(unsupported["peakMovement"]["dy"], 0)

    def test_nested_shadow_button_and_slotted_label(self):
        from playwright.sync_api import Error, sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page(offline=True)
            page.set_content('<!doctype html><x-panel></x-panel><aside hidden style="position:fixed;inset:0"></aside>')
            page.add_script_tag(content=SCRIPT.read_text(encoding="utf-8"))
            result = page.evaluate("""async () => {
              const panel = document.querySelector("x-panel").attachShadow({mode: "open"});
              panel.innerHTML = '<x-save><span>Save</span></x-save>';
              const root = panel.querySelector("x-save").attachShadow({mode: "open"});
              root.innerHTML = '<button><slot></slot></button><div hidden style="position:fixed;inset:0"></div>';
              const button = root.querySelector("button");
              const next = () => new Promise(resolve => requestAnimationFrame(resolve));
              const pending = watchTarget(button);
              for (const layer of [root.querySelector("div"), document.querySelector("aside")]) {
                layer.hidden = false;
                await next();
                layer.hidden = true;
                await next();
              }
              panel.host.remove();
              return pending;
            }""")
            self.assertEqual(result["status"], "detached")
            self.assertEqual([row["state"] for row in result["changes"]],
                             ["hit", "blocked", "hit", "blocked", "hit"])
            with self.assertRaisesRegex(Error, "TypeError: Select"):
                page.evaluate("""() => {
                  const root = document.body.appendChild(document.createElement("div")).attachShadow({mode: "closed"});
                  const nested = root.appendChild(document.createElement("div")).attachShadow({mode: "open"});
                  return watchTarget(nested.appendChild(document.createElement("button")), 200);
                }""")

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
            self.assertNotIn("motion", stable)
            self.assertNotIn("focus", stable)
            self.assertEqual([row["state"] for row in stable["changes"]], ["hit"])
            self.assertGreater(stable["samples"], 1)
