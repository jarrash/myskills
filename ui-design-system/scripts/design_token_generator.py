#!/usr/bin/env python3
"""Design token generator.

Generates a complete design-token set from a single brand/base color and a
chosen visual style, then emits it in one of several formats (CSS custom
properties, SCSS variables, a Tailwind config object, or structured JSON).

Standard library only: argparse, sys, json, colorsys.

Usage:
    python design_token_generator.py "#0066CC" modern css
    python design_token_generator.py "#0066CC" playful tailwind
    python design_token_generator.py "#0066CC" minimal json
"""

import argparse
import colorsys
import json
import sys

# --------------------------------------------------------------------------- #
# Constants / configuration
# --------------------------------------------------------------------------- #

STYLES = ("modern", "classic", "playful", "minimal")
FORMATS = ("css", "tailwind", "json", "scss")

# Lightness targets (0-1) for each numbered shade in a color scale.
# 500 is treated as the "anchor" tone closest to the supplied base color.
SCALE_STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900]
SCALE_LIGHTNESS = {
    50: 0.96,
    100: 0.90,
    200: 0.80,
    300: 0.68,
    400: 0.57,
    500: 0.46,
    600: 0.38,
    700: 0.30,
    800: 0.22,
    900: 0.14,
}

# Per-style configuration: type scale ratio, base spacing unit (px), the
# border-radius scale, font stacks, and shadow strength.
STYLE_CONFIG = {
    "modern": {
        "type_ratio": 1.25,          # major third
        "base_space": 4,             # 4px grid
        "radius": {
            "none": "0",
            "sm": "0.25rem",
            "md": "0.5rem",
            "lg": "0.75rem",
            "xl": "1rem",
            "full": "9999px",
        },
        "font_sans": "'Inter', system-ui, -apple-system, sans-serif",
        "font_serif": "'Source Serif Pro', Georgia, serif",
        "font_mono": "'JetBrains Mono', ui-monospace, monospace",
        "shadow_alpha": 0.12,
    },
    "classic": {
        "type_ratio": 1.2,           # minor third
        "base_space": 8,             # 8px grid
        "radius": {
            "none": "0",
            "sm": "0.125rem",
            "md": "0.25rem",
            "lg": "0.375rem",
            "xl": "0.5rem",
            "full": "9999px",
        },
        "font_sans": "'Helvetica Neue', Arial, sans-serif",
        "font_serif": "Georgia, 'Times New Roman', serif",
        "font_mono": "'Courier New', monospace",
        "shadow_alpha": 0.18,
    },
    "playful": {
        "type_ratio": 1.333,         # perfect fourth
        "base_space": 6,             # 6px grid
        "radius": {
            "none": "0",
            "sm": "0.5rem",
            "md": "0.875rem",
            "lg": "1.25rem",
            "xl": "2rem",
            "full": "9999px",
        },
        "font_sans": "'Poppins', 'Comic Neue', sans-serif",
        "font_serif": "'Fraunces', Georgia, serif",
        "font_mono": "'Fira Code', ui-monospace, monospace",
        "shadow_alpha": 0.22,
    },
    "minimal": {
        "type_ratio": 1.2,           # minor third
        "base_space": 4,             # 4px grid
        "radius": {
            "none": "0",
            "sm": "0.0625rem",
            "md": "0.125rem",
            "lg": "0.25rem",
            "xl": "0.375rem",
            "full": "9999px",
        },
        "font_sans": "'Helvetica Neue', system-ui, sans-serif",
        "font_serif": "Georgia, serif",
        "font_mono": "ui-monospace, 'SF Mono', monospace",
        "shadow_alpha": 0.06,
    },
}

# Semantic base hues (degrees) used to build success/warning/error/info scales.
SEMANTIC_HUES = {
    "success": 142,   # green
    "warning": 38,    # amber
    "error": 4,       # red
    "info": 205,      # blue
}

TYPE_NAMES = ["xs", "sm", "base", "lg", "xl", "2xl", "3xl", "4xl"]
SPACE_KEYS = [0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24]


