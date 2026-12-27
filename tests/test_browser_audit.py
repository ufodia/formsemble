from contextlib import redirect_stderr
import importlib.util
import io
import os
from pathlib import Path
import unittest


path = Path(__file__).resolve().parents[1] / "skills" / "formsemble" / "scripts" / "browser_audit.py"
spec = importlib.util.spec_from_file_location("formsemble_browser_audit", path)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def sample(lcp=2000, cls=0.05, blocking=100):
    return {"outcome": "ok", "metrics": {"lcp_ms": lcp, "cls": cls, "blocking_ms": blocking, "fcp_ms": 100}}


class HoverPairTests(unittest.TestCase):
    url = "https://example.org"

    def test_hover_is_opt_in_and_requires_desktop(self):
        self.assertIsNone(audit.args_for_run([self.url]).hover_pair)
        for extra in (["--profile", "mobile"], ["--hover-ms", "3001"], ["--hover-ms", "0"]):
            with self.subTest(extra=extra), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                audit.args_for_run([self.url, "--hover-pair", "#a", "#b", *extra])

    def test_missing_observation_blocks_completion_but_lost_hit_is_evidence(self):
        args = audit.args_for_run([self.url, "--hover-pair", "#a", "#b"])
        hit_loss = {"status": "ok", "during": {"hit": False}}
        run = {**sample(), "run": 1, "errors": [], "page_errors": [], "final_url": self.url}
        profile = {"lab_score": 100, "samples": [run]}
        report = {"profiles": {"desktop": profile, "mobile": {"lab_score": 100, "samples": [sample()]}}}
        self.assertNotIn("hover", audit.evidence_reference(run))
        self.assertEqual(audit.collection_exit_code(report, args), 1)
        run["hover"] = hit_loss
        self.assertEqual(audit.evidence_reference(run)["hover"], hit_loss)
        self.assertEqual(audit.collection_exit_code(report, args), 0)
        report["reduced_motion_captures"] = {"desktop": {
            **run, "screenshot": True, "page_evidence": {"reduced_motion": True},
            "hover": {"status": "measurement_error"},
        }}
        self.assertEqual(audit.collection_exit_code(report, args), 1)

    @unittest.skipUnless(os.environ.get("FORMSEMBLE_TEST_CHROME") == "1", "opt-in local Chrome test")
    def test_hover_in_chrome(self):
        from playwright.sync_api import Error, sync_playwright

        args = audit.args_for_run([self.url, "--hover-pair", "#a", "#b", "--hover-ms", "100"])
        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page()
            for style, shift, hit in [("width:180px", 100, False), ("transform:translateY(2px)", 0, True),
                                      ("box-shadow:0 0 5px red", 0, True)]:
                with self.subTest(style=style):
                    page.set_content("<!doctype html><style>button{width:80px;height:40px}#a:hover{" + style +
                                     "}</style><button id=a>A</button><button id=b><span>B</span></button>")
                    result = audit.optional_hover(page, args, Error)
                    self.assertEqual(result["status"], "ok", result)
                    self.assertEqual(result["during"]["dx"], shift)
                    self.assertEqual(result["during"]["hit"], hit)
                    self.assertTrue(result["after"]["hit"])
                    self.assertEqual(result["after"]["dx"], 0)
            for selector in ("#missing", "#a", "button", "body"):
                args.hover_pair = ["#a", selector]
                self.assertEqual(audit.optional_hover(page, args, Error)["status"], "measurement_error")


