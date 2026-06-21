---
name: product-manager-toolkit
description: "Use this skill whenever you need to prioritize a product backlog or decide what to build next within a fixed engineering capacity. This includes: RICE and ICE prioritization, scoring or ranking a list of features, comparing initiatives by reach/impact/confidence/effort, deciding which items fit in a sprint, quarter, or release given limited capacity, and producing a clear ranked roadmap. Trigger whenever the user mentions \"prioritize,\" \"RICE,\" \"ICE,\" \"backlog,\" \"roadmap,\" \"what should we build,\" \"capacity planning,\" or hands over a list/CSV of features to rank. If features need to be scored, sorted, or selected against a capacity budget, use this skill."
---

# Product Manager Toolkit

## Quick Reference

| Task | Command |
|------|---------|
| Rank a backlog by RICE | `python scripts/rice_prioritizer.py features.csv` |
| Select what fits this cycle | `python scripts/rice_prioritizer.py features.csv --capacity 20` |
| Machine-readable output | `python scripts/rice_prioritizer.py features.csv --capacity 20 --json` |

---

## What It Does

The `rice_prioritizer.py` script scores a feature backlog using the **RICE** model:

```
RICE score = (Reach x Impact x Confidence) / Effort
```

Features are sorted by score (highest first). When you pass `--capacity N`, the
script greedily selects the top-scoring features whose **cumulative effort** fits
within `N` and marks each one `IN` (this cycle) or `DEFERRED`.

To run an **ICE**-style analysis instead, set every row's `reach` to `1` — the
score then reduces to `(Impact x Confidence) / Effort`.

---

## Input CSV Format

The CSV must have a header row with these columns (case-insensitive, any order):

| Column | Meaning | Example values |
|--------|---------|----------------|
| `feature` | Name of the feature / initiative | `SSO / SAML login` |
| `reach` | How many users/events per period | `1200`, `5000` |
| `impact` | Impact per user, on a fixed scale | `3` (massive), `2` (high), `1` (medium), `0.5` (low), `0.25` (minimal) |
| `confidence` | How sure you are | `80` (percent) **or** `0.8` (fraction) — both accepted |
| `effort` | Person-weeks (or any consistent unit), must be > 0 | `2`, `8`, `12` |

A ready-to-run sample lives at [features.csv](features.csv).

Example:

```csv
feature,reach,impact,confidence,effort
One-click CSV export,1200,1,80,2
SSO / SAML login,400,2,70,8
AI summary assistant,2000,3,40,12
```

---

## Usage

Rank the whole backlog (no capacity limit, everything is `IN`):

```bash
python scripts/rice_prioritizer.py features.csv
```

Decide what fits in a cycle with 20 person-weeks of capacity:

```bash
python scripts/rice_prioritizer.py features.csv --capacity 20
```

Emit JSON for piping into other tools, a doc, or a dashboard:

```bash
python scripts/rice_prioritizer.py features.csv --capacity 20 --json
```

The text output is an aligned table (rank, feature, RICE score, effort, status)
followed by a summary showing how much capacity was used and which features made
the cut.

---

## Notes & Conventions

- **Confidence** above `1` is treated as a percentage and divided by 100, so
  `80` and `0.8` are equivalent.
- **Effort must be positive.** A zero or negative effort raises a clear error.
- **Greedy selection** follows score order, so a high-score / high-effort item
  can be picked before a lower-score item even if skipping it would let two
  cheaper items in. This keeps the roadmap aligned with raw priority; reorder
  manually if you prefer to maximize the count of shipped items.
- The script uses **only the Python 3 standard library** (`csv`, `argparse`,
  `sys`, `json`) — no installation or dependencies required.

---

## Error Handling

The script fails with a clear, single-line error message (and a non-zero exit
code) when:

- the CSV file does not exist (`Error: file not found: ...`)
- a required column is missing
- a numeric cell cannot be parsed, naming the offending row and feature
- `effort` is not greater than zero
- no valid feature rows are found
