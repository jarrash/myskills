#!/usr/bin/env python3
"""Competitive matrix builder.

Reads a JSON file describing a product category, a list of features, and a set
of competitors. Emits a Markdown feature-comparison matrix plus a short
analysis (coverage scores, ranking, and gaps/opportunities).

Standard library only (argparse, sys, json).

Usage:
    python competitive_matrix_builder.py competitors.json
    python competitive_matrix_builder.py competitors.json --json
"""

import argparse
import json
import sys


# Symbols used in the Markdown matrix for boolean feature values.
YES = "✓"   # check mark
NO = "✗"    # ballot x
PARTIAL = "~"


def die(message):
    """Print an error to stderr and exit with a non-zero status."""
    print("Error: {}".format(message), file=sys.stderr)
    sys.exit(1)


def load_data(path):
    """Load and minimally validate the competitors JSON file."""
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        die("file not found: {}".format(path))
    except json.JSONDecodeError as exc:
        die("malformed JSON in {}: {}".format(path, exc))
    except OSError as exc:
        die("could not read {}: {}".format(path, exc))

    if not isinstance(data, dict):
        die("top-level JSON must be an object with 'features' and 'competitors'")

    features = data.get("features")
    if not isinstance(features, list) or not features:
        die("'features' must be a non-empty list")

    competitors = data.get("competitors")
    if not isinstance(competitors, list) or not competitors:
        die("'competitors' must be a non-empty list")

    for comp in competitors:
        if not isinstance(comp, dict) or "name" not in comp:
            die("each competitor must be an object with a 'name'")

    return data


def is_truthy(value):
    """A feature value counts as 'supported' if it is True, "partial", or a
    non-empty string note. Only literal False / null / "" count as missing."""
    if value is True:
        return True
    if value is False or value is None:
        return False
    if isinstance(value, str):
        return value.strip() != ""
    return bool(value)


def is_partial(value):
    return isinstance(value, str) and value.strip().lower() == "partial"


def cell_for(value):
    """Render a single feature value as a Markdown table cell."""
    if value is True:
        return YES
    if value is False or value is None:
        return NO
    if is_partial(value):
        return PARTIAL
    if isinstance(value, str):
        text = value.strip()
        return text if text else NO
    return str(value)


def feature_score(value):
    """Numeric contribution of a feature value to a coverage score.

    True / string note -> 1.0, "partial" -> 0.5, missing -> 0.0
    """
    if is_partial(value):
        return 0.5
    if is_truthy(value):
        return 1.0
    return 0.0


def build_matrix(data):
    """Return the Markdown comparison matrix as a string."""
    features = data["features"]
    competitors = data["competitors"]
    names = [c["name"] for c in competitors]

    lines = []
    header = "| Feature | " + " | ".join(names) + " |"
    divider = "|" + "---|" * (len(names) + 1)
    lines.append(header)
    lines.append(divider)

    # Pricing row first.
    pricing_cells = [str(c.get("pricing", "-")) for c in competitors]
    lines.append("| **Pricing** | " + " | ".join(pricing_cells) + " |")

    for feature in features:
        cells = []
        for comp in competitors:
            value = comp.get("features", {}).get(feature, False)
            cells.append(cell_for(value))
        lines.append("| {} | ".format(feature) + " | ".join(cells) + " |")

    return "\n".join(lines)


def compute_analysis(data):
    """Compute coverage scores, ranking, and gaps/opportunities."""
    features = data["features"]
    competitors = data["competitors"]
    total = len(features)

    scores = []
    for comp in competitors:
        feats = comp.get("features", {})
        raw = sum(feature_score(feats.get(f, False)) for f in features)
        pct = round(100.0 * raw / total, 1) if total else 0.0
        scores.append({
            "name": comp["name"],
            "pricing": comp.get("pricing", ""),
            "supported": raw,
            "total": total,
            "coverage_pct": pct,
        })

    ranking = sorted(scores, key=lambda s: s["coverage_pct"], reverse=True)

    # Per-feature support count (partial counts as 0.5) for gap analysis.
    gaps = []
    n = len(competitors)
    for feature in features:
        support = sum(
            feature_score(c.get("features", {}).get(feature, False))
            for c in competitors
        )
        offering = [
            c["name"] for c in competitors
            if is_truthy(c.get("features", {}).get(feature, False))
        ]
        gaps.append({
            "feature": feature,
            "support": support,
            "of": n,
            "offered_by": offering,
        })

    # Opportunities: features offered by at most half (rounded down) of the
    # field, or by none at all. Sorted from least supported upward.
    threshold = n / 2.0
    opportunities = sorted(
        [g for g in gaps if g["support"] <= threshold],
        key=lambda g: g["support"],
    )

    return {
        "category": data.get("category", ""),
        "feature_count": total,
        "competitor_count": n,
        "scores": scores,
        "ranking": ranking,
        "gaps": gaps,
        "opportunities": opportunities,
    }


def render_analysis(analysis):
    """Render the analysis section as human-readable text."""
    lines = []
    lines.append("## Feature Coverage")
    lines.append("")
    lines.append("| Rank | Competitor | Coverage | Pricing |")
    lines.append("|---|---|---|---|")
    for i, row in enumerate(analysis["ranking"], start=1):
        lines.append("| {} | {} | {}% ({}/{}) | {} |".format(
            i, row["name"], row["coverage_pct"],
            _fmt_num(row["supported"]), row["total"], row["pricing"],
        ))

    lines.append("")
    lines.append("## Gaps & Opportunities")
    lines.append("")
    if not analysis["opportunities"]:
        lines.append(
            "No clear gaps: every feature is offered by more than half "
            "of the field."
        )
    else:
        lines.append(
            "Features offered by few or no competitors "
            "(potential differentiation):"
        )
        lines.append("")
        for gap in analysis["opportunities"]:
            if gap["offered_by"]:
                who = ", ".join(gap["offered_by"])
                detail = "offered by {} of {} ({})".format(
                    _fmt_num(gap["support"]), gap["of"], who)
            else:
                detail = "offered by NONE — wide-open opportunity"
            lines.append("- **{}**: {}".format(gap["feature"], detail))

    return "\n".join(lines)


def _fmt_num(value):
    """Drop the trailing .0 from whole-number floats for cleaner output."""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Build a competitive feature-comparison matrix from JSON.",
    )
    parser.add_argument(
        "input",
        help="path to the competitors JSON file",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit structured analysis as JSON instead of Markdown",
    )
    args = parser.parse_args(argv)

    data = load_data(args.input)
    analysis = compute_analysis(data)

    if args.json:
        print(json.dumps(analysis, indent=2))
        return 0

    category = data.get("category", "Competitive Teardown")
    print("# {}".format(category))
    print("")
    print(build_matrix(data))
    print("")
    print("Legend: {} = yes, {} = no, {} = partial, text = note".format(
        YES, NO, PARTIAL))
    print("")
    print(render_analysis(analysis))
    return 0


if __name__ == "__main__":
    sys.exit(main())