class ExpectedContentTests(unittest.TestCase):
    url = "http://127.0.0.1/dashboard"

    def test_expected_content_is_opt_in_and_rejects_blank_selectors(self):
        self.assertIsNone(audit.args_for_run([self.url]).expect_visible)
        for selector in ("", "   "):
            with self.subTest(selector=selector), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                audit.args_for_run([self.url, "--expect-visible", selector])
            self.assertEqual(error.exception.code, 2)

    def test_unexpected_content_invalidates_repeat_even_with_good_timings(self):
        args = audit.args_for_run([self.url, "--expect-visible", "#summary"])
        first = {**sample(), "run": 1, "final_url": self.url, "errors": [], "page_errors": [],
                 "expected_content": {"status": "ok"}}
        second = {**first, "run": 2, "outcome": "unexpected_content", "expected_content": {"status": "missing"}}
        runs = [first, second]
        profile = {**audit.summarize(runs), "samples": runs}
        self.assertIsNone(profile["lab_score"])
        self.assertEqual(profile["sample_counts"]["lcp_ms"], 1)
        self.assertEqual(audit.collection_exit_code({"profiles": {"desktop": profile}}, args), 1)
        self.assertEqual(audit.evidence_reference(second)["expected_content"], second["expected_content"])

    @unittest.skipUnless(os.environ.get("FORMSEMBLE_TEST_CHROME") == "1", "opt-in local Chrome test")
    def test_expected_content_in_chrome(self):
        from unittest.mock import patch
        from playwright.sync_api import Error, sync_playwright

        login = "<h1>Sign in</h1>"
        # Only the bottom 20px are visible. The hit lands on a child in that strip.
        panel = ("<main style='position:fixed;top:-80px;height:100px;width:200px'>"
                 "<div style='height:100%;display:grid;align-items:end'>Orders</div></main>")
        cover = "<div style='position:fixed;inset:0;background:white'>Please wait</div>"
        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            new_context = browser.new_context

            def fixture(**kwargs):
                context = new_context(**kwargs)
                context.route("**/*", lambda route: route.fulfill(
                    status=200, content_type="text/html", body="<!doctype html>" + html))
                return context

            with patch.object(browser, "new_context", fixture):
                for html, selector, status in (
                    (login, None, None), (login, "main", "missing"), (panel, "main", "ok"),
                    (panel + cover, "main", "covered"), (panel * 2, "main", "ambiguous"),
                    ("<div style='opacity:0'>" + panel + "</div>", "main", "hidden"),
                    (panel, "[", "invalid_selector"),
                ):
                    with self.subTest(status=status):
                        option = ["--expect-visible", selector] if selector else []
                        args = audit.args_for_run([self.url, "--settle-ms", "100", *option])
                        run = audit.record_sample(browser, Error, args, "desktop", 1)
                        self.assertEqual(run["http_status"], 200, run)
                        if status is None:
                            self.assertNotIn("expected_content", run)
                        else:
                            self.assertEqual(run["expected_content"]["status"], status, run)
                        outcome = "ok" if status in (None, "ok") else "unexpected_content"
                        self.assertEqual(run["outcome"], outcome, run)


class WebGLStatusTests(unittest.TestCase):
    def test_feature_status_alone_cannot_confirm_hardware(self):
        from unittest.mock import Mock

        browser = Mock()
        session = browser.new_browser_cdp_session.return_value
        for feature, renderer, expected in (
            ("enabled", "ANGLE (Vulkan SwiftShader Device)", "software_reported"),
            ("enabled", "unidentified", "enabled"),
            ("disabled_off", "SwiftShader", "disabled"),
            ("unavailable_software", "", "software_reported"),
            ("", "", "unknown"),
        ):
            session.send.return_value = {"gpu": {
                "featureStatus": {"webgl": feature}, "auxAttributes": {"glRenderer": renderer},
            }}
            self.assertEqual(audit.webgl_status(browser, RuntimeError), expected)
        session.send.side_effect = RuntimeError("unsupported")
        self.assertEqual(audit.webgl_status(browser, RuntimeError), "unknown")
        self.assertEqual(session.detach.call_count, 6)


