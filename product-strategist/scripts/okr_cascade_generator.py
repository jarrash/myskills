#!/usr/bin/env python3
"""OKR Cascade Generator.

Turns a one-word strategic theme into a coherent three-level OKR cascade:
Company -> Team -> Individual (IC). Every Key Result is measurable
(metric, baseline, target) and each level explicitly ladders up to the one above.

Standard library only.

Usage:
    python okr_cascade_generator.py growth
    python okr_cascade_generator.py retention --quarter "Q4 2026"
    python okr_cascade_generator.py revenue --json
"""

import argparse
import json
import sys
import textwrap

DEFAULT_QUARTER = "Q3 2026"


def kr(metric, baseline, target, unit=""):
    """Build a measurable key result record."""
    return {
        "metric": metric,
        "baseline": baseline,
        "target": target,
        "unit": unit,
    }


def _generic_cascade(theme):
    """Coherent fallback for any theme without a hand-tuned template."""
    pretty = theme.strip().replace("-", " ").replace("_", " ").title()
    north_star = f"{pretty} Index (composite of leading {theme} indicators)"
    return {
        "theme": theme,
        "north_star_metric": north_star,
        "company": {
            "objective": f"Make measurable, durable progress on {pretty}",
            "key_results": [
                kr(f"{pretty} Index", "100 (indexed)", "130 (indexed)"),
                kr(f"% of roadmap tied to {theme}", "40%", "70%"),
                kr(f"Quarterly {theme} review confidence score", "5.5/10", "8.0/10"),
            ],
        },
        "teams": [
            {
                "team": "Product",
                "objective": f"Ship the highest-leverage {theme} bets",
                "ladders_to": f"{pretty} Index",
                "key_results": [
                    kr(f"Validated {theme} experiments shipped", "3 / quarter", "8 / quarter"),
                    kr(f"Win rate of {theme} experiments", "25%", "40%"),
                ],
            },
            {
                "team": "Engineering",
                "objective": f"Build the platform capabilities {theme} depends on",
                "ladders_to": f"% of roadmap tied to {theme}",
                "key_results": [
                    kr(f"Core {theme} capabilities delivered", "1 / quarter", "4 / quarter"),
                    kr("Lead time for experiment instrumentation", "10 days", "3 days"),
                ],
            },
        ],
        "individuals": [
            {
                "role": "Senior PM (Core)",
                "supports_team_objective": f"Ship the highest-leverage {theme} bets",
                "key_results": [
                    kr(f"Own and ship {theme} experiments end-to-end", "1 / quarter", "3 / quarter"),
                    kr("Experiment hypotheses backed by data", "60%", "100%"),
                ],
            },
            {
                "role": "Software Engineer (Platform)",
                "supports_team_objective": f"Build the platform capabilities {theme} depends on",
                "key_results": [
                    kr("Reusable instrumentation components shipped", "0", "2"),
                    kr("Mean time to add a new metric", "4 days", "1 day"),
                ],
            },
        ],
    }


