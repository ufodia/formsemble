from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


path = Path(__file__).resolve().parents[1] / "skills" / "formsemble" / "scripts" / "score_review.py"
spec = importlib.util.spec_from_file_location("formsemble_score_review", path)
scorer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scorer)


def example():
    def rating(value):
        return {"rating": value, "reason": "Synthetic example reason", "evidence": ["example.png"]}

    return {
        "schema_version": 1,
        "surface": "Local synthetic example",
        "reviewer": "independent",
        "ratings": dict(zip(scorer.WEIGHTS, (rating(8), rating(7), rating(6), rating(5)))),
        "technical": {"web_performance": rating(2)},
    }


class SiteScoreTests(unittest.TestCase):
    def test_weighted_estimate_keeps_technical_ratings_separate(self):
        result = scorer.score_review(example())
        self.assertEqual(result["weighted_rating"], 7.0)
        self.assertEqual(result["technical"]["web_performance"]["rating"], 2.0)
        self.assertEqual(result["reviewer"], "independent")

    def test_incomplete_review_has_no_aggregate(self):
        review = example()
        del review["ratings"]["creativity"]
        review["ratings"]["content"] = None
        result = scorer.score_review(review)
        self.assertIsNone(result["weighted_rating"])
        self.assertEqual(result["missing_ratings"], ["creativity", "content"])

    def test_declared_rating_needs_valid_number_and_evidence(self):
        original = example()
        for changes in ({"rating": True}, {"rating": 11}, {"evidence": []}, {"evidence": [" "]}, {"reason": " "}):
            with self.subTest(changes=changes):
                review = deepcopy(original)
                review["ratings"]["usability"].update(changes)
                with self.assertRaises(ValueError):
                    scorer.score_review(review)

    def test_duplicate_rating_key_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate JSON property"):
            scorer.unique_object([("rating", 9), ("rating", 2)])

    def test_attach_scorecard_preserves_lab_scores_and_checks_source(self):
        url = "https://example.org/work"
        review = scorer.score_review({**example(), "surface": url})
        raw = json.dumps({"url": url}).encode("utf-8")
        card = {
            "schema_version": 1, "kind": "formsemble_site_scorecard", "requested_url": url,
            "collection_status": "complete", "review_estimate": None, "profiles": {"desktop": {"lab_score": 86}},
            "browser_audit": {"path": "browser-audit.json", "sha256": hashlib.sha256(raw).hexdigest()},
        }
        with tempfile.TemporaryDirectory() as directory:
            scorecard = Path(directory) / "scorecard.json"
            raw_report = scorecard.with_name("browser-audit.json")
            scorecard.write_text(json.dumps(card), encoding="utf-8")
            raw_report.write_bytes(raw)
            result = scorer.attach_scorecard(scorecard, review)
            self.assertEqual(result["profiles"]["desktop"]["lab_score"], 86)
            self.assertEqual(result["review_estimate"]["weighted_rating"], 7.0)
            with self.assertRaisesRegex(ValueError, "exactly match"):
                scorer.attach_scorecard(scorecard, {**review, "surface": "https://example.org/other"})
            raw_report.write_bytes(raw + b" ")
            with self.assertRaisesRegex(ValueError, "hash does not match"):
                scorer.attach_scorecard(scorecard, review)


if __name__ == "__main__":
    unittest.main()
