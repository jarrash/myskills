# myskills

A collection of Claude Code skills for product, design, and growth work. Each
skill is a self-contained directory with a `SKILL.md` (what it does and when to
use it) and one or more zero-dependency Python scripts (standard library only,
Python 3).

## Skills

| Skill | What it does | Example |
|-------|--------------|---------|
| [`product-manager-toolkit`](product-manager-toolkit/) | RICE-prioritize a backlog and pick what fits your capacity | `python product-manager-toolkit/scripts/rice_prioritizer.py product-manager-toolkit/features.csv --capacity 20` |
| [`agile-product-owner`](agile-product-owner/) | Generate INVEST user stories with Gherkin acceptance criteria for a sprint | `python agile-product-owner/scripts/user_story_generator.py sprint 30` |
| [`product-strategist`](product-strategist/) | Build a company → team → individual OKR cascade for a theme | `python product-strategist/scripts/okr_cascade_generator.py growth` |
| [`ux-researcher-designer`](ux-researcher-designer/) | Generate realistic user personas for research and design | `python ux-researcher-designer/scripts/persona_generator.py` |
| [`ui-design-system`](ui-design-system/) | Generate design tokens (color/type/spacing) from a brand color | `python ui-design-system/scripts/design_token_generator.py "#0066CC" modern css` |
| [`competitive-teardown`](competitive-teardown/) | Build a competitive feature matrix with coverage scores and gaps | `python competitive-teardown/scripts/competitive_matrix_builder.py competitive-teardown/competitors.json` |
| [`landing-page-generator`](landing-page-generator/) | Scaffold a marketing landing page (React TSX + Tailwind, or HTML) | `python landing-page-generator/scripts/landing_page_scaffolder.py landing-page-generator/config.json --format tsx` |
| [`saas-scaffolder`](saas-scaffolder/) | Bootstrap a SaaS project skeleton (dirs, package.json, env, stubs) | `python saas-scaffolder/scripts/project_bootstrapper.py saas-scaffolder/config.json` |

> The skills that take an input file (`features.csv`, `competitors.json`,
> `config.json`) ship a ready-to-run sample inside their own directory — the
> commands above reference those samples directly. When you run a skill against
> your own data, point it at your file instead.

Most scripts also support a `--json` flag for machine-readable output. See each
skill's `SKILL.md` for the full options and input schema.

## Conventions

- **No third-party dependencies** — every script runs on a stock Python 3.
- **Each skill is independent** — copy a single skill directory into another
  project and it works on its own.
- The `pptx` skill under [`.claude/skills/`](.claude/skills/) is a vendored
  skill (tracked in `skills-lock.json`) and follows the same format.
