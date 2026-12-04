#!/usr/bin/env python3
"""Aggregate the ratings in an evidence-based Formsemble site review."""

import argparse
from decimal import Decimal, ROUND_HALF_UP
import hashlib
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
AUDIT_LIMIT = 2 * 1024 * 1024
AUDIT_REPORT_NAME = "browser-audit.json"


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


def read_limited(path, limit):
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"{path.name} exceeds {limit // 1024} KiB")
    return data


def attach_scorecard(path, review):
    card = json.loads(read_limited(path, AUDIT_LIMIT), object_pairs_hook=unique_object)
    if (not isinstance(card, dict) or type(card.get("schema_version")) is not int
            or card["schema_version"] != 1 or card.get("kind") != "formsemble_site_scorecard"
            or card.get("collection_status") not in ("complete", "incomplete")):
        raise ValueError("Expected a Formsemble browser scorecard")
    if review["surface"] != card.get("requested_url"):
        raise ValueError("The rating surface must exactly match the scorecard's requested URL")
    record = card.get("browser_audit")
    if not isinstance(record, dict) or record.get("path") != AUDIT_REPORT_NAME:
        raise ValueError("The scorecard must reference its local browser-audit.json")
    raw = read_limited(path.with_name(AUDIT_REPORT_NAME), AUDIT_LIMIT)
    if hashlib.sha256(raw).hexdigest() != record.get("sha256"):
        raise ValueError("The browser audit hash does not match the scorecard")
    source = json.loads(raw, object_pairs_hook=unique_object)
    if not isinstance(source, dict) or source.get("url") != card["requested_url"]:
        raise ValueError("The browser audit URL does not match the scorecard")
    return {**card, "review_estimate": review}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path, help="JSON review with cited ratings")
    parser.add_argument("--scorecard", type=Path, help="attach the rating to an existing browser scorecard")
    args = parser.parse_args(argv)
    try:
        data = read_limited(args.review, INPUT_LIMIT)
        review = score_review(json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_object, parse_float=Decimal))
        report = attach_scorecard(args.scorecard, review) if args.scorecard else review
    except (OSError, ValueError, ArithmeticError, RecursionError) as error:
        print(f"Could not score review: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=True, indent=2, allow_nan=False))
    return 1 if review["missing_ratings"] or report.get("collection_status") == "incomplete" else 0


if __name__ == "__main__":
    raise SystemExit(main())