# --------------------------------------------------------------------------- #
# Color helpers
# --------------------------------------------------------------------------- #

def parse_hex(value):
    """Validate and normalize a hex color, returning (r, g, b) ints 0-255."""
    raw = value.strip().lstrip("#")
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    if len(raw) != 6:
        raise ValueError(
            "color must be a 3- or 6-digit hex string like '#0066CC'"
        )
    try:
        r = int(raw[0:2], 16)
        g = int(raw[2:4], 16)
        b = int(raw[4:6], 16)
    except ValueError:
        raise ValueError(
            "color contains non-hex characters; use digits 0-9 and a-f"
        )
    return r, g, b


def rgb_to_hex(r, g, b):
    return "#{:02X}{:02X}{:02X}".format(
        max(0, min(255, round(r))),
        max(0, min(255, round(g))),
        max(0, min(255, round(b))),
    )


def hls_to_hex(h, l, s):
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return rgb_to_hex(r * 255, g * 255, b * 255)


def make_scale(hue, saturation):
    """Build a numbered color scale by varying lightness for a fixed hue/sat."""
    scale = {}
    for step in SCALE_STEPS:
        # Lighter shades get slightly less saturation so tints stay clean.
        light = SCALE_LIGHTNESS[step]
        sat = saturation
        if light > 0.85:
            sat = max(0.0, saturation * 0.55)
        elif light > 0.7:
            sat = max(0.0, saturation * 0.8)
        scale[str(step)] = hls_to_hex(hue, light, sat)
    return scale


# --------------------------------------------------------------------------- #
# Token construction
# --------------------------------------------------------------------------- #

def build_tokens(base_color, style):
    cfg = STYLE_CONFIG[style]
    r, g, b = parse_hex(base_color)
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)

    # Brand / primary scale built around the supplied hue and saturation.
    primary = make_scale(h, s)

    # Neutral / gray scale: same hue, very low saturation for a tinted gray.
    neutral = make_scale(h, min(0.06, s * 0.15))

    # Accent / complementary color (hue rotated 180deg).
    accent_hue = (h + 0.5) % 1.0
    accent = make_scale(accent_hue, s)

    # Semantic scales from fixed hues.
    semantic = {}
    for name, deg in SEMANTIC_HUES.items():
        semantic[name] = make_scale(deg / 360.0, 0.65)

    # Typographic scale via modular ratio, anchored at 1rem (16px).
    type_scale = {}
    ratio = cfg["type_ratio"]
    base_index = TYPE_NAMES.index("base")
    for i, name in enumerate(TYPE_NAMES):
        rem = ratio ** (i - base_index)
        type_scale[name] = "{:.3f}rem".format(round(rem, 3))

    # Spacing scale on the style's base grid unit.
    unit = cfg["base_space"]
    spacing = {}
    for key in SPACE_KEYS:
        px = key * unit
        spacing[str(key)] = "0" if px == 0 else "{}rem".format(
            round(px / 16.0, 4)
        )

    # Shadow tokens scaled by the style's shadow alpha.
    a = cfg["shadow_alpha"]
    shadows = {
        "sm": "0 1px 2px 0 rgba(0,0,0,{:.2f})".format(a),
        "md": "0 4px 6px -1px rgba(0,0,0,{:.2f})".format(a),
        "lg": "0 10px 15px -3px rgba(0,0,0,{:.2f})".format(a),
        "xl": "0 20px 25px -5px rgba(0,0,0,{:.2f})".format(a + 0.02),
    }

    return {
        "meta": {
            "base_color": rgb_to_hex(r, g, b),
            "style": style,
        },
        "colors": {
            "primary": primary,
            "neutral": neutral,
            "accent": accent,
            **semantic,
        },
        "typography": {
            "fontFamily": {
                "sans": cfg["font_sans"],
                "serif": cfg["font_serif"],
                "mono": cfg["font_mono"],
            },
            "fontSize": type_scale,
        },
        "spacing": spacing,
        "borderRadius": cfg["radius"],
        "boxShadow": shadows,
    }


