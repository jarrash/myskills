---
name: competitive-teardown
description: "Use this skill for competitive analysis and competitor product teardowns. This includes: building feature comparison matrices across rival products; tearing down a competitor's offering feature-by-feature; positioning and gap analysis to find white space; computing per-competitor feature coverage scores and rankings; and identifying features that few or no competitors offer. Trigger whenever the user asks to compare competitors, build a comparison/feature matrix, analyze the competitive landscape, do a teardown, or find positioning gaps and opportunities."
---

# Competitive Teardown Skill

## Quick Reference

| Task | Guide |
|------|-------|
| Build a comparison matrix + analysis | `python scripts/competitive_matrix_builder.py competitors.json` |
| Get machine-readable analysis | `python scripts/competitive_matrix_builder.py competitors.json --json` |
| Start from a working example | Copy and edit [competitors.json](competitors.json) |

---

## Workflow

1. **Gather data** into a JSON file (schema below). One category, a flat list of
   features, and one entry per competitor.
2. **Run the builder** to produce a Markdown matrix and analysis.
3. **Read the analysis** — coverage ranking shows who is most complete; the
   gaps section shows where the white space is.
4. **Position** your product against the gaps the teardown surfaces.

```bash
# Markdown matrix + analysis (default)
python scripts/competitive_matrix_builder.py competitors.json

# Structured analysis for further processing
python scripts/competitive_matrix_builder.py competitors.json --json
```

---

## Input JSON Schema

```json
{
  "category": "Project Management Tools",
  "features": ["Kanban boards", "Time tracking", "Gantt charts", "API access", "Free tier", "SSO"],
  "competitors": [
    {
      "name": "Acme",
      "pricing": "$10/user/mo",
      "features": {
        "Kanban boards": true,
        "Time tracking": false,
        "Gantt charts": true,
        "API access": true,
        "Free tier": true,
        "SSO": false
      }
    }
  ]
}
```

| Field | Type | Notes |
|-------|------|-------|
| `category` | string | Title for the teardown. Optional but recommended. |
| `features` | array of strings | The feature axis (matrix rows). Required, non-empty. |
| `competitors` | array of objects | One per competitor (matrix columns). Required, non-empty. |
| `competitors[].name` | string | Column header. Required. |
| `competitors[].pricing` | string | Free-form pricing, e.g. `"$10/user/mo"`. Shown as a row. |
| `competitors[].features` | object | Maps each feature name to its value (see below). |

### Feature values

A feature value may be any of:

| Value | Meaning | Matrix cell | Coverage weight |
|-------|---------|-------------|-----------------|
| `true` | Supported | `✓` | 1.0 |
| `false` / `null` / `""` | Not supported | `✗` | 0.0 |
| `"partial"` | Partially supported | `~` | 0.5 |
| any other string | Short note (e.g. `"Enterprise plan only"`) | the note text | 1.0 |

A feature missing from a competitor's `features` object is treated as `false`.

---

## Output

The default run prints:

- **Comparison matrix** — features as rows, competitors as columns, with a
  pricing row at the top. Uses `✓` / `✗` / `~` or inline note text.
- **Feature coverage** — `%` of features supported per competitor (partial =
  0.5), ranked from most to least complete.
- **Gaps & opportunities** — features offered by at most half of the field (or
  by none), surfaced as potential differentiation.

With `--json`, the same analysis is emitted as a structured object with
`category`, `feature_count`, `competitor_count`, `scores`, `ranking`, `gaps`,
and `opportunities` keys — suitable for piping into other tools.

---

## Examples

```bash
# Run the bundled example end-to-end
python scripts/competitive_matrix_builder.py competitors.json

# Author your own teardown
cp competitors.json my-market.json
# ...edit features + competitors...
python scripts/competitive_matrix_builder.py my-market.json --json > analysis.json
```

---

## Errors

The script fails fast with a clear message on:

- a missing input file (`file not found: ...`)
- malformed JSON (`malformed JSON in ...`)
- a missing/empty `features` or `competitors` list
- a competitor without a `name`

---

## Dependencies

None beyond Python 3 — the script uses only the standard library
(`argparse`, `sys`, `json`).
