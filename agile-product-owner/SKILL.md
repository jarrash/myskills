---
name: agile-product-owner
description: "Use this skill whenever agile product-ownership artifacts are involved — writing or refining user stories, defining acceptance criteria, sprint planning, or backlog grooming. This includes: turning a vague feature idea into INVEST-compliant user stories (\"As a … I want … so that …\"); writing Gherkin acceptance criteria (Given/When/Then); estimating stories with fibonacci story points; assembling a sprint plan that fits a team's capacity; prioritizing and grooming a backlog. Trigger whenever the user mentions \"user story,\" \"acceptance criteria,\" \"sprint,\" \"backlog,\" \"story points,\" \"INVEST,\" \"Gherkin,\" \"epic,\" or asks you to plan or estimate agile work. If product backlog content needs to be created, estimated, or organized, use this skill."
license: Proprietary
---

# Agile Product Owner Skill

## Quick Reference

| Task | Guide |
|------|-------|
| Generate a sprint plan that fits a capacity | `python scripts/user_story_generator.py sprint 30` |
| Generate stories for a feature theme | `python scripts/user_story_generator.py checkout 20` |
| Emit machine-readable backlog | add `--json` to any command |

---

## Generating User Stories & Sprint Plans

The `user_story_generator.py` script produces a coherent, INVEST-aligned set of
user stories that sum to roughly a requested capacity. Output is deterministic
per theme (the RNG is seeded from a hash of the theme), so the same command
always returns the same plan.

```bash
# Fill a 30-point sprint with a balanced mix of stories
python scripts/user_story_generator.py sprint 30

# Generate stories for a specific feature theme, ~20 points
python scripts/user_story_generator.py checkout 20

# Same, but as structured JSON for tooling / import
python scripts/user_story_generator.py onboarding 25 --json
```

**Positional arguments:**

1. `theme` — either `sprint` (mixes across themes) or a feature theme such as
   `checkout`, `onboarding`, `search`, `notifications`, `account`. Unknown
   themes fall back to a sensible default library.
2. `capacity` — sprint capacity in story points (e.g. `30`).

Each generated story includes:

- A short title
- The canonical **"As a … I want … so that …"** statement
- A **fibonacci** story-point estimate (1, 2, 3, 5, 8)
- A **priority** (Must / Should / Could)
- 2–4 **Gherkin** acceptance criteria (Given / When / Then)

The plan ends with a total-points line so you can confirm it lands near the
target capacity.

---

## Writing Good Stories (INVEST)

When authoring or reviewing stories by hand, hold each one to the INVEST
checklist:

- **I**ndependent — can be built without depending on another story's order
- **N**egotiable — describes the need, not a frozen spec
- **V**aluable — delivers visible value to a user or stakeholder
- **E**stimable — the team can size it; if not, split or spike it
- **S**mall — fits comfortably inside one sprint
- **T**estable — has clear, verifiable acceptance criteria

If a story fails one of these, split it, clarify it, or move it to a spike.

---

## Acceptance Criteria (Gherkin)

Prefer the Given/When/Then form for testable criteria:

```gherkin
Given a registered user with items in their cart
When they proceed to checkout
Then they are shown a shipping-address form
```

- **Given** establishes context / preconditions
- **When** is the action the user takes
- **Then** is the observable, verifiable outcome

Aim for 2–4 scenarios per story covering the happy path plus the most important
edge cases (empty state, validation failure, permissions).

---

## Backlog Grooming Checklist

- Re-estimate stories whose scope has changed
- Split anything larger than an 8 into smaller deliverable slices
- Confirm every story has acceptance criteria before it enters a sprint
- Re-prioritize by value vs. effort (Must / Should / Could)
- Remove or archive stale stories that no longer carry value

---

## Examples

**"Plan a 30-point sprint for me."**

```bash
python scripts/user_story_generator.py sprint 30
```

Returns a markdown sprint plan: several stories across themes, each with
estimate, priority, and Gherkin criteria, plus a total-points line near 30.

**"Give me checkout stories I can paste into Jira, machine-readable."**

```bash
python scripts/user_story_generator.py checkout 20 --json
```

Returns a JSON object with the theme, target/total points, and a `stories`
array you can import or transform.

---

## Dependencies

None beyond Python 3 and its standard library (`argparse`, `sys`, `json`,
`random`, `textwrap`). No third-party packages required.