# --------------------------------------------------------------------------- #
# Formatters
# --------------------------------------------------------------------------- #

def _flatten_color_vars(colors):
    """Yield (name, value) for every color shade, e.g. ('color-primary-500', ...)."""
    for group, shades in colors.items():
        for shade, value in shades.items():
            yield "color-{}-{}".format(group, shade), value


def format_css(tokens):
    lines = ["/* Generated design tokens — style: {}, base: {} */".format(
        tokens["meta"]["style"], tokens["meta"]["base_color"])]
    lines.append(":root {")

    for name, value in _flatten_color_vars(tokens["colors"]):
        lines.append("  --{}: {};".format(name, value))

    for name, value in tokens["typography"]["fontFamily"].items():
        lines.append("  --font-{}: {};".format(name, value))
    for name, value in tokens["typography"]["fontSize"].items():
        lines.append("  --text-{}: {};".format(name, value))

    for name, value in tokens["spacing"].items():
        lines.append("  --space-{}: {};".format(name, value))

    for name, value in tokens["borderRadius"].items():
        lines.append("  --radius-{}: {};".format(name, value))

    for name, value in tokens["boxShadow"].items():
        lines.append("  --shadow-{}: {};".format(name, value))

    lines.append("}")
    return "\n".join(lines)


def format_scss(tokens):
    lines = ["// Generated design tokens — style: {}, base: {}".format(
        tokens["meta"]["style"], tokens["meta"]["base_color"])]

    for name, value in _flatten_color_vars(tokens["colors"]):
        lines.append("${}: {};".format(name, value))

    for name, value in tokens["typography"]["fontFamily"].items():
        lines.append("$font-{}: {};".format(name, value))
    for name, value in tokens["typography"]["fontSize"].items():
        lines.append("$text-{}: {};".format(name, value))

    for name, value in tokens["spacing"].items():
        lines.append("$space-{}: {};".format(name, value))

    for name, value in tokens["borderRadius"].items():
        lines.append("$radius-{}: {};".format(name, value))

    for name, value in tokens["boxShadow"].items():
        lines.append("$shadow-{}: {};".format(name, value))

    return "\n".join(lines)


def format_tailwind(tokens):
    theme = {
        "colors": tokens["colors"],
        "fontFamily": {
            k: [p.strip() for p in v.split(",")]
            for k, v in tokens["typography"]["fontFamily"].items()
        },
        "fontSize": tokens["typography"]["fontSize"],
        "spacing": tokens["spacing"],
        "borderRadius": tokens["borderRadius"],
        "boxShadow": tokens["boxShadow"],
    }
    config = {"theme": {"extend": theme}}
    body = json.dumps(config, indent=2)
    header = "// Generated design tokens — style: {}, base: {}".format(
        tokens["meta"]["style"], tokens["meta"]["base_color"])
    return "{}\nmodule.exports = {};".format(header, body)


def format_json(tokens):
    return json.dumps(tokens, indent=2)


FORMATTERS = {
    "css": format_css,
    "scss": format_scss,
    "tailwind": format_tailwind,
    "json": format_json,
}


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate a design-token set from a base color and style.",
    )
    parser.add_argument("base_color", help="base/brand color, e.g. '#0066CC'")
    parser.add_argument(
        "style",
        help="visual style: " + ", ".join(STYLES),
    )
    parser.add_argument(
        "format",
        help="output format: " + ", ".join(FORMATS),
    )
    args = parser.parse_args(argv)

    if args.style not in STYLES:
        parser.error(
            "invalid style '{}'; choose one of: {}".format(
                args.style, ", ".join(STYLES)
            )
        )
    if args.format not in FORMATS:
        parser.error(
            "invalid format '{}'; choose one of: {}".format(
                args.format, ", ".join(FORMATS)
            )
        )

    try:
        tokens = build_tokens(args.base_color, args.style)
    except ValueError as exc:
        parser.error("invalid color '{}': {}".format(args.base_color, exc))

    sys.stdout.write(FORMATTERS[args.format](tokens) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