def _growth_cascade():
    return {
        "theme": "growth",
        "north_star_metric": "Weekly Active Accounts (WAA)",
        "company": {
            "objective": "Become the default choice in our category by accelerating sustainable growth",
            "key_results": [
                kr("Weekly Active Accounts (WAA)", "120,000", "180,000"),
                kr("New activated accounts per quarter", "22,000", "40,000"),
                kr("Organic share of new signups", "38%", "55%"),
            ],
        },
        "teams": [
            {
                "team": "Marketing / Growth",
                "objective": "Open the top of the funnel and convert more visitors to activated accounts",
                "ladders_to": "New activated accounts per quarter",
                "key_results": [
                    kr("Qualified signups per quarter", "35,000", "60,000"),
                    kr("Landing-page visitor -> signup conversion", "4.2%", "7.0%"),
                    kr("Organic signups per quarter", "13,000", "26,000"),
                ],
            },
            {
                "team": "Product",
                "objective": "Get new users to first value faster so more of them activate",
                "ladders_to": "New activated accounts per quarter",
                "key_results": [
                    kr("Signup -> activation rate", "48%", "65%"),
                    kr("Median time to first value (TTFV)", "26 min", "8 min"),
                    kr("Day-7 returning new accounts", "31%", "45%"),
                ],
            },
            {
                "team": "Engineering",
                "objective": "Make onboarding fast, reliable, and instrumented end-to-end",
                "ladders_to": "Signup -> activation rate",
                "key_results": [
                    kr("Onboarding funnel p95 load time", "3.1 s", "1.2 s"),
                    kr("Signup flow error rate", "2.4%", "0.5%"),
                    kr("Funnel events with reliable tracking", "70%", "100%"),
                ],
            },
        ],
        "individuals": [
            {
                "role": "Growth PM",
                "supports_team_objective": "Get new users to first value faster so more of them activate",
                "key_results": [
                    kr("Activation experiments shipped", "2 / quarter", "6 / quarter"),
                    kr("Cumulative lift to signup -> activation rate", "+0 pts", "+10 pts"),
                ],
            },
            {
                "role": "Performance Marketer",
                "supports_team_objective": "Open the top of the funnel and convert more visitors to activated accounts",
                "key_results": [
                    kr("Cost per qualified signup (CPQS)", "$42", "$28"),
                    kr("Paid channels above target ROAS", "1 of 4", "3 of 4"),
                ],
            },
            {
                "role": "Frontend Engineer (Onboarding)",
                "supports_team_objective": "Make onboarding fast, reliable, and instrumented end-to-end",
                "key_results": [
                    kr("Onboarding p95 load time on owned screens", "3.1 s", "1.0 s"),
                    kr("Tracked, validated funnel events owned", "60%", "100%"),
                ],
            },
        ],
    }


def _retention_cascade():
    return {
        "theme": "retention",
        "north_star_metric": "12-Month Net Revenue Retention (NRR) / Day-30 Active Rate",
        "company": {
            "objective": "Turn new users into long-term, habitual customers",
            "key_results": [
                kr("Day-30 active rate (new cohorts)", "34%", "50%"),
                kr("Quarterly logo churn", "4.5%", "2.5%"),
                kr("Net Revenue Retention (NRR)", "98%", "112%"),
            ],
        },
        "teams": [
            {
                "team": "Product",
                "objective": "Build habit-forming core loops that bring users back",
                "ladders_to": "Day-30 active rate (new cohorts)",
                "key_results": [
                    kr("Weekly active / monthly active ratio (stickiness)", "0.41", "0.55"),
                    kr("Users reaching the core habit milestone in week 1", "29%", "48%"),
                    kr("Feature adoption of retention drivers", "37%", "60%"),
                ],
            },
            {
                "team": "Customer Success / Lifecycle",
                "objective": "Catch at-risk accounts before they churn and re-engage dormant users",
                "ladders_to": "Quarterly logo churn",
                "key_results": [
                    kr("At-risk accounts saved (health-score recovery)", "120 / quarter", "300 / quarter"),
                    kr("Dormant-user reactivation rate", "6%", "15%"),
                    kr("Quarterly logo churn", "4.5%", "2.5%"),
                ],
            },
            {
                "team": "Engineering",
                "objective": "Ship reliable lifecycle messaging and a fast, stable core experience",
                "ladders_to": "Weekly active / monthly active ratio (stickiness)",
                "key_results": [
                    kr("Lifecycle message delivery success rate", "92%", "99.5%"),
                    kr("Core experience crash-free sessions", "97.5%", "99.8%"),
                    kr("p95 latency on core retention surfaces", "900 ms", "350 ms"),
                ],
            },
        ],
        "individuals": [
            {
                "role": "Retention PM",
                "supports_team_objective": "Build habit-forming core loops that bring users back",
                "key_results": [
                    kr("Habit-loop experiments shipped", "2 / quarter", "5 / quarter"),
                    kr("Lift to week-1 habit-milestone rate", "+0 pts", "+12 pts"),
                ],
            },
            {
                "role": "Lifecycle Marketing Manager",
                "supports_team_objective": "Catch at-risk accounts before they churn and re-engage dormant users",
                "key_results": [
                    kr("Reactivation campaigns launched and measured", "1 / quarter", "4 / quarter"),
                    kr("Reactivation campaign conversion rate", "5%", "14%"),
                ],
            },
            {
                "role": "Backend Engineer (Messaging)",
                "supports_team_objective": "Ship reliable lifecycle messaging and a fast, stable core experience",
                "key_results": [
                    kr("Lifecycle delivery success on owned pipelines", "92%", "99.9%"),
                    kr("Mean delivery latency for triggered messages", "45 s", "5 s"),
                ],
            },
        ],
    }


