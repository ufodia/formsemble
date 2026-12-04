import importlib.util
from pathlib import Path
import unittest


path = Path(__file__).resolve().parents[1] / "skills" / "formsemble" / "scripts" / "browser_audit.py"
spec = importlib.util.spec_from_file_location("formsemble_browser_audit", path)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def sample(lcp=2000, cls=0.05, blocking=100):
    return {"outcome": "ok", "metrics": {"lcp_ms": lcp, "cls": cls, "blocking_ms": blocking, "fcp_ms": 100}}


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
