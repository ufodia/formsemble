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


if __name__ == "__main__":
    unittest.main()
