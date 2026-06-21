---
name: ux-researcher-designer
description: "Use this skill any time UX research or research-driven design artifacts are involved — as input, output, or both. This includes: planning and conducting UX research; generating user personas; writing user interview guides and discussion scripts; building customer journey maps and experience maps; planning usability tests (tasks, scenarios, metrics, recruiting); and synthesizing research findings into themes, insights, and recommendations. Trigger whenever the user mentions \"persona,\" \"user research,\" \"interview guide,\" \"journey map,\" \"usability test,\" \"affinity mapping,\" \"research synthesis,\" or asks to understand, model, or design for users. If a UX research or persona artifact needs to be planned, created, or analyzed, use this skill."
---

# UX Researcher & Designer Skill

## Quick Reference

| Task | Guide |
|------|-------|
| Generate user personas | `python scripts/persona_generator.py` |
| Write an interview guide | See [Interview Guides](#interview-guides) |
| Build a journey map | See [Journey Maps](#journey-maps) |
| Plan a usability test | See [Usability Testing](#usability-testing) |
| Synthesize research | See [Synthesizing Research](#synthesizing-research) |

---

## Generating Personas

The fastest way to produce distinct, plausible personas is the bundled script. It uses only the Python 3 standard library, so it runs anywhere with no install step.

```bash
# 3 personas, formatted markdown cards
python scripts/persona_generator.py

# Tailor to a product and control how many
python scripts/persona_generator.py --count 5 --product "budgeting app"

# Reproducible output for sharing or testing
python scripts/persona_generator.py --seed 42

# Structured JSON for piping into other tools
python scripts/persona_generator.py --count 2 --product "budgeting app" --json
```

| Flag | Default | Purpose |
|------|---------|---------|
| `--count N` | `3` | Number of personas to generate |
| `--product "<text>"` | none | Tailors goals, frustrations, and channels to a product context |
| `--seed N` | random | Fixes the random seed for reproducible output |
| `--json` | off | Emits structured JSON instead of formatted text |

Each persona includes a name, archetype/role, age, bio, three goals, three
frustrations, motivations, tech-savviness, preferred channels, and a
representative quote. **Treat generated personas as a fast first draft** —
they are seeded from a trait library and should be grounded in real research
(interviews, analytics, support tickets) before driving product decisions.

---

## Interview Guides

A good guide moves from broad to specific and stays open-ended.

1. **Warm-up** — easy rapport-building questions ("Tell me about a typical day…").
2. **Context** — how the problem shows up in their life today, without your product.
3. **Tasks & behaviors** — walk through the last time they did the relevant task.
4. **Pain points** — where it breaks down; ask for stories, not opinions.
5. **Wrap-up** — anything missed, plus thanks.

**Do:** ask "tell me about the last time…", probe with "why?" and "what happened next?", stay silent to let them fill the gap.
**Avoid:** leading questions ("Wouldn't it be great if…"), yes/no questions, pitching your solution, asking them to predict future behavior.

---

## Journey Maps

Map a single persona completing a single scenario end to end.

- **Stages** — the high-level phases (e.g. Awareness → Consideration → Onboarding → Use → Renewal).
- **For each stage capture:** actions, thoughts, emotions (highs/lows), touchpoints/channels, and pain points.
- **Opportunities** — for each pain point, note a design or product opportunity.
- Identify the **emotional low point**; it is usually the highest-leverage place to improve.

---

## Usability Testing

Plan before you recruit.

1. **Goals** — what decisions will the test inform? Write 3-5 research questions.
2. **Tasks** — realistic, scenario-framed ("You want to split a bill with a friend — do that"), never instructional ("Click the Split button").
3. **Metrics** — success/completion rate, time on task, error count, and subjective ease (e.g. SEQ or SUS).
4. **Recruiting** — 5-8 participants per segment catches most major issues for qualitative tests.
5. **Protocol** — think-aloud, no leading, note where users hesitate or backtrack.

---

## Synthesizing Research

Turn raw notes into decisions.

1. **Capture** observations as individual notes (one finding per note).
2. **Affinity map** — cluster related notes into themes.
3. **Name themes** as insights — a statement plus the evidence behind it.
4. **Prioritize** by frequency × severity × business impact.
5. **Recommend** — pair each insight with a concrete, testable design action.

---

## Dependencies

- Python 3 (standard library only) — for `scripts/persona_generator.py`. No `pip install` required.
