#!/usr/bin/env python3
"""Landing page scaffolder.

Reads a JSON config describing a marketing landing page and emits either a
React (TSX + Tailwind) single-file component or a standalone Tailwind-CDN
HTML document. Standard library only.

Usage:
    python landing_page_scaffolder.py config.json --format tsx
    python landing_page_scaffolder.py config.json --format html --out landing.html
"""

import argparse
import json
import os
import sys
from pathlib import Path


# --------------------------------------------------------------------------- #
# Config loading / validation
# --------------------------------------------------------------------------- #
def load_config(path):
    """Load and lightly validate the config JSON, returning a dict."""
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"error: config file not found: {path}")
    try:
        raw = p.read_text(encoding="utf-8")
    except OSError as exc:
        raise SystemExit(f"error: could not read config file {path}: {exc}")
    try:
        cfg = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"error: invalid JSON in {path}: {exc}")
    if not isinstance(cfg, dict):
        raise SystemExit("error: config root must be a JSON object")
    if not cfg.get("product"):
        raise SystemExit('error: config must include a non-empty "product" field')
    return cfg


def cta(obj, default_label, default_href):
    """Normalize a CTA object to {label, href}."""
    obj = obj or {}
    return {
        "label": obj.get("label", default_label),
        "href": obj.get("href", default_href),
    }


# --------------------------------------------------------------------------- #
# Escaping helpers
# --------------------------------------------------------------------------- #
def esc_html(text):
    """Escape text for HTML/JSX body content."""
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def esc_attr(text):
    """Escape text for use inside a double-quoted attribute."""
    return esc_html(text).replace('"', "&quot;")


# --------------------------------------------------------------------------- #
# Shared SVG icons (used by both renderers)
# --------------------------------------------------------------------------- #
_ICON_PATHS = {
    "bolt": "M13 2L3 14h7l-1 8 10-12h-7l1-8z",
    "shield": "M12 2l8 4v6c0 5-3.4 8.5-8 10-4.6-1.5-8-5-8-10V6l8-4z",
    "spark": "M12 2v6m0 8v6m10-10h-6M8 12H2m15.5-5.5l-4 4m-7 7l-4 4m15 0l-4-4m-7-7l-4-4",
    "chart": "M4 20V10m6 10V4m6 16v-7m4 7H2",
    "check": "M20 6L9 17l-5-5",
    "globe": "M12 2a10 10 0 100 20 10 10 0 000-20zM2 12h20M12 2c2.5 2.7 4 6.3 4 10s-1.5 7.3-4 10c-2.5-2.7-4-6.3-4-10s1.5-7.3 4-10z",
    "lock": "M6 10V8a6 6 0 1112 0v2m-13 0h14v10H5V10z",
    "rocket": "M5 13l-2 6 6-2m6.5-12.5a6 6 0 00-8.5 8.5l8.5-8.5zM14 10l5-5",
}


def icon_svg(name, cls):
    """Return an inline SVG string for the given icon name."""
    path = _ICON_PATHS.get(name, _ICON_PATHS["spark"])
    return (
        f'<svg className="{cls}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" strokeWidth="2" strokeLinecap="round" '
        f'strokeLinejoin="round" aria-hidden="true">'
        f'<path d="{path}" /></svg>'
    )


def icon_svg_html(name, cls):
    """HTML variant of icon_svg (uses kebab-case attributes)."""
    path = _ICON_PATHS.get(name, _ICON_PATHS["spark"])
    return (
        f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">'
        f'<path d="{path}" /></svg>'
    )


