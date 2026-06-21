---
name: product-strategist
description: "Use this skill any time product strategy work is involved — framing a product vision or strategy, defining a North Star metric and its input drivers, or building OKRs that cascade from company → team → individual. This includes: writing or critiquing vision/strategy statements; turning a strategic theme (growth, retention, revenue, efficiency) into measurable objectives and key results; aligning teams (Product, Marketing/Growth, Engineering) under a shared company objective; drafting quarterly OKRs with baselines and targets; or pressure-testing whether goals ladder up coherently across levels. Trigger whenever the user mentions \"OKR,\" \"North Star metric,\" \"product strategy,\" \"vision,\" \"strategic theme,\" \"cascade,\" or asks how a company/team/individual goal connects to the level above it."
---

# Product Strategist Skill

## Quick Reference

| Task | Guide |
|------|-------|
| Generate an OKR cascade from a theme | `python scripts/okr_cascade_generator.py <theme>` |
| Get machine-readable OKRs | add `--json` |
| Set the planning period | add `--quarter "Q4 2026"` |

---

## When to Use

Reach for this skill when the work is about *direction and alignment*, not execution detail:

- Translating a one-line strategic theme into a structured set of objectives and key results.
- Making sure a company objective actually decomposes into team objectives, and team objectives into individual contributions — with no orphaned or floating goals.
- Framing a North Star metric and the 3-5 input metrics that move it.
- Sanity-checking an existing OKR draft for measurability (does every KR have a metric, a baseline, and a target?) and for laddering (does each level visibly support the one above it?).

---

## OKR Cascade Generator

**Read [scripts/okr_cascade_generator.py](scripts/okr_cascade_generator.py) — it is a standalone, standard-library-only script.**

The first positional argument is the strategic theme. Built-in themes carry tailored content:

- `growth` — acquisition, activation, and top-of-funnel expansion.
- `retention` — engagement, churn reduction, and habit formation.
- `revenue` — monetization, expansion revenue, and unit economics.
- `efficiency` — cost-to-serve, velocity, and operational leverage.

Any other theme falls back to a coherent generic cascade so the tool never fails on an unknown input.

### Output

The script prints a three-level hierarchy:

1. **Company Objective** — one aspirational objective with a named North Star metric and 3 measurable Key Results (baseline → target).
2. **Team Objectives** — 2-3 teams (e.g. Product, Marketing/Growth, Engineering), each with Key Results that explicitly ladder up to a company KR.
3. **Individual (IC) OKRs** — example objectives for individual contributors that support a specific team objective.

Every Key Result is measurable: it names a metric, a baseline, and a target.

### Examples

```bash
# Default cascade for growth, current default quarter
python scripts/okr_cascade_generator.py growth

# Retention theme for a specific quarter
python scripts/okr_cascade_generator.py retention --quarter "Q4 2026"

# Structured output for piping into other tools
python scripts/okr_cascade_generator.py revenue --json

# Unknown theme — uses the generic fallback
python scripts/okr_cascade_generator.py "developer-experience"
```

---

## How to Frame a Good Cascade

When adapting the generated output (or writing one by hand), hold to these principles:

- **One North Star per company objective.** Everything below should be a leading indicator of it.
- **Ladder explicitly.** Each team KR should reference the company KR it advances; each IC OKR should name the team objective it serves. If you can't draw the line up, the goal is orphaned — cut or rewrite it.
- **Make every KR a number.** A KR without a metric, a baseline, and a target is an aspiration, not a key result.
- **Keep it to 3-5 KRs per objective.** More than that signals the objective is really several objectives.
- **Outcomes over outputs.** "Ship feature X" is a task; "lift activation rate from 32% to 45%" is a key result.

---

## Dependencies

None beyond Python 3. The script uses only the standard library (`argparse`, `sys`, `json`, `textwrap`).
