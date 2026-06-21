#!/usr/bin/env python3
"""Generate distinct, plausible UX user personas.

Standard library only (argparse, sys, json, random). Runs with no arguments.

Examples:
    python persona_generator.py
    python persona_generator.py --count 5 --product "budgeting app"
    python persona_generator.py --seed 42 --json
"""

import argparse
import json
import random
import sys

# --- Trait library --------------------------------------------------------

FIRST_NAMES = [
    "Maya", "Daniel", "Priya", "Marcus", "Sofia", "Liam", "Aisha", "Noah",
    "Elena", "Kenji", "Grace", "Omar", "Lucia", "Theo", "Nadia", "Carlos",
    "Ingrid", "Raj", "Hannah", "Diego", "Yuki", "Fatima", "Owen", "Zara",
]

LAST_NAMES = [
    "Chen", "Okafor", "Patel", "Rodriguez", "Novak", "Kim", "Hassan",
    "Lindqvist", "Santos", "Müller", "Tanaka", "Ferreira", "Adebayo",
    "Walsh", "Kowalski", "Nguyen", "Rossi", "Khan", "Larsen", "Mwangi",
]

ARCHETYPES = [
    {
        "role": "The Busy Professional",
        "age_range": (30, 45),
        "tech": "High — early adopter, comfortable across devices",
        "bio": "Juggles a demanding career and a packed personal calendar, and "
               "values tools that save time over tools with the most features.",
        "goals": [
            "Get tasks done in as few steps as possible",
            "Stay organized across work and personal life",
            "Avoid wasting time learning new tools",
        ],
        "frustrations": [
            "Apps that bury common actions behind menus",
            "Having to re-enter information that's already known",
            "Slow load times during a quick session",
        ],
        "motivations": "Efficiency, control, and a sense of being on top of things.",
        "channels": ["Mobile app", "Email", "Desktop web"],
        "quotes": [
            "If it takes more than a minute, I'll just do it later — or never.",
            "I don't want a tutorial, I want it to work the way I expect.",
        ],
    },
    {
        "role": "The Cautious Newcomer",
        "age_range": (50, 68),
        "tech": "Low to moderate — prefers familiar patterns, wary of mistakes",
        "bio": "Adopts technology when it clearly helps, but worries about making "
               "an irreversible mistake and appreciates clear guidance.",
        "goals": [
            "Feel confident nothing will break or be lost",
            "Understand exactly what each step does",
            "Get help quickly when stuck",
        ],
        "frustrations": [
            "Jargon and unexplained icons",
            "Fear of clicking the wrong thing",
            "Tiny text and cluttered screens",
        ],
        "motivations": "Reassurance, simplicity, and trust that the tool is safe.",
        "channels": ["Phone support", "Desktop web", "Email"],
        "quotes": [
            "I just want to be sure I won't mess something up.",
            "Can you tell me, step by step, what I'm supposed to do?",
        ],
    },
    {
        "role": "The Power User",
        "age_range": (24, 38),
        "tech": "Very high — customizes everything, uses keyboard shortcuts",
        "bio": "Pushes products to their limits, integrates them with other "
               "tools, and gets frustrated when forced down a single path.",
        "goals": [
            "Customize the experience to fit a personal workflow",
            "Automate or speed up repetitive actions",
            "Access advanced settings and data exports",
        ],
        "frustrations": [
            "Oversimplified interfaces with no advanced options",
            "Lack of keyboard shortcuts or integrations",
            "Being treated like a beginner",
        ],
        "motivations": "Mastery, efficiency, and bending tools to their will.",
        "channels": ["Desktop web", "API / integrations", "Community forums"],
        "quotes": [
            "Just give me the settings and get out of my way.",
            "If I can't export it or automate it, it doesn't fit my workflow.",
        ],
    },
    {
        "role": "The Budget-Conscious Student",
        "age_range": (18, 26),
        "tech": "High — mobile-first, fluent but value-driven",
        "bio": "Lives on a tight budget, compares options carefully, and is quick "
               "to abandon anything that feels overpriced or pushy.",
        "goals": [
            "Get maximum value at the lowest cost",
            "Try before committing money",
            "Do everything from a phone",
        ],
        "frustrations": [
            "Hidden fees and surprise charges",
            "Forced sign-ups before seeing value",
            "Experiences that don't work well on mobile",
        ],
        "motivations": "Saving money, flexibility, and not feeling locked in.",
        "channels": ["Mobile app", "Social media", "Chat support"],
        "quotes": [
            "Is there a free version? I'm not paying until I know it's worth it.",
            "If it's clunky on my phone, I'm out.",
        ],
    },
    {
        "role": "The Overwhelmed Caregiver",
        "age_range": (35, 55),
        "tech": "Moderate — capable but time- and attention-starved",
        "bio": "Manages a household and the needs of others, often using apps in "
               "short, interrupted bursts with little patience for friction.",
        "goals": [
            "Handle essential tasks quickly between interruptions",
            "Reduce mental load and keep track of details",
            "Trust the tool to remember things so they don't have to",
        ],
        "frustrations": [
            "Losing progress when interrupted",
            "Too many decisions or notifications",
            "Steps that require full concentration",
        ],
        "motivations": "Peace of mind, less stress, and reclaiming time.",
        "channels": ["Mobile app", "SMS / notifications", "Email"],
        "quotes": [
            "I have about thirty seconds before someone needs me again.",
            "Please just remember it for me so I don't have to.",
        ],
    },
    {
        "role": "The Skeptical Decision-Maker",
        "age_range": (40, 58),
        "tech": "Moderate to high — pragmatic, results-oriented",
        "bio": "Evaluates tools for a team or organization and needs proof of "
               "value, reliability, and security before committing.",
        "goals": [
            "Justify the choice to stakeholders",
            "Minimize risk to the team and the budget",
            "See measurable results quickly",
        ],
        "frustrations": [
            "Vague claims without evidence",
            "Unclear pricing or contract terms",
            "Poor security or compliance documentation",
        ],
        "motivations": "Accountability, ROI, and protecting their reputation.",
        "channels": ["Desktop web", "Email", "Sales / account manager"],
        "quotes": [
            "Show me the numbers — what does this actually save us?",
            "I need to be able to defend this decision later.",
        ],
    },
]


