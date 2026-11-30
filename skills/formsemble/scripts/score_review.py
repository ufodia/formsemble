#!/usr/bin/env python3
"""Aggregate the ratings in an evidence-based Formsemble site review."""

import argparse
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import sys


WEIGHTS = {"design": 40, "usability": 30, "creativity": 20, "content": 10}
TECHNICAL = (
    "semantics_seo",
    "animations_transitions",
    "accessibility",
    "web_performance",
    "responsive_design",
    "markup_metadata",
)
INPUT_LIMIT = 64 * 1024


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON property: {key}")
        result[key] = value
    return result


def rating_group(group, dimensions, name):
    if not isinstance(group, dict) or set(group) - set(dimensions):
        raise ValueError(f"Unexpected {name} ratings")
    normalized = {}
    for dimension in dimensions:
        rating = group.get(dimension)
        if rating is None:
            normalized[dimension] = None
            continue
        if not isinstance(rating, dict) or set(rating) != {"rating", "reason", "evidence"}:
            raise ValueError(f"{name}.{dimension} needs a rating, reason, and evidence")
        value = rating["rating"]
        if type(value) not in (int, Decimal) or not (Decimal(value).is_finite() and 1 <= value <= 10):
            raise ValueError(f"{name}.{dimension} must be a number from 1 to 10")
        reason, evidence = rating["reason"], rating["evidence"]
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"{name}.{dimension} needs a reason")
        if not isinstance(evidence, list) or not evidence or any(
            not isinstance(item, str) or not item.strip() for item in evidence
        ):
            raise ValueError(f"{name}.{dimension} needs at least one evidence reference")
        normalized[dimension] = {"rating": float(value), "reason": reason, "evidence": evidence}
    return normalized


def score_review(review):
    if not isinstance(review, dict) or set(review) - {"schema_version", "surface", "reviewer", "ratings", "technical"}:
        raise ValueError("Unexpected review structure")
    if type(review.get("schema_version")) is not int or review["schema_version"] != 1:
        raise ValueError("Expected schema_version 1")
    surface, reviewer = review.get("surface"), review.get("reviewer")
    if not isinstance(surface, str) or not surface.strip() or reviewer not in ("independent", "self"):
        raise ValueError("Provide a reviewed surface and an independent or self reviewer")
    ratings = rating_group(review.get("ratings"), WEIGHTS, "ratings")
    missing = [name for name, rating in ratings.items() if rating is None]
    total = None
    if not missing:
        weighted = sum(Decimal(review["ratings"][name]["rating"]) * weight for name, weight in WEIGHTS.items())
        total = float((weighted / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    return {
        "schema_version": 1,
        "kind": "formsemble_review_estimate",
        "surface": surface,
        "reviewer": reviewer,
        "scale": {"min": 1, "max": 10},
        "weights_percent": WEIGHTS,
        "ratings": ratings,
        "missing_ratings": missing,
        "weighted_rating": total,
        "technical": rating_group(review.get("technical", {}), TECHNICAL, "technical"),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path, help="JSON review with cited ratings")
    args = parser.parse_args(argv)
    try:
        with args.review.open("rb") as stream:
            data = stream.read(INPUT_LIMIT + 1)
        if len(data) > INPUT_LIMIT:
            raise ValueError("The rating record exceeds 64 KiB")
        report = score_review(json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_object, parse_float=Decimal))
    except (OSError, ValueError, ArithmeticError, RecursionError) as error:
        print(f"Could not score review: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=True, indent=2, allow_nan=False))
    return 1 if report["missing_ratings"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