class ViewportImageTests(unittest.TestCase):
    def test_image_findings_are_evidence_not_a_performance_penalty(self):
        args = audit.args_for_run(["https://example.org/", "--scorecard", "report"])
        images = {"status": "ok", "pending": 2, "no_size": 1}
        run = {**sample(), "run": 1, "final_url": args.url, "errors": [], "page_errors": [],
               "page_evidence": {"viewport_images": images}, "screenshot": None}
        self.assertEqual(audit.evidence_reference(run)["rendered_checks"]["viewport_images"], images)
        profile = {**audit.summarize([run]), "samples": [run]}
        self.assertEqual(profile["lab_score"], 100)
        run["screenshot"] = {"path": "test.png", "sha256": "fixture"}
        self.assertEqual(audit.collection_exit_code({"profiles": {"desktop": profile}}, args), 0)

    @unittest.skipUnless(os.environ.get("FORMSEMBLE_TEST_CHROME") == "1", "opt-in local Chrome test")
    def test_image_snapshot_in_chrome(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as driver, driver.chromium.launch(channel="chrome") as browser:
            page = browser.new_page(viewport={"width": 390, "height": 844})
            page.evaluate(audit.COLLECTOR)

            def snapshot():
                return page.wait_for_function(
                    "() => self.__formsembleBrowserAuditV1.pageEvidence()", timeout=5000
                ).json_value()["viewport_images"]

            self.assertEqual(snapshot(), {"status": "ok", "loaded": 0, "pending": 0,
                                          "no_size": 0, "no_source": 0, "examples": []})
            held = []
            page.route("**/*", lambda route: held.append(route) if route.request.url.endswith("/held")
                       else route.fulfill(status=404, body="missing"))
            page.set_content("""<!doctype html><style>img{display:block;width:24px;height:24px}</style>
                <picture><source srcset="data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20width='8'%20height='8'/%3E">
                <img loading="lazy"></picture>
                <img src="https://example.invalid/absent?private=redacted">
                <img src="https://example.invalid/held"><img>
                <div style="opacity:0"><img></div><img style="visibility:hidden">
                <img style="display:none"><img style="width:0">
                <div style="width:1px;overflow:hidden"><img style="margin-left:10px"></div>
                <img style="position:absolute;top:844px"><img loading="lazy" style="margin-top:9000px">
            """, wait_until="domcontentloaded")
            page.wait_for_function("document.images[0].naturalWidth && document.images[1].complete")
            original = page.content()
            self.assertEqual(snapshot(), {
                "status": "ok", "loaded": 1, "pending": 1, "no_size": 1, "no_source": 1,
                "examples": [{"position": 2, "state": "no_size"}, {"position": 3, "state": "pending"},
                             {"position": 4, "state": "no_source"}],
            })
            self.assertEqual(page.content(), original)
            self.assertEqual(page.evaluate("scrollY"), 0)
            self.assertEqual(len(held), 1)
            held[0].abort()
            page.evaluate("() => { document.body.innerHTML = '<img>'.repeat(12) }")
            result = snapshot()
            self.assertEqual(result["status"], "ok")
            self.assertEqual((result["no_source"], len(result["examples"])), (12, 8))
            page.evaluate("() => { window.IntersectionObserver = class {observe() {} disconnect() {}} }")
            self.assertEqual(snapshot(), {"status": "unavailable"})


class BrowserLabScoreTests(unittest.TestCase):
    def test_good_medians_measure_all_scored_metrics(self):
        report = audit.summarize([sample(), sample(lcp=2400), sample(lcp=3000)])
        self.assertEqual(report["medians"]["lcp_ms"], 2400)
        self.assertEqual(report["lab_score"], 100)
        self.assertEqual(report["sample_counts"]["lcp_ms"], 3)

    def test_poor_lcp_zeroes_only_its_weighted_component(self):
        report = audit.summarize([sample(lcp=4000)])
        self.assertEqual(report["score_components"]["lcp_ms"], 0)
        self.assertEqual(report["lab_score"], 55)

    def test_missing_observer_or_failed_navigation_cannot_get_a_score(self):
        missing_observer = audit.summarize([sample(), sample(cls=None)])
        failed_navigation = audit.summarize([sample(), {"outcome": "http_error", "metrics": None}])
        self.assertEqual(missing_observer["sample_counts"]["cls"], 1)
        self.assertIsNone(missing_observer["lab_score"])
        self.assertIsNone(failed_navigation["lab_score"])
        self.assertIsNone(audit.summarize([])["lab_score"])

    def test_repeats_that_resolve_to_different_pages_cannot_get_a_score(self):
        first = {**sample(), "final_url": "https://example.org/work"}
        second = {**sample(), "final_url": "https://example.org/welcome"}
        self.assertEqual(audit.summarize([first, first])["lab_score"], 100)
        report = audit.summarize([first, second])
        self.assertEqual(report["final_urls"], [first["final_url"], second["final_url"]])
        self.assertIsNone(report["lab_score"])

    def test_scorecard_retains_partial_and_diagnostic_measurements(self):
        url = "https://example.org/work"
        first = {
            **sample(), "run": 1, "final_url": url, "errors": [], "page_errors": [],
            "motion": {"fps": 49, "p95_frame_ms": 24},
            "screenshot": {"path": "output/captures/formsemble-desktop-01.png", "sha256": "image hash"},
        }
        second = {
            **sample(lcp=None), "run": 2, "final_url": url, "errors": [], "page_errors": [],
        }
        profile = {
            **audit.summarize([first, second], include_ranges=True),
            "viewport": audit.PROFILES["desktop"], "cpu_rate": 1, "network": {"preset": "unshaped"},
            "samples": [first, second],
        }
        report = {
            "url": url, "generated_at": "test fixture", "browser": {}, "score_model": audit.SCORE_MODEL,
            "settings": {"motion_target": "#scene", "reduced_motion": "no-preference"},
            "profiles": {"desktop": profile},
        }
        card = audit.scorecard(report, "raw report hash", 1)
        self.assertEqual(card["collection_status"], "incomplete")
        self.assertIsNone(card["review_estimate"])
        self.assertIsNone(card["field_data"])
        capture = card["profiles"]["desktop"]
        self.assertIsNone(capture["lab_score"])
        self.assertEqual(capture["metrics"]["lcp_ms"]["band"], "unavailable")
        self.assertEqual(capture["metrics"]["lcp_ms"]["observed_runs"], 1)
        self.assertEqual(capture["metrics"]["fcp_ms"]["range"], [100, 100])
        self.assertEqual(capture["metrics"]["motion_fps"]["median"], 49)
        self.assertEqual(capture["runs"][0]["screenshot"]["path"], "captures/formsemble-desktop-01.png")
        self.assertIsNone(capture["runs"][1]["screenshot"])


if __name__ == "__main__":
    unittest.main()