def _slugify(text):
    return "".join(c.lower() if c.isalnum() else "-" for c in text).strip("-")


def _tailor(items, product):
    """Lightly tailor a list of trait strings to a product context."""
    if not product:
        return list(items)
    tailored = list(items)
    # Append one product-specific line so personas read as on-topic.
    tailored.append("Wants {} to fit naturally into existing habits".format(product))
    return tailored[:4]


def generate_personas(count, product=None):
    archetypes = ARCHETYPES[:]
    random.shuffle(archetypes)

    used_names = set()
    personas = []
    for i in range(count):
        arch = archetypes[i % len(archetypes)]

        # Ensure unique names even when archetypes repeat.
        while True:
            name = "{} {}".format(
                random.choice(FIRST_NAMES), random.choice(LAST_NAMES)
            )
            if name not in used_names:
                used_names.add(name)
                break

        age = random.randint(*arch["age_range"])
        bio = arch["bio"]
        goals = list(arch["goals"])
        frustrations = list(arch["frustrations"])
        quote = random.choice(arch["quotes"])

        if product:
            bio = "{} Currently exploring {} to address this.".format(bio, product)
            goals = _tailor(goals, product)

        persona = {
            "name": name,
            "archetype": arch["role"],
            "age": age,
            "bio": bio,
            "goals": goals[:3] if not product else goals,
            "frustrations": frustrations[:3],
            "motivations": arch["motivations"],
            "tech_savviness": arch["tech"],
            "preferred_channels": list(arch["channels"]),
            "quote": quote,
        }
        if product:
            persona["product_context"] = product
        personas.append(persona)

    return personas


def format_persona(p, index):
    lines = []
    lines.append("## {}. {}".format(index, p["name"]))
    lines.append("")
    lines.append("**{}**  |  Age {}".format(p["archetype"], p["age"]))
    if p.get("product_context"):
        lines.append("")
        lines.append("_Product context: {}_".format(p["product_context"]))
    lines.append("")
    lines.append("> \"{}\"".format(p["quote"]))
    lines.append("")
    lines.append("**Bio**")
    lines.append(p["bio"])
    lines.append("")
    lines.append("**Goals**")
    for g in p["goals"]:
        lines.append("- {}".format(g))
    lines.append("")
    lines.append("**Frustrations / Pain Points**")
    for f in p["frustrations"]:
        lines.append("- {}".format(f))
    lines.append("")
    lines.append("**Motivations**")
    lines.append(p["motivations"])
    lines.append("")
    lines.append("**Tech-Savviness**")
    lines.append(p["tech_savviness"])
    lines.append("")
    lines.append("**Preferred Channels**")
    lines.append(", ".join(p["preferred_channels"]))
    lines.append("")
    lines.append("---")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate distinct, plausible UX user personas.",
    )
    parser.add_argument(
        "--count", type=int, default=3,
        help="Number of personas to generate (default: 3).",
    )
    parser.add_argument(
        "--product", type=str, default=None,
        help="Product name/description to tailor personas to.",
    )
    parser.add_argument(
        "--seed", type=int, default=None,
        help="Random seed for reproducible output.",
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Emit structured JSON instead of formatted text.",
    )
    args = parser.parse_args(argv)

    if args.count < 1:
        parser.error("--count must be at least 1")

    if args.seed is not None:
        random.seed(args.seed)

    personas = generate_personas(args.count, args.product)

    if args.json:
        payload = {"count": len(personas), "personas": personas}
        if args.product:
            payload["product"] = args.product
        print(json.dumps(payload, indent=2))
        return 0

    header = "# User Personas"
    if args.product:
        header += " — {}".format(args.product)
    print(header)
    print()
    for i, p in enumerate(personas, start=1):
        print(format_persona(p, i))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
