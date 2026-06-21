#!/usr/bin/env python3
"""Generate INVEST-aligned user stories that fit a sprint capacity.

Standard library only. Deterministic per theme: the RNG is seeded from a
hash of the theme so the same command always yields the same plan.

Usage:
    python user_story_generator.py sprint 30
    python user_story_generator.py checkout 20
    python user_story_generator.py onboarding 25 --json
"""

import argparse
import json
import random
import sys
import textwrap

FIBONACCI = [1, 2, 3, 5, 8]
PRIORITIES = ["Must", "Should", "Could"]

# A small fixed library of story templates keyed by theme. Each template is a
# (role, goal, benefit, [acceptance criteria]) tuple. Acceptance criteria are
# Gherkin (Given / When / Then) tuples.
STORY_LIBRARY = {
    "checkout": [
        (
            "a returning shopper",
            "save my payment details securely",
            "I can check out faster next time",
            [
                ("I am logged in with items in my cart", "I enter a new card and choose to save it",
                 "the card is stored against my account in tokenized form"),
                ("I have a saved card", "I return to checkout",
                 "the saved card is offered as a one-click payment option"),
                ("I attempt to save an invalid card number", "I submit the payment form",
                 "I see an inline validation error and the card is not stored"),
            ],
        ),
        (
            "a shopper",
            "see shipping costs before I pay",
            "I am not surprised by the final total",
            [
                ("I have items in my cart", "I reach the shipping step",
                 "the shipping cost is shown and added to the order total"),
                ("I change my shipping address", "the new address is in a different zone",
                 "the shipping cost recalculates automatically"),
            ],
        ),
        (
            "a guest user",
            "check out without creating an account",
            "I can buy quickly without extra friction",
            [
                ("I have items in my cart and am not logged in", "I choose guest checkout",
                 "I can complete the purchase with only an email and shipping address"),
                ("I complete a guest order", "the confirmation page loads",
                 "I am offered the option to create an account from my order details"),
            ],
        ),
        (
            "a shopper",
            "apply a promo code at checkout",
            "I get the discount I was promised",
            [
                ("I have a valid promo code", "I apply it at checkout",
                 "the discount is reflected in the order total"),
                ("I apply an expired promo code", "I submit it",
                 "I see a clear message that the code is no longer valid"),
            ],
        ),
        (
            "a mobile shopper",
            "pay using a digital wallet",
            "I can complete checkout in a couple of taps",
            [
                ("I am on a device with a configured wallet", "I select the wallet at checkout",
                 "I authenticate and the order is placed without typing card details"),
                ("the wallet authentication fails", "I cancel the wallet prompt",
                 "I am returned to checkout with my cart intact"),
            ],
        ),
    ],
    "onboarding": [
        (
            "a new user",
            "complete a guided setup wizard",
            "I can start using the product without confusion",
            [
                ("I have just signed up", "I land in the app for the first time",
                 "I am shown a step-by-step setup wizard"),
                ("I am midway through the wizard", "I close the app and return later",
                 "I resume at the step where I left off"),
            ],
        ),
        (
            "a new user",
            "skip onboarding if I am already familiar",
            "I am not forced through steps I do not need",
            [
                ("I am in the onboarding flow", "I click skip",
                 "I am taken directly to the main dashboard"),
                ("I have skipped onboarding", "I later want to revisit it",
                 "I can restart the tour from the help menu"),
            ],
        ),
        (
            "a new user",
            "import my existing data during setup",
            "I can be productive immediately",
            [
                ("I am on the import step", "I upload a supported file",
                 "my records appear in the app after processing"),
                ("I upload an unsupported file type", "I attempt the import",
                 "I see a clear error listing the supported formats"),
                ("an import is in progress", "I navigate away",
                 "the import continues and I am notified when it completes"),
            ],
        ),
        (
            "a new user",
            "verify my email address",
            "my account is secure and trusted",
            [
                ("I have just registered", "I open the verification email and click the link",
                 "my email is marked verified and I gain full access"),
                ("the verification link has expired", "I click it",
                 "I am offered the option to resend a fresh link"),
            ],
        ),
        (
            "a new team admin",
            "invite teammates during onboarding",
            "my team can collaborate from day one",
            [
                ("I am on the invite step", "I enter teammate email addresses",
                 "invitations are sent and pending members appear in my team list"),
                ("I enter an email already on the team", "I send the invite",
                 "I am told that person is already a member"),
            ],
        ),
    ],
    "search": [
        (
            "a user",
            "search across all my content from one box",
            "I can find things without remembering where they live",
            [
                ("I have content in multiple sections", "I type a query in the global search box",
                 "results from every section are shown together"),
                ("my query matches nothing", "I submit it",
                 "I see a helpful empty state with suggestions"),
            ],
        ),
        (
            "a user",
            "filter search results by type and date",
            "I can narrow down to what I actually need",
            [
                ("I have a set of search results", "I apply a type filter",
                 "only results of that type remain"),
                ("I apply a date range", "the range excludes some results",
                 "those results are removed from the list"),
            ],
        ),
        (
            "a user",
            "see search suggestions as I type",
            "I can find results with fewer keystrokes",
            [
                ("I start typing in the search box", "I have entered two or more characters",
                 "a list of matching suggestions appears below the box"),
                ("I press the down arrow", "suggestions are visible",
                 "I can navigate and select a suggestion with the keyboard"),
            ],
        ),
        (
            "a power user",
            "save a search query for reuse",
            "I can re-run frequent searches instantly",
            [
                ("I have run a search with filters", "I choose to save it",
                 "the named search appears in my saved searches list"),
                ("I open a saved search", "I select it from the list",
                 "the query and filters are restored and results refresh"),
            ],
        ),
    ],
    "notifications": [
        (
            "a user",
            "choose which notifications I receive",
            "I am only interrupted by things I care about",
            [
                ("I am on the notification settings page", "I toggle a category off",
                 "I stop receiving notifications of that category"),
                ("I save my preferences", "an event in a disabled category occurs",
                 "no notification is sent for it"),
            ],
        ),
        (
            "a user",
            "receive a digest instead of individual alerts",
            "my inbox is not flooded",
            [
                ("I have enabled digest mode", "multiple events occur during the day",
                 "I receive a single summary email at my chosen time"),
                ("no events occur in a period", "the digest time arrives",
                 "no empty digest is sent"),
            ],
        ),
        (
            "a mobile user",
            "get push notifications for important events",
            "I can respond quickly even when away",
            [
                ("I have granted push permission", "a high-priority event occurs",
                 "I receive a push notification on my device"),
                ("I tap a push notification", "the app opens",
                 "I am taken directly to the relevant item"),
            ],
        ),
        (
            "a user",
            "mark all notifications as read",
            "I can clear my backlog in one action",
            [
                ("I have several unread notifications", "I click mark all as read",
                 "the unread count drops to zero"),
                ("I mark all as read", "I reload the page",
                 "the notifications remain marked as read"),
            ],
        ),
    ],
    "account": [
        (
            "a user",
            "reset my password if I forget it",
            "I can regain access without contacting support",
            [
                ("I am on the login page", "I request a password reset for my email",
                 "I receive an email with a secure reset link"),
                ("I open a valid reset link", "I set a new password",
                 "I can log in with the new password"),
                ("I open an expired reset link", "I attempt to use it",
                 "I am prompted to request a new link"),
            ],
        ),
        (
            "a user",
            "enable two-factor authentication",
            "my account is protected from unauthorized access",
            [
                ("I am in security settings", "I enable 2FA and scan the QR code",
                 "I am asked to confirm with a generated code before it activates"),
                ("I have 2FA enabled", "I log in with the correct password",
                 "I am prompted for a second-factor code"),
            ],
        ),
        (
            "a user",
            "update my profile information",
            "my account reflects accurate details",
            [
                ("I am on my profile page", "I edit a field and save",
                 "the updated value is persisted and shown"),
                ("I enter an invalid email format", "I save the profile",
                 "I see an inline validation error and nothing is saved"),
            ],
        ),
        (
            "a user",
            "delete my account and data",
            "I have control over my personal information",
            [
                ("I am in account settings", "I request account deletion and confirm",
                 "my account is scheduled for deletion and I am logged out"),
                ("I have a deletion scheduled", "I log back in within the grace period",
                 "I am offered the option to cancel the deletion"),
            ],
        ),
    ],
}

