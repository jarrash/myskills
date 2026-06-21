#!/usr/bin/env python3
"""RICE/ICE prioritizer for product backlogs.

Reads a CSV of features and computes RICE scores, then greedily selects which
features fit within an engineering capacity budget. Standard library only.
"""

import argparse
import csv
import json
import sys


REQUIRED_COLUMNS = ["feature", "reach", "impact", "confidence", "effort"]


def parse_confidence(raw):
    """Accept confidence as a percentage (80) or a fraction (0.8).

    Values > 1 are treated as percentages and divided by 100.
    """
    value = float(raw)
    if value < 0:
        raise ValueError("confidence cannot be negative")
    if value > 1:
        value = value / 100.0
    return value


def parse_float(raw, field):
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise ValueError("invalid number for '{}': {!r}".format(field, raw))
    return value


def load_features(path):
    """Read and validate features from a CSV file.

    Returns a list of dicts with computed RICE scores. Raises ValueError on
    bad data and FileNotFoundError if the file is missing.
    """
    features = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise ValueError("CSV file is empty")
        normalized = [h.strip().lower() for h in reader.fieldnames]
        missing = [c for c in REQUIRED_COLUMNS if c not in normalized]
        if missing:
            raise ValueError(
                "CSV is missing required column(s): {}. Found: {}".format(
                    ", ".join(missing), ", ".join(reader.fieldnames)
                )
            )

        for line_no, row in enumerate(reader, start=2):
            # Re-key with normalized (stripped, lowercased) header names.
            clean = {}
            for key, value in row.items():
                if key is None:
                    continue
                clean[key.strip().lower()] = value

            name = (clean.get("feature") or "").strip()
            if not name:
                # Skip fully blank rows silently; flag partial ones.
                if any((v or "").strip() for v in clean.values()):
                    raise ValueError(
                        "row {}: missing feature name".format(line_no)
                    )
                continue

            try:
                reach = parse_float(clean.get("reach"), "reach")
                impact = parse_float(clean.get("impact"), "impact")
                confidence = parse_confidence(clean.get("confidence"))
                effort = parse_float(clean.get("effort"), "effort")
            except ValueError as exc:
                raise ValueError("row {} ({}): {}".format(line_no, name, exc))

            if effort <= 0:
                raise ValueError(
                    "row {} ({}): effort must be greater than 0".format(
                        line_no, name
                    )
                )

            score = (reach * impact * confidence) / effort
            features.append(
                {
                    "feature": name,
                    "reach": reach,
                    "impact": impact,
                    "confidence": confidence,
                    "effort": effort,
                    "rice_score": score,
                }
            )

    if not features:
        raise ValueError("no valid feature rows found in CSV")

    features.sort(key=lambda f: f["rice_score"], reverse=True)
    return features


def assign_capacity(features, capacity):
    """Greedily mark features IN/DEFERRED by descending score within capacity.

    Features are already sorted by score. Returns the same list with a
    'status' key and adds rank. When capacity is None, everything is IN.
    """
    cumulative = 0.0
    for idx, feature in enumerate(features, start=1):
        feature["rank"] = idx
        if capacity is None:
            feature["status"] = "IN"
            cumulative += feature["effort"]
            feature["cumulative_effort"] = cumulative
            continue

        if cumulative + feature["effort"] <= capacity:
            feature["status"] = "IN"
            cumulative += feature["effort"]
        else:
            feature["status"] = "DEFERRED"
        feature["cumulative_effort"] = cumulative
    return features


def render_table(features, capacity):
    """Build an aligned plain-text table and summary string."""
    headers = ["Rank", "Feature", "RICE", "Effort", "Status"]

    rows = []
    for f in features:
        rows.append(
            [
                str(f["rank"]),
                f["feature"],
                "{:.1f}".format(f["rice_score"]),
                "{:g}".format(f["effort"]),
                f["status"],
            ]
        )

    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    def fmt(cells):
        # Left-align feature name, right-align numeric columns.
        return "  ".join(
            [
                cells[0].rjust(widths[0]),
                cells[1].ljust(widths[1]),
                cells[2].rjust(widths[2]),
                cells[3].rjust(widths[3]),
                cells[4].ljust(widths[4]),
            ]
        )

    lines = [fmt(headers), "  ".join("-" * w for w in widths)]
    lines.extend(fmt(row) for row in rows)

    selected = [f for f in features if f["status"] == "IN"]
    deferred = [f for f in features if f["status"] == "DEFERRED"]
    used_effort = sum(f["effort"] for f in selected)

    lines.append("")
    lines.append("Summary")
    lines.append("-------")
    lines.append("Features evaluated : {}".format(len(features)))
    lines.append("Selected (IN)      : {}".format(len(selected)))
    lines.append("Deferred           : {}".format(len(deferred)))
    if capacity is not None:
        lines.append(
            "Capacity used      : {:g} / {:g} ({:g} remaining)".format(
                used_effort, capacity, capacity - used_effort
            )
        )
    else:
        lines.append("Total effort       : {:g}".format(used_effort))
    if selected:
        lines.append(
            "This cycle         : {}".format(
                ", ".join(f["feature"] for f in selected)
            )
        )
    return "\n".join(lines)


def build_json(features, capacity):
    selected = [f for f in features if f["status"] == "IN"]
    return {
        "capacity": capacity,
        "features": features,
        "summary": {
            "evaluated": len(features),
            "selected": len(selected),
            "deferred": len(features) - len(selected),
            "capacity_used": sum(f["effort"] for f in selected),
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Prioritize a product backlog with RICE scoring."
    )
    parser.add_argument("csv_file", help="Path to the features CSV file")
    parser.add_argument(
        "--capacity",
        type=float,
        default=None,
        help="Engineering capacity budget (in effort units) for this cycle",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit results as JSON instead of a text table",
    )
    args = parser.parse_args(argv)

    if args.capacity is not None and args.capacity <= 0:
        print("Error: --capacity must be greater than 0", file=sys.stderr)
        return 2

    try:
        features = load_features(args.csv_file)
    except FileNotFoundError:
        print(
            "Error: file not found: {}".format(args.csv_file), file=sys.stderr
        )
        return 1
    except ValueError as exc:
        print("Error: {}".format(exc), file=sys.stderr)
        return 1

    assign_capacity(features, args.capacity)

    if args.json:
        print(json.dumps(build_json(features, args.capacity), indent=2))
    else:
        print(render_table(features, args.capacity))
    return 0


if __name__ == "__main__":
    sys.exit(main())