def _revenue_cascade():
    return {
        "theme": "revenue",
        "north_star_metric": "Annual Recurring Revenue (ARR)",
        "company": {
            "objective": "Build a durable, efficient revenue engine",
            "key_results": [
                kr("Annual Recurring Revenue (ARR)", "$24M", "$34M"),
                kr("Net Revenue Retention (NRR)", "104%", "118%"),
                kr("Gross margin", "71%", "78%"),
            ],
        },
        "teams": [
            {
                "team": "Product",
                "objective": "Expand monetization surfaces and drive account expansion",
                "ladders_to": "Net Revenue Retention (NRR)",
                "key_results": [
                    kr("Expansion ARR from in-product upgrades", "$1.8M", "$4.5M"),
                    kr("Paid feature attach rate", "22%", "38%"),
                    kr("Free -> paid conversion rate", "3.1%", "5.5%"),
                ],
            },
            {
                "team": "Sales / Revenue",
                "objective": "Win and grow high-value accounts efficiently",
                "ladders_to": "Annual Recurring Revenue (ARR)",
                "key_results": [
                    kr("New-business ARR booked", "$6.0M", "$9.5M"),
                    kr("Average contract value (ACV)", "$14k", "$20k"),
                    kr("Sales cycle length", "68 days", "45 days"),
                ],
            },
            {
                "team": "Engineering",
                "objective": "Make billing and packaging flexible, accurate, and cheap to run",
                "ladders_to": "Gross margin",
                "key_results": [
                    kr("Billing accuracy (invoices without correction)", "96%", "99.9%"),
                    kr("Infra cost per $1 of revenue served", "$0.29", "$0.22"),
                    kr("Time to ship a new pricing plan", "6 weeks", "1 week"),
                ],
            },
        ],
        "individuals": [
            {
                "role": "Monetization PM",
                "supports_team_objective": "Expand monetization surfaces and drive account expansion",
                "key_results": [
                    kr("Pricing/packaging experiments shipped", "1 / quarter", "4 / quarter"),
                    kr("Incremental expansion ARR owned", "$0", "$1.2M"),
                ],
            },
            {
                "role": "Account Executive",
                "supports_team_objective": "Win and grow high-value accounts efficiently",
                "key_results": [
                    kr("Quota attainment", "85%", "110%"),
                    kr("Pipeline coverage of target", "2.1x", "3.5x"),
                ],
            },
            {
                "role": "Backend Engineer (Billing)",
                "supports_team_objective": "Make billing and packaging flexible, accurate, and cheap to run",
                "key_results": [
                    kr("Billing accuracy on owned services", "96%", "99.99%"),
                    kr("Cost to compute and issue an invoice", "$0.40", "$0.12"),
                ],
            },
        ],
    }


def _efficiency_cascade():
    return {
        "theme": "efficiency",
        "north_star_metric": "Output per Engineer-Week (value shipped / cost)",
        "company": {
            "objective": "Do dramatically more with the resources we already have",
            "key_results": [
                kr("Output per engineer-week (indexed)", "100", "140"),
                kr("Cost to serve per active account", "$1.90", "$1.20"),
                kr("Operating expense as % of revenue", "62%", "50%"),
            ],
        },
        "teams": [
            {
                "team": "Engineering",
                "objective": "Increase shipping velocity while lowering run cost",
                "ladders_to": "Output per engineer-week (indexed)",
                "key_results": [
                    kr("Median PR lead time (open -> merge)", "3.2 days", "1.0 day"),
                    kr("Deployment frequency", "12 / week", "40 / week"),
                    kr("Cloud spend per active account", "$1.10", "$0.65"),
                ],
            },
            {
                "team": "Product",
                "objective": "Stop low-value work and focus the roadmap on leverage",
                "ladders_to": "Operating expense as % of revenue",
                "key_results": [
                    kr("Roadmap items with a measured outcome", "45%", "90%"),
                    kr("Initiatives killed after failing success criteria", "1 / quarter", "5 / quarter"),
                    kr("Share of capacity on top-quartile bets", "40%", "70%"),
                ],
            },
            {
                "team": "Operations",
                "objective": "Automate manual work and cut cost to serve",
                "ladders_to": "Cost to serve per active account",
                "key_results": [
                    kr("Manual tickets per 1,000 accounts", "18", "7"),
                    kr("Processes automated end-to-end", "3", "12"),
                    kr("Cost to serve per active account", "$1.90", "$1.20"),
                ],
            },
        ],
        "individuals": [
            {
                "role": "Staff Engineer (DevEx)",
                "supports_team_objective": "Increase shipping velocity while lowering run cost",
                "key_results": [
                    kr("CI pipeline median runtime", "22 min", "6 min"),
                    kr("Flaky-test rate on critical suites", "9%", "1%"),
                ],
            },
            {
                "role": "Product Operations Analyst",
                "supports_team_objective": "Automate manual work and cut cost to serve",
                "key_results": [
                    kr("Manual workflows automated and owned", "0", "4"),
                    kr("Hours of manual ops saved per week", "0", "30"),
                ],
            },
            {
                "role": "Group PM",
                "supports_team_objective": "Stop low-value work and focus the roadmap on leverage",
                "key_results": [
                    kr("Initiatives with explicit success criteria", "50%", "100%"),
                    kr("Low-performing initiatives sunset", "0", "3"),
                ],
            },
        ],
    }