# --------------------------------------------------------------------------- #
# TSX renderer
# --------------------------------------------------------------------------- #
def render_tsx(cfg):
    product = cfg["product"]
    tagline = cfg.get("tagline", "")
    description = cfg.get("description", "")
    primary = cta(cfg.get("primaryCta"), "Get started", "#")
    secondary = cfg.get("secondaryCta")
    secondary = cta(secondary, "Learn more", "#") if secondary else None
    features = cfg.get("features", [])
    pricing = cfg.get("pricing", [])
    faq = cfg.get("faq", [])
    primary_color = (cfg.get("theme") or {}).get("primary", "#0066CC")

    nav_links = []
    if features:
        nav_links.append(("Features", "#features"))
    if pricing:
        nav_links.append(("Pricing", "#pricing"))
    if faq:
        nav_links.append(("FAQ", "#faq"))

    L = []  # lines

    L.append("import React from 'react';")
    L.append("")
    L.append("const PRIMARY = '%s';" % primary_color)
    L.append("")
    L.append("export default function LandingPage(): JSX.Element {")
    L.append("  return (")
    L.append('    <div className="min-h-screen bg-white text-slate-900 antialiased">')

    # ---- Nav ----
    L.append('      {/* Nav */}')
    L.append('      <header className="sticky top-0 z-30 border-b border-slate-100 bg-white/80 backdrop-blur">')
    L.append('        <nav className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">')
    L.append('          <a href="#" className="flex items-center gap-2 font-bold text-lg">')
    L.append('            <span className="inline-block h-7 w-7 rounded-lg" style={{ backgroundColor: PRIMARY }} />')
    L.append('            %s' % esc_html(product))
    L.append('          </a>')
    L.append('          <div className="hidden items-center gap-8 md:flex">')
    for label, href in nav_links:
        L.append('            <a href="%s" className="text-sm font-medium text-slate-600 hover:text-slate-900">%s</a>'
                 % (esc_attr(href), esc_html(label)))
    L.append('          </div>')
    L.append('          <a href="%s" className="rounded-lg px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:opacity-90" style={{ backgroundColor: PRIMARY }}>'
             % esc_attr(primary["href"]))
    L.append('            %s' % esc_html(primary["label"]))
    L.append('          </a>')
    L.append('        </nav>')
    L.append('      </header>')

    # ---- Hero ----
    L.append('      {/* Hero */}')
    L.append('      <section className="mx-auto max-w-6xl px-6 py-24 text-center">')
    L.append('        <h1 className="mx-auto max-w-3xl text-4xl font-extrabold tracking-tight sm:text-6xl">')
    L.append('          %s' % esc_html(tagline or product))
    L.append('        </h1>')
    if description:
        L.append('        <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-600">')
        L.append('          %s' % esc_html(description))
        L.append('        </p>')
    L.append('        <div className="mt-10 flex flex-col items-center justify-center gap-4 sm:flex-row">')
    L.append('          <a href="%s" className="rounded-lg px-6 py-3 text-base font-semibold text-white shadow-md transition hover:opacity-90" style={{ backgroundColor: PRIMARY }}>'
             % esc_attr(primary["href"]))
    L.append('            %s' % esc_html(primary["label"]))
    L.append('          </a>')
    if secondary:
        L.append('          <a href="%s" className="rounded-lg border border-slate-300 px-6 py-3 text-base font-semibold text-slate-700 transition hover:border-slate-400 hover:bg-slate-50">'
                 % esc_attr(secondary["href"]))
        L.append('            %s' % esc_html(secondary["label"]))
        L.append('          </a>')
    L.append('        </div>')
    L.append('      </section>')

    # ---- Features ----
    if features:
        L.append('      {/* Features */}')
        L.append('      <section id="features" className="border-t border-slate-100 bg-slate-50 py-24">')
        L.append('        <div className="mx-auto max-w-6xl px-6">')
        L.append('          <h2 className="text-center text-3xl font-bold tracking-tight">Everything you need</h2>')
        L.append('          <div className="mt-14 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">')
        for f in features:
            L.append('            <div className="rounded-2xl border border-slate-100 bg-white p-6 shadow-sm">')
            L.append('              <div className="flex h-11 w-11 items-center justify-center rounded-xl text-white" style={{ backgroundColor: PRIMARY }}>')
            L.append('                ' + icon_svg(f.get("icon", "spark"), "h-5 w-5"))
            L.append('              </div>')
            L.append('              <h3 className="mt-5 text-lg font-semibold">%s</h3>' % esc_html(f.get("title", "")))
            L.append('              <p className="mt-2 text-sm leading-relaxed text-slate-600">%s</p>' % esc_html(f.get("description", "")))
            L.append('            </div>')
        L.append('          </div>')
        L.append('        </div>')
        L.append('      </section>')

    # ---- Pricing ----
    if pricing:
        L.append('      {/* Pricing */}')
        L.append('      <section id="pricing" className="py-24">')
        L.append('        <div className="mx-auto max-w-6xl px-6">')
        L.append('          <h2 className="text-center text-3xl font-bold tracking-tight">Simple, transparent pricing</h2>')
        L.append('          <div className="mt-14 grid gap-8 lg:grid-cols-3">')
        for i, tier in enumerate(pricing):
            featured = tier.get("featured", False)
            border = 'style={{ borderColor: PRIMARY }}' if featured else ''
            ring = ' ring-2' if featured else ''
            L.append('            <div className="flex flex-col rounded-2xl border border-slate-200 bg-white p-8 shadow-sm%s"%s>'
                     % (ring, (" " + border) if border else ""))
            if featured:
                L.append('              <span className="mb-4 inline-block w-fit rounded-full px-3 py-1 text-xs font-semibold text-white" style={{ backgroundColor: PRIMARY }}>Most popular</span>')
            L.append('              <h3 className="text-lg font-semibold">%s</h3>' % esc_html(tier.get("name", "")))
            L.append('              <div className="mt-4 flex items-baseline gap-1">')
            L.append('                <span className="text-4xl font-extrabold">%s</span>' % esc_html(tier.get("price", "")))
            if tier.get("period"):
                L.append('                <span className="text-sm text-slate-500">%s</span>' % esc_html(tier.get("period")))
            L.append('              </div>')
            L.append('              <ul className="mt-6 flex-1 space-y-3 text-sm text-slate-600">')
            for feat in tier.get("features", []):
                L.append('                <li className="flex items-start gap-2">')
                L.append('                  <span style={{ color: PRIMARY }}>' + icon_svg("check", "mt-0.5 h-4 w-4 shrink-0") + '</span>')
                L.append('                  <span>%s</span>' % esc_html(feat))
                L.append('                </li>')
            L.append('              </ul>')
            if featured:
                L.append('              <a href="%s" className="mt-8 rounded-lg px-4 py-2.5 text-center text-sm font-semibold text-white transition hover:opacity-90" style={{ backgroundColor: PRIMARY }}>%s</a>'
                         % (esc_attr(tier.get("href", primary["href"])), esc_html(tier.get("cta", "Choose plan"))))
            else:
                L.append('              <a href="%s" className="mt-8 rounded-lg border border-slate-300 px-4 py-2.5 text-center text-sm font-semibold text-slate-700 transition hover:bg-slate-50">%s</a>'
                         % (esc_attr(tier.get("href", primary["href"])), esc_html(tier.get("cta", "Choose plan"))))
            L.append('            </div>')
        L.append('          </div>')
        L.append('        </div>')
        L.append('      </section>')

    # ---- FAQ ----
    if faq:
        L.append('      {/* FAQ */}')
        L.append('      <section id="faq" className="border-t border-slate-100 bg-slate-50 py-24">')
        L.append('        <div className="mx-auto max-w-3xl px-6">')
        L.append('          <h2 className="text-center text-3xl font-bold tracking-tight">Frequently asked questions</h2>')
        L.append('          <div className="mt-12 divide-y divide-slate-200 overflow-hidden rounded-2xl border border-slate-200 bg-white">')
        for item in faq:
            L.append('            <details className="group p-6">')
            L.append('              <summary className="flex cursor-pointer list-none items-center justify-between font-semibold">')
            L.append('                <span>%s</span>' % esc_html(item.get("q", "")))
            L.append('                <span className="ml-4 text-slate-400 transition group-open:rotate-45">+</span>')
            L.append('              </summary>')
            L.append('              <p className="mt-3 text-sm leading-relaxed text-slate-600">%s</p>' % esc_html(item.get("a", "")))
            L.append('            </details>')
        L.append('          </div>')
        L.append('        </div>')
        L.append('      </section>')

    # ---- CTA banner ----
    L.append('      {/* CTA */}')
    L.append('      <section className="py-24">')
    L.append('        <div className="mx-auto max-w-4xl px-6">')
    L.append('          <div className="rounded-3xl px-8 py-16 text-center text-white" style={{ backgroundColor: PRIMARY }}>')
    L.append('            <h2 className="text-3xl font-bold tracking-tight">Ready to get started?</h2>')
    L.append('            <p className="mx-auto mt-3 max-w-xl text-white/80">Join the teams already building with %s.</p>' % esc_html(product))
    L.append('            <a href="%s" className="mt-8 inline-block rounded-lg bg-white px-6 py-3 text-base font-semibold shadow-md transition hover:bg-slate-100" style={{ color: PRIMARY }}>%s</a>'
             % (esc_attr(primary["href"]), esc_html(primary["label"])))
    L.append('          </div>')
    L.append('        </div>')
    L.append('      </section>')

    # ---- Footer ----
    L.append('      {/* Footer */}')
    L.append('      <footer className="border-t border-slate-100 py-10">')
    L.append('        <div className="mx-auto flex max-w-6xl flex-col items-center justify-between gap-4 px-6 text-sm text-slate-500 sm:flex-row">')
    L.append('          <span>&copy; {new Date().getFullYear()} %s. All rights reserved.</span>' % esc_html(product))
    L.append('          <div className="flex gap-6">')
    L.append('            <a href="#" className="hover:text-slate-900">Privacy</a>')
    L.append('            <a href="#" className="hover:text-slate-900">Terms</a>')
    L.append('            <a href="#" className="hover:text-slate-900">Contact</a>')
    L.append('          </div>')
    L.append('        </div>')
    L.append('      </footer>')

    L.append('    </div>')
    L.append('  );')
    L.append('}')
    L.append('')
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# HTML renderer
# --------------------------------------------------------------------------- #
def render_html(cfg):
    product = cfg["product"]
    tagline = cfg.get("tagline", "")
    description = cfg.get("description", "")
    primary = cta(cfg.get("primaryCta"), "Get started", "#")
    secondary = cfg.get("secondaryCta")
    secondary = cta(secondary, "Learn more", "#") if secondary else None
    features = cfg.get("features", [])
    pricing = cfg.get("pricing", [])
    faq = cfg.get("faq", [])
    primary_color = (cfg.get("theme") or {}).get("primary", "#0066CC")

    nav_links = []
    if features:
        nav_links.append(("Features", "#features"))
    if pricing:
        nav_links.append(("Pricing", "#pricing"))
    if faq:
        nav_links.append(("FAQ", "#faq"))

    L = []
    L.append("<!DOCTYPE html>")
    L.append('<html lang="en">')
    L.append("<head>")
    L.append('  <meta charset="UTF-8" />')
    L.append('  <meta name="viewport" content="width=device-width, initial-scale=1.0" />')
    L.append('  <title>%s%s</title>' % (esc_html(product), " — " + esc_html(tagline) if tagline else ""))
    if description:
        L.append('  <meta name="description" content="%s" />' % esc_attr(description))
    L.append('  <script src="https://cdn.tailwindcss.com"></script>')
    L.append("  <style>:root { --primary: %s; }</style>" % primary_color)
    L.append("</head>")
    L.append('<body class="min-h-screen bg-white text-slate-900 antialiased">')

    # Nav
    L.append('  <header class="sticky top-0 z-30 border-b border-slate-100 bg-white/80 backdrop-blur">')
    L.append('    <nav class="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">')
    L.append('      <a href="#" class="flex items-center gap-2 text-lg font-bold">')
    L.append('        <span class="inline-block h-7 w-7 rounded-lg" style="background-color: var(--primary)"></span>%s' % esc_html(product))
    L.append('      </a>')
    L.append('      <div class="hidden items-center gap-8 md:flex">')
    for label, href in nav_links:
        L.append('        <a href="%s" class="text-sm font-medium text-slate-600 hover:text-slate-900">%s</a>'
                 % (esc_attr(href), esc_html(label)))
    L.append('      </div>')
    L.append('      <a href="%s" class="rounded-lg px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:opacity-90" style="background-color: var(--primary)">%s</a>'
             % (esc_attr(primary["href"]), esc_html(primary["label"])))
    L.append('    </nav>')
    L.append('  </header>')

    # Hero
    L.append('  <section class="mx-auto max-w-6xl px-6 py-24 text-center">')
    L.append('    <h1 class="mx-auto max-w-3xl text-4xl font-extrabold tracking-tight sm:text-6xl">%s</h1>'
             % esc_html(tagline or product))
    if description:
        L.append('    <p class="mx-auto mt-6 max-w-2xl text-lg text-slate-600">%s</p>' % esc_html(description))
    L.append('    <div class="mt-10 flex flex-col items-center justify-center gap-4 sm:flex-row">')
    L.append('      <a href="%s" class="rounded-lg px-6 py-3 text-base font-semibold text-white shadow-md transition hover:opacity-90" style="background-color: var(--primary)">%s</a>'
             % (esc_attr(primary["href"]), esc_html(primary["label"])))
    if secondary:
        L.append('      <a href="%s" class="rounded-lg border border-slate-300 px-6 py-3 text-base font-semibold text-slate-700 transition hover:border-slate-400 hover:bg-slate-50">%s</a>'
                 % (esc_attr(secondary["href"]), esc_html(secondary["label"])))
    L.append('    </div>')
    L.append('  </section>')

    # Features
    if features:
        L.append('  <section id="features" class="border-t border-slate-100 bg-slate-50 py-24">')
        L.append('    <div class="mx-auto max-w-6xl px-6">')
        L.append('      <h2 class="text-center text-3xl font-bold tracking-tight">Everything you need</h2>')
        L.append('      <div class="mt-14 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">')
        for f in features:
            L.append('        <div class="rounded-2xl border border-slate-100 bg-white p-6 shadow-sm">')
            L.append('          <div class="flex h-11 w-11 items-center justify-center rounded-xl text-white" style="background-color: var(--primary)">')
            L.append('            ' + icon_svg_html(f.get("icon", "spark"), "h-5 w-5"))
            L.append('          </div>')
            L.append('          <h3 class="mt-5 text-lg font-semibold">%s</h3>' % esc_html(f.get("title", "")))
            L.append('          <p class="mt-2 text-sm leading-relaxed text-slate-600">%s</p>' % esc_html(f.get("description", "")))
            L.append('        </div>')
        L.append('      </div>')
        L.append('    </div>')
        L.append('  </section>')

    # Pricing
    if pricing:
        L.append('  <section id="pricing" class="py-24">')
        L.append('    <div class="mx-auto max-w-6xl px-6">')
        L.append('      <h2 class="text-center text-3xl font-bold tracking-tight">Simple, transparent pricing</h2>')
        L.append('      <div class="mt-14 grid gap-8 lg:grid-cols-3">')
        for tier in pricing:
            featured = tier.get("featured", False)
            extra = ' ring-2' if featured else ''
            style = ' style="border-color: var(--primary)"' if featured else ''
            L.append('        <div class="flex flex-col rounded-2xl border border-slate-200 bg-white p-8 shadow-sm%s"%s>' % (extra, style))
            if featured:
                L.append('          <span class="mb-4 inline-block w-fit rounded-full px-3 py-1 text-xs font-semibold text-white" style="background-color: var(--primary)">Most popular</span>')
            L.append('          <h3 class="text-lg font-semibold">%s</h3>' % esc_html(tier.get("name", "")))
            L.append('          <div class="mt-4 flex items-baseline gap-1">')
            L.append('            <span class="text-4xl font-extrabold">%s</span>' % esc_html(tier.get("price", "")))
            if tier.get("period"):
                L.append('            <span class="text-sm text-slate-500">%s</span>' % esc_html(tier.get("period")))
            L.append('          </div>')
            L.append('          <ul class="mt-6 flex-1 space-y-3 text-sm text-slate-600">')
            for feat in tier.get("features", []):
                L.append('            <li class="flex items-start gap-2">')
                L.append('              <span style="color: var(--primary)">' + icon_svg_html("check", "mt-0.5 h-4 w-4 shrink-0") + '</span>')
                L.append('              <span>%s</span>' % esc_html(feat))
                L.append('            </li>')
            L.append('          </ul>')
            if featured:
                L.append('          <a href="%s" class="mt-8 rounded-lg px-4 py-2.5 text-center text-sm font-semibold text-white transition hover:opacity-90" style="background-color: var(--primary)">%s</a>'
                         % (esc_attr(tier.get("href", primary["href"])), esc_html(tier.get("cta", "Choose plan"))))
            else:
                L.append('          <a href="%s" class="mt-8 rounded-lg border border-slate-300 px-4 py-2.5 text-center text-sm font-semibold text-slate-700 transition hover:bg-slate-50">%s</a>'
                         % (esc_attr(tier.get("href", primary["href"])), esc_html(tier.get("cta", "Choose plan"))))
            L.append('        </div>')
        L.append('      </div>')
        L.append('    </div>')
        L.append('  </section>')

    # FAQ
    if faq:
        L.append('  <section id="faq" class="border-t border-slate-100 bg-slate-50 py-24">')
        L.append('    <div class="mx-auto max-w-3xl px-6">')
        L.append('      <h2 class="text-center text-3xl font-bold tracking-tight">Frequently asked questions</h2>')
        L.append('      <div class="mt-12 divide-y divide-slate-200 overflow-hidden rounded-2xl border border-slate-200 bg-white">')
        for item in faq:
            L.append('        <details class="group p-6">')
            L.append('          <summary class="flex cursor-pointer list-none items-center justify-between font-semibold">')
            L.append('            <span>%s</span>' % esc_html(item.get("q", "")))
            L.append('            <span class="ml-4 text-slate-400 transition group-open:rotate-45">+</span>')
            L.append('          </summary>')
            L.append('          <p class="mt-3 text-sm leading-relaxed text-slate-600">%s</p>' % esc_html(item.get("a", "")))
            L.append('        </details>')
        L.append('      </div>')
        L.append('    </div>')
        L.append('  </section>')

    # CTA
    L.append('  <section class="py-24">')
    L.append('    <div class="mx-auto max-w-4xl px-6">')
    L.append('      <div class="rounded-3xl px-8 py-16 text-center text-white" style="background-color: var(--primary)">')
    L.append('        <h2 class="text-3xl font-bold tracking-tight">Ready to get started?</h2>')
    L.append('        <p class="mx-auto mt-3 max-w-xl text-white/80">Join the teams already building with %s.</p>' % esc_html(product))
    L.append('        <a href="%s" class="mt-8 inline-block rounded-lg bg-white px-6 py-3 text-base font-semibold shadow-md transition hover:bg-slate-100" style="color: var(--primary)">%s</a>'
             % (esc_attr(primary["href"]), esc_html(primary["label"])))
    L.append('      </div>')
    L.append('    </div>')
    L.append('  </section>')

    # Footer
    L.append('  <footer class="border-t border-slate-100 py-10">')
    L.append('    <div class="mx-auto flex max-w-6xl flex-col items-center justify-between gap-4 px-6 text-sm text-slate-500 sm:flex-row">')
    L.append('      <span>&copy; <span id="year"></span> %s. All rights reserved.</span>' % esc_html(product))
    L.append('      <div class="flex gap-6">')
    L.append('        <a href="#" class="hover:text-slate-900">Privacy</a>')
    L.append('        <a href="#" class="hover:text-slate-900">Terms</a>')
    L.append('        <a href="#" class="hover:text-slate-900">Contact</a>')
    L.append('      </div>')
    L.append('    </div>')
    L.append('  </footer>')
    L.append('  <script>document.getElementById("year").textContent = new Date().getFullYear();</script>')
    L.append("</body>")
    L.append("</html>")
    L.append("")
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def build_parser():
    parser = argparse.ArgumentParser(
        description="Scaffold a marketing landing page from a JSON config."
    )
    parser.add_argument("config", help="Path to the config.json file.")
    parser.add_argument(
        "--format",
        choices=["tsx", "html"],
        default="tsx",
        help="Output format: tsx (React + Tailwind) or html (Tailwind CDN). Default: tsx.",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Output file path. Defaults to LandingPage.tsx or landing.html.",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    cfg = load_config(args.config)

    if args.format == "tsx":
        content = render_tsx(cfg)
        out_path = args.out or "LandingPage.tsx"
    else:
        content = render_html(cfg)
        out_path = args.out or "landing.html"

    out = Path(out_path)
    if out.parent and not out.parent.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
    try:
        out.write_text(content, encoding="utf-8")
    except OSError as exc:
        raise SystemExit(f"error: could not write output to {out_path}: {exc}")

    # Summary
    print("Landing page generated.")
    print(f"  product : {cfg['product']}")
    print(f"  format  : {args.format}")
    print(f"  output  : {out_path}")
    sections = ["Nav", "Hero"]
    if cfg.get("features"):
        sections.append(f"Features ({len(cfg['features'])})")
    if cfg.get("pricing"):
        sections.append(f"Pricing ({len(cfg['pricing'])})")
    if cfg.get("faq"):
        sections.append(f"FAQ ({len(cfg['faq'])})")
    sections += ["CTA", "Footer"]
    print(f"  sections: {', '.join(sections)}")
    print(f"  lines   : {content.count(chr(10)) + 1}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