# Fallback library used for unknown themes or as the generic pool for "sprint".
DEFAULT_LIBRARY = [
    (
        "a user",
        "view a personalized dashboard on login",
        "I can see what matters to me at a glance",
        [
            ("I am a returning user", "I log in",
             "I land on a dashboard summarizing my recent activity"),
            ("I have no recent activity", "the dashboard loads",
             "I see a helpful getting-started panel instead of an empty screen"),
        ],
    ),
    (
        "an admin",
        "export a report as CSV",
        "I can analyze the data in my own tools",
        [
            ("I am viewing a report", "I click export",
             "a CSV file matching the on-screen data is downloaded"),
            ("the report is empty", "I click export",
             "I receive a file with headers and no data rows"),
        ],
    ),
    (
        "a user",
        "switch the interface to dark mode",
        "I can use the app comfortably in low light",
        [
            ("I am in display settings", "I select dark mode",
             "the interface switches to a dark theme immediately"),
            ("I have chosen dark mode", "I return to the app later",
             "my dark-mode preference is remembered"),
        ],
    ),
    (
        "a user",
        "be warned before losing unsaved changes",
        "I do not accidentally discard my work",
        [
            ("I have unsaved changes on a form", "I try to navigate away",
             "I am prompted to confirm before leaving"),
            ("I have no unsaved changes", "I navigate away",
             "I leave without any prompt"),
        ],
    ),
    (
        "a user",
        "see helpful error messages when something fails",
        "I understand what went wrong and what to do",
        [
            ("an action fails on the server", "the error is returned",
             "I see a clear, human-readable message rather than a raw error"),
            ("a network request times out", "the failure occurs",
             "I am offered a retry option"),
        ],
    ),
]