THEMES = {
    "growth": _growth_cascade,
    "retention": _retention_cascade,
    "revenue": _revenue_cascade,
    "efficiency": _efficiency_cascade,
}


def build_cascade(theme):
    builder = THEMES.get(theme.strip().lower())
    if builder:
        return builder()
    return _generic_cascade(theme)


def _format_kr(item):
    unit = (" " + item["unit"]) if item["unit"] else ""
    return "{metric}: {baseline}{u} -> {target}{u}".format(
        metric=item["metric"],
        baseline=item["baseline"],
        target=item["target"],
        u=unit,
    )


def render_text(cascade, quarter):
    lines = []
    theme = cascade["theme"]
    lines.append("=" * 72)
    lines.append("OKR CASCADE  |  Theme: {theme}  |  {quarter}".format(
        theme=theme.upper(), quarter=quarter))
    lines.append("North Star Metric: {nsm}".format(nsm=cascade["north_star_metric"]))
    lines.append("=" * 72)
    lines.append("")

    # Company level
    company = cascade["company"]
    lines.append("COMPANY OBJECTIVE")
    for wrapped in textwrap.wrap(company["objective"], width=66):
        lines.append("  " + wrapped)
    lines.append("  Key Results:")
    for item in company["key_results"]:
        lines.append("    - " + _format_kr(item))
    lines.append("")

    # Team level
    lines.append("TEAM OBJECTIVES")
    for team in cascade["teams"]:
        lines.append("  [{team}]".format(team=team["team"]))
        for wrapped in textwrap.wrap(team["objective"], width=62):
            lines.append("    " + wrapped)
        lines.append("    ^ ladders up to company KR: {kr}".format(kr=team["ladders_to"]))
        lines.append("    Key Results:")
        for item in team["key_results"]:
            lines.append("      - " + _format_kr(item))
        lines.append("")

    # Individual level
    lines.append("INDIVIDUAL (IC) OKRs")
    for person in cascade["individuals"]:
        lines.append("  <{role}>".format(role=person["role"]))
        lines.append("    ^ supports team objective: {obj}".format(
            obj=person["supports_team_objective"]))
        lines.append("    Key Results:")
        for item in person["key_results"]:
            lines.append("      - " + _format_kr(item))
        lines.append("")

    lines.append("-" * 72)
    lines.append("Every KR above is measurable (baseline -> target) and ladders up to "
                 "the level above it.")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate a 3-level OKR cascade (Company -> Team -> Individual) "
                    "from a strategic theme.")
    parser.add_argument(
        "theme",
        help="Strategic theme, e.g. growth, retention, revenue, efficiency "
             "(any other value uses a generic fallback).")
    parser.add_argument(
        "--quarter",
        default=DEFAULT_QUARTER,
        help='Planning period label (default: "%s").' % DEFAULT_QUARTER)
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit structured JSON instead of formatted text.")

    args = parser.parse_args(argv)

    cascade = build_cascade(args.theme)
    cascade["quarter"] = args.quarter

    if args.as_json:
        print(json.dumps(cascade, indent=2))
    else:
        print(render_text(cascade, args.quarter))
    return 0


if __name__ == "__main__":
    sys.exit(main())
