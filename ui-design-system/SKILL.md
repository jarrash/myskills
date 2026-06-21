---
name: ui-design-system
description: "Use this skill any time design tokens or a design system are involved — as input, output, or both. This includes: building or scaffolding a design system from a single brand color; generating color scales (50-900 shades) from a base hue; deriving neutral/gray scales, semantic colors (success/warning/error/info), and an accent/complementary color; producing typographic scales, spacing scales, border-radius scales, and shadow tokens; and exporting any of these to CSS custom properties, SCSS variables, a Tailwind config object, or structured JSON. Trigger whenever the user mentions \"design tokens,\" \"design system,\" \"color scale,\" \"theme,\" \"brand color,\" \"palette,\" \"spacing scale,\" or asks to turn a hex color into CSS variables, a Tailwind theme, or JSON tokens."
---

# UI Design System Skill

## Quick Reference

| Task | Command |
|------|---------|
| Generate CSS custom properties | `python scripts/design_token_generator.py "#0066CC" modern css` |
| Generate Tailwind config | `python scripts/design_token_generator.py "#0066CC" playful tailwind` |
| Generate JSON tokens | `python scripts/design_token_generator.py "#0066CC" minimal json` |
| Generate SCSS variables | `python scripts/design_token_generator.py "#0066CC" classic scss` |

---

## What It Does

Given a single base/brand color and a visual style, the generator produces a
complete, coherent design-token set and emits it in the format you ask for.
Everything is derived from the base color so the system stays on-brand:

- **Primary scale** — a 10-step scale (50, 100, 200, ... 900) built from the
  base hue by varying lightness via `colorsys` HLS.
- **Neutral / gray scale** — the same hue at very low saturation, giving a
  subtly tinted gray that pairs with the brand.
- **Accent / complementary** — a full scale built from the hue rotated 180°.
- **Semantic colors** — success, warning, error, and info, each a full scale
  from a fixed, conventional hue.
- **Typographic scale** — a modular scale anchored at `1rem`, with the ratio
  set by the chosen style.
- **Spacing scale** — built on the style's base grid unit (4px, 6px, or 8px).
- **Border-radius scale** — `none` → `full`, varying by style.
- **Shadow tokens** — `sm` → `xl`, with opacity tuned per style.

---

## Usage

```bash
python scripts/design_token_generator.py <base_color> <style> <format>
```

**Positional arguments (all required):**

| Argument | Description |
|----------|-------------|
| `base_color` | A hex color, 3- or 6-digit, with or without `#` (e.g. `"#0066CC"`, `0066CC`, `#06C`). |
| `style` | One of `modern`, `classic`, `playful`, `minimal`. |
| `format` | One of `css`, `scss`, `tailwind`, `json`. |

Output is written to stdout — redirect it to a file to save:

```bash
python scripts/design_token_generator.py "#0066CC" modern css > tokens.css
python scripts/design_token_generator.py "#0066CC" playful tailwind > tailwind.config.js
python scripts/design_token_generator.py "#0066CC" minimal json > tokens.json
```

---

## Styles

Each style tunes the type ratio, spacing grid, radius scale, font stacks, and
shadow strength so the resulting system has a distinct feel.

| Style | Type ratio | Grid | Radius feel | Shadows | Font (sans) |
|-------|------------|------|-------------|---------|-------------|
| `modern` | 1.25 (major third) | 4px | soft, rounded | medium | Inter |
| `classic` | 1.2 (minor third) | 8px | tight, restrained | stronger | Helvetica Neue |
| `playful` | 1.333 (perfect fourth) | 6px | very rounded | bold | Poppins |
| `minimal` | 1.2 (minor third) | 4px | nearly square | very subtle | Helvetica Neue |

---

## Formats

| Format | Output |
|--------|--------|
| `css` | `:root { --color-...: ...; }` custom properties. Color vars are named `--color-<group>-<shade>` (e.g. `--color-primary-500`), plus `--font-*`, `--text-*`, `--space-*`, `--radius-*`, `--shadow-*`. |
| `scss` | `$variable: value;` declarations using the same naming scheme. |
| `tailwind` | `module.exports = { theme: { extend: { ... } } }` — drop into `tailwind.config.js`. Colors are nested objects, font families are arrays. |
| `json` | Structured JSON with `meta`, `colors`, `typography`, `spacing`, `borderRadius`, and `boxShadow` keys. Ideal for tooling or a tokens pipeline. |

---

## Design Notes

- **Don't default to generic blue.** The base color drives the whole system —
  pick one that reflects the brand or product.
- **One color should dominate.** The primary scale is the workhorse; use the
  accent sparingly for calls to action, and lean on the neutral scale for
  surfaces and text.
- **Use the shades, not arbitrary colors.** Reach for `primary-500` for the
  main brand tone, `600/700` for hover/active, `50/100` for tinted backgrounds.
- **Keep semantic colors semantic.** Use `success`/`warning`/`error`/`info`
  only for status, not decoration, so their meaning stays legible.
- **Respect the scale.** Use the generated spacing and type steps rather than
  one-off values — consistency is what makes a system feel like a system.

---

## Validation

The script validates all three arguments and exits with a clear error
(exit code 2) if any are wrong:

- Non-hex or wrong-length colors → `invalid color '<x>': ...`
- Unknown style → lists the valid styles.
- Unknown format → lists the valid formats.

---

## Dependencies

None beyond the Python 3 standard library (`argparse`, `sys`, `json`,
`colorsys`). No installation step required.
