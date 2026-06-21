---
name: landing-page-generator
description: "Use this skill whenever a marketing landing page needs to be scaffolded, generated, or updated from a structured spec. This includes: building a product or SaaS landing page; creating hero, features, pricing, CTA, or FAQ sections; turning a product brief, copy doc, or config into a ready-to-edit page; producing either a React (TSX + Tailwind) single-file component or a standalone Tailwind-CDN HTML document. Trigger whenever the user mentions a \"landing page,\" \"marketing page,\" \"hero section,\" \"pricing section,\" \"CTA,\" or wants a product page scaffolded from a description or JSON config. If a landing page needs to be created or its sections generated, use this skill."
license: Proprietary
---

# Landing Page Generator Skill

## Quick Reference

| Task | Command |
|------|---------|
| Generate a React component | `python scripts/landing_page_scaffolder.py config.json --format tsx` |
| Generate a standalone HTML page | `python scripts/landing_page_scaffolder.py config.json --format html` |
| Choose the output path | add `--out path/to/file` |

The script is standard-library only (Python 3) — no install step required.

---

## Workflow

1. **Gather the spec.** Collect the product name, tagline, description, CTAs, and any features/pricing/FAQ content from the user.
2. **Write a `config.json`.** Follow the schema below. A ready-to-run sample lives at `config.json`.
3. **Run the scaffolder.** Pick `--format tsx` (default) for a React component or `--format html` for a single file you can open in a browser.
4. **Hand off the output.** The TSX is a valid single-file component with a default export; the HTML is a complete document. Both use Tailwind utility classes and the theme primary color.

```bash
# React + Tailwind component (default)
python scripts/landing_page_scaffolder.py config.json --format tsx

# Standalone Tailwind-CDN HTML
python scripts/landing_page_scaffolder.py config.json --format html --out landing.html
```

---

## config.json Schema

Only `product` is required; every other field is optional and its section is omitted when absent.

| Field | Type | Notes |
|-------|------|-------|
| `product` | string | **Required.** Brand name shown in the nav and footer. |
| `tagline` | string | Hero headline. Falls back to `product` if omitted. |
| `description` | string | Hero subheading / meta description. |
| `primaryCta` | object | `{ "label", "href" }` — the main button (nav, hero, CTA banner). |
| `secondaryCta` | object | `{ "label", "href" }` — optional outline button in the hero. |
| `features` | array | Each item: `{ "title", "description", "icon" }`. Rendered as a card grid. |
| `pricing` | array | Each item: `{ "name", "price", "period?", "features": [...], "cta", "href?", "featured?" }`. |
| `faq` | array | Each item: `{ "q", "a" }`. Rendered as accordion `<details>` elements. |
| `theme` | object | `{ "primary": "#0066CC" }` — drives buttons, icons, and the CTA banner. |

**Icons** (`features[].icon`): `bolt`, `shield`, `spark`, `chart`, `check`, `globe`, `lock`, `rocket`. Unknown names fall back to `spark`.

**Featured pricing tier**: set `"featured": true` on one tier to give it a ring, a "Most popular" badge, and a filled CTA button.

### Example

```json
{
  "product": "Productly",
  "tagline": "Ship faster with less chaos",
  "description": "The all-in-one workspace that keeps planning and shipping in sync.",
  "primaryCta": { "label": "Start free", "href": "/signup" },
  "secondaryCta": { "label": "Book a demo", "href": "/demo" },
  "features": [
    { "title": "Lightning-fast planning", "description": "Real-time roadmaps.", "icon": "bolt" }
  ],
  "pricing": [
    { "name": "Team", "price": "$12", "period": "/user/mo", "featured": true,
      "features": ["Unlimited projects", "Automation"], "cta": "Start trial" }
  ],
  "faq": [
    { "q": "Can I try it first?", "a": "Yes — the Starter plan is free forever." }
  ],
  "theme": { "primary": "#0066CC" }
}
```

---

## CLI Options

| Option | Default | Description |
|--------|---------|-------------|
| `config` (positional) | — | Path to the config JSON. Required. |
| `--format` | `tsx` | `tsx` (React + Tailwind component) or `html` (Tailwind-CDN document). |
| `--out` | `LandingPage.tsx` / `landing.html` | Output path. Parent directories are created as needed. |

On success the script writes the file and prints a summary (product, format, output path, sections generated, line count). Missing files and invalid JSON exit with a clear `error:` message.

---

## Output Structure

Both formats produce the same section order:

1. **Nav** — sticky header with logo, anchor links (only for sections present), and the primary CTA.
2. **Hero** — tagline, description, primary CTA, and the optional secondary CTA.
3. **Features** — responsive card grid with an icon tile per feature.
4. **Pricing** — up to a 3-column tier grid; one tier may be highlighted as featured.
5. **FAQ** — accordion built from native `<details>`/`<summary>`.
6. **CTA banner** — full-width call to action in the theme color.
7. **Footer** — copyright (auto current year) and legal links.

The theme `primary` color is applied via inline styles so it works without a Tailwind config or build step.

---

## Design Notes

- **Don't default to generic blue** — set `theme.primary` to a color that fits the product.
- **Use one featured pricing tier** — highlighting every tier highlights none.
- **Keep feature counts grid-friendly** — 3 or 6 features fill the grid cleanly.
- **Write real copy** — replace placeholder taglines and descriptions before handing off; don't ship lorem ipsum.

The output is a starting point. After generating, open it and refine copy, spacing, and imagery rather than treating the first pass as final.
