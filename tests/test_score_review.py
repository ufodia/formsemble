from copy import deepcopy
import importlib.util
from pathlib import Path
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


if __name__ == "__main__":
    unittest.main()