def stable_seed(theme):
    """Derive a stable integer seed from a theme string."""
    return sum((i + 1) * ord(c) for i, c in enumerate(theme.lower())) or 1


def build_pool(theme, rng):
    """Return a list of story templates appropriate for the theme."""
    key = theme.lower()
    if key in STORY_LIBRARY:
        return list(STORY_LIBRARY[key])
    if key == "sprint":
        pool = []
        for templates in STORY_LIBRARY.values():
            pool.extend(templates)
        pool.extend(DEFAULT_LIBRARY)
        rng.shuffle(pool)
        return pool
    # Unknown specific theme: blend default with a sampling of everything.
    pool = list(DEFAULT_LIBRARY)
    for templates in STORY_LIBRARY.values():
        pool.extend(templates)
    rng.shuffle(pool)
    return pool


def assign_points(rng):
    """Pick a fibonacci estimate, weighted toward smaller, INVEST-friendly sizes."""
    weights = [2, 3, 4, 3, 1]  # favors 2/3/5 over 1/8
    return rng.choices(FIBONACCI, weights=weights, k=1)[0]


def make_title(goal):
    words = goal.split()
    return " ".join(w.capitalize() if i == 0 else w for i, w in enumerate(words))


def generate_stories(theme, capacity, rng):
    """Build a list of story dicts whose points sum to roughly the capacity."""
    pool = build_pool(theme, rng)
    stories = []
    total = 0
    idx = 0

    while total < capacity and pool:
        template = pool[idx % len(pool)]
        idx += 1
        role, goal, benefit, criteria = template

        points = assign_points(rng)
        # Avoid overshooting the capacity too far on the final story.
        remaining = capacity - total
        if remaining <= 0:
            break
        if points > remaining + 2:
            # Pick the largest fibonacci that fits within remaining + 2.
            candidates = [f for f in FIBONACCI if f <= remaining + 2]
            points = candidates[-1] if candidates else FIBONACCI[0]

        # Determine priority by position: earliest stories are more critical.
        if total < capacity * 0.5:
            priority = "Must"
        elif total < capacity * 0.8:
            priority = "Should"
        else:
            priority = "Could"

        # Use 2-4 acceptance criteria.
        ac = criteria[:4] if len(criteria) >= 2 else criteria

        stories.append({
            "title": make_title(goal),
            "story": "As {role} I want to {goal} so that {benefit}.".format(
                role=role, goal=goal, benefit=benefit),
            "role": role,
            "goal": goal,
            "benefit": benefit,
            "points": points,
            "priority": priority,
            "acceptance_criteria": [
                {"given": g, "when": w, "then": t} for (g, w, t) in ac
            ],
        })
        total += points

        # Stop if we've reasonably filled the sprint.
        if total >= capacity:
            break

    return stories, total


def render_markdown(theme, capacity, stories, total):
    lines = []
    title_theme = "Sprint" if theme.lower() == "sprint" else theme.capitalize()
    lines.append("# {} Plan".format(title_theme))
    lines.append("")
    lines.append("**Target capacity:** {} points  |  **Planned:** {} points  "
                 "|  **Stories:** {}".format(capacity, total, len(stories)))
    lines.append("")

    for i, s in enumerate(stories, 1):
        lines.append("## {}. {}  ({} pts, {})".format(
            i, s["title"], s["points"], s["priority"]))
        lines.append("")
        wrapped = textwrap.fill(s["story"], width=80,
                                initial_indent="> ", subsequent_indent="> ")
        lines.append(wrapped)
        lines.append("")
        lines.append("**Acceptance criteria:**")
        lines.append("")
        for ac in s["acceptance_criteria"]:
            lines.append("- **Given** {}".format(ac["given"]))
            lines.append("  **When** {}".format(ac["when"]))
            lines.append("  **Then** {}".format(ac["then"]))
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("**Total: {} story points** (target {}).".format(total, capacity))
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate INVEST-aligned user stories that fit a sprint capacity.")
    parser.add_argument(
        "theme",
        help="'sprint' for a mixed plan, or a feature theme "
             "(checkout, onboarding, search, notifications, account, ...).")
    parser.add_argument(
        "capacity", type=int,
        help="Sprint capacity in story points (e.g. 30).")
    parser.add_argument(
        "--json", action="store_true",
        help="Emit structured JSON instead of markdown.")
    args = parser.parse_args(argv)

    if args.capacity <= 0:
        parser.error("capacity must be a positive integer")

    rng = random.Random(stable_seed(args.theme))
    stories, total = generate_stories(args.theme, args.capacity, rng)

    if args.json:
        payload = {
            "theme": args.theme,
            "target_points": args.capacity,
            "total_points": total,
            "story_count": len(stories),
            "stories": stories,
        }
        print(json.dumps(payload, indent=2))
    else:
        print(render_markdown(args.theme, args.capacity, stories, total))

    return 0


if __name__ == "__main__":
    sys.exit(main())
