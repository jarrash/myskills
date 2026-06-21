#!/usr/bin/env python3
"""project_bootstrapper.py — Scaffold a new SaaS project skeleton from a config.json.

Standard library only. Run with:

    python saas-scaffolder/scripts/project_bootstrapper.py config.json

See SKILL.md for the config schema and examples.
"""

import argparse
import json
import os
import sys
from pathlib import Path

# --------------------------------------------------------------------------- #
# Knowledge tables: stacks and features
# --------------------------------------------------------------------------- #

SUPPORTED_STACKS = ("next", "express")
SUPPORTED_FEATURES = ("auth", "billing", "database", "email")

# Base dependencies per stack.
STACK_DEPS = {
    "next": {
        "deps": {"next": "^14.2.0", "react": "^18.3.0", "react-dom": "^18.3.0"},
        "devDeps": {
            "typescript": "^5.4.0",
            "@types/node": "^20.12.0",
            "@types/react": "^18.3.0",
        },
        "scripts": {
            "dev": "next dev",
            "build": "next build",
            "start": "next start",
            "lint": "next lint",
            "test": "node --test",
        },
    },
    "express": {
        "deps": {"express": "^4.19.0", "dotenv": "^16.4.0"},
        "devDeps": {
            "typescript": "^5.4.0",
            "@types/node": "^20.12.0",
            "@types/express": "^4.17.0",
            "tsx": "^4.7.0",
        },
        "scripts": {
            "dev": "tsx watch src/index.ts",
            "build": "tsc",
            "start": "node dist/index.js",
            "test": "node --test",
        },
    },
}

# Extra dependencies pulled in by each feature.
FEATURE_DEPS = {
    "auth": {"deps": {"jsonwebtoken": "^9.0.0", "bcryptjs": "^2.4.3"}, "devDeps": {}},
    "billing": {"deps": {"stripe": "^15.0.0"}, "devDeps": {}},
    "database": {"deps": {"@prisma/client": "^5.13.0"}, "devDeps": {"prisma": "^5.13.0"}},
    "email": {"deps": {"resend": "^3.2.0"}, "devDeps": {}},
}

# Environment variable keys contributed by each feature.
FEATURE_ENV = {
    "auth": [("AUTH_SECRET", "replace-with-a-long-random-string")],
    "billing": [
        ("STRIPE_SECRET_KEY", "sk_test_xxx"),
        ("STRIPE_WEBHOOK_SECRET", "whsec_xxx"),
    ],
    "database": [("DATABASE_URL", "postgresql://user:password@localhost:5432/mydb")],
    "email": [("RESEND_API_KEY", "re_xxx")],
}


# --------------------------------------------------------------------------- #
# Feature stub file contents
# --------------------------------------------------------------------------- #

def stub_auth() -> str:
    return '''\
// src/lib/auth.ts
// Minimal authentication helpers. Replace with your auth provider of choice.
import jwt from "jsonwebtoken";
import bcrypt from "bcryptjs";

const AUTH_SECRET = process.env.AUTH_SECRET ?? "";

export async function hashPassword(plain: string): Promise<string> {
  return bcrypt.hash(plain, 10);
}

export async function verifyPassword(plain: string, hash: string): Promise<boolean> {
  return bcrypt.compare(plain, hash);
}

export function signSession(payload: Record<string, unknown>): string {
  return jwt.sign(payload, AUTH_SECRET, { expiresIn: "7d" });
}

export function verifySession<T = Record<string, unknown>>(token: string): T {
  return jwt.verify(token, AUTH_SECRET) as T;
}
'''


def stub_billing() -> str:
    return '''\
// src/lib/billing.ts
// Stripe billing helpers. See https://docs.stripe.com.
import Stripe from "stripe";

export const stripe = new Stripe(process.env.STRIPE_SECRET_KEY ?? "", {
  apiVersion: "2024-04-10",
});

export async function createCheckoutSession(priceId: string, customerEmail: string) {
  return stripe.checkout.sessions.create({
    mode: "subscription",
    line_items: [{ price: priceId, quantity: 1 }],
    customer_email: customerEmail,
    success_url: "http://localhost:3000/billing/success",
    cancel_url: "http://localhost:3000/billing/cancel",
  });
}
'''


def stub_db() -> str:
    return '''\
// src/lib/db.ts
// Database client (Prisma). Run `npx prisma init` then `npx prisma generate`.
import { PrismaClient } from "@prisma/client";

const globalForPrisma = globalThis as unknown as { prisma?: PrismaClient };

export const db = globalForPrisma.prisma ?? new PrismaClient();

if (process.env.NODE_ENV !== "production") {
  globalForPrisma.prisma = db;
}
'''


def stub_email() -> str:
    return '''\
// src/lib/email.ts
// Transactional email via Resend. See https://resend.com/docs.
import { Resend } from "resend";

const resend = new Resend(process.env.RESEND_API_KEY ?? "");

export async function sendEmail(to: string, subject: string, html: string) {
  return resend.emails.send({
    from: "noreply@example.com",
    to,
    subject,
    html,
  });
}
'''


FEATURE_STUBS = {
    "auth": ("src/lib/auth.ts", stub_auth),
    "billing": ("src/lib/billing.ts", stub_billing),
    "database": ("src/lib/db.ts", stub_db),
    "email": ("src/lib/email.ts", stub_email),
}


# --------------------------------------------------------------------------- #
# Config loading and validation
# --------------------------------------------------------------------------- #

def die(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def load_config(path: str) -> dict:
    cfg_path = Path(path)
    if not cfg_path.exists():
        die(f"config file not found: {path}")
    try:
        raw = cfg_path.read_text(encoding="utf-8")
    except OSError as exc:
        die(f"could not read config file {path}: {exc}")
    try:
        cfg = json.loads(raw)
    except json.JSONDecodeError as exc:
        die(f"invalid JSON in {path}: {exc}")
    if not isinstance(cfg, dict):
        die("config must be a JSON object")

    name = cfg.get("name")
    if not name or not isinstance(name, str):
        die("config must include a non-empty string \"name\"")

    stack = cfg.get("stack", "next")
    if stack not in SUPPORTED_STACKS:
        die(f"unsupported stack {stack!r}; choose one of {', '.join(SUPPORTED_STACKS)}")

    features = cfg.get("features", [])
    if not isinstance(features, list):
        die("\"features\" must be a list")
    unknown = [f for f in features if f not in SUPPORTED_FEATURES]
    if unknown:
        die(
            f"unknown feature(s): {', '.join(map(str, unknown))}; "
            f"valid features are {', '.join(SUPPORTED_FEATURES)}"
        )

    cfg["name"] = name
    cfg["stack"] = stack
    cfg["features"] = features
    cfg.setdefault("description", "")
    cfg.setdefault("packageManager", "npm")
    cfg.setdefault("outputDir", "./generated")
    return cfg


# --------------------------------------------------------------------------- #
# Plan building
# --------------------------------------------------------------------------- #

def build_package_json(cfg: dict) -> str:
    stack = cfg["stack"]
    base = STACK_DEPS[stack]
    deps = dict(base["deps"])
    dev_deps = dict(base["devDeps"])
    for feature in cfg["features"]:
        fd = FEATURE_DEPS.get(feature, {})
        deps.update(fd.get("deps", {}))
        dev_deps.update(fd.get("devDeps", {}))

    pkg = {
        "name": cfg["name"],
        "version": "0.1.0",
        "private": True,
        "description": cfg["description"],
        "scripts": dict(base["scripts"]),
        "dependencies": dict(sorted(deps.items())),
        "devDependencies": dict(sorted(dev_deps.items())),
    }
    return json.dumps(pkg, indent=2) + "\n"


def build_env_example(cfg: dict) -> str:
    lines = ["# Environment variables — copy to .env and fill in real values", ""]
    lines.append(f'NODE_ENV="development"')
    if cfg["stack"] == "next":
        lines.append('NEXT_PUBLIC_APP_URL="http://localhost:3000"')
    else:
        lines.append('PORT="3000"')
    for feature in cfg["features"]:
        keys = FEATURE_ENV.get(feature, [])
        if keys:
            lines.append("")
            lines.append(f"# {feature}")
            for key, placeholder in keys:
                lines.append(f'{key}="{placeholder}"')
    return "\n".join(lines) + "\n"


def build_readme(cfg: dict) -> str:
    pm = cfg["packageManager"]
    install_cmd = {"npm": "npm install", "pnpm": "pnpm install", "yarn": "yarn"}.get(pm, f"{pm} install")
    run_cmd = "npm run dev" if pm == "npm" else f"{pm} dev"
    features = ", ".join(cfg["features"]) if cfg["features"] else "none"
    return f"""# {cfg['name']}

{cfg['description']}

Bootstrapped with **saas-scaffolder** ({cfg['stack']} stack).

## Features

{features}

## Getting started

```bash
{install_cmd}
cp .env.example .env   # then fill in your secrets
{run_cmd}
```

## Project structure

```
src/        application code
src/lib/    shared libraries and feature stubs
tests/      tests
public/     static assets
```
"""


def build_gitignore() -> str:
    return """\
node_modules/
.env
.env.local
dist/
.next/
*.log
.DS_Store
coverage/
"""


def build_app_config(cfg: dict) -> str:
    data = {
        "name": cfg["name"],
        "stack": cfg["stack"],
        "features": cfg["features"],
    }
    return json.dumps(data, indent=2) + "\n"


def build_entry_file(cfg: dict) -> tuple:
    """Return (relative_path, contents) for a stack-appropriate entry file."""
    if cfg["stack"] == "next":
        path = "src/app/page.tsx"
        contents = f'''\
// src/app/page.tsx
export default function Home() {{
  return <main><h1>{cfg["name"]}</h1></main>;
}}
'''
    else:
        path = "src/index.ts"
        contents = f'''\
// src/index.ts
import express from "express";

const app = express();
const port = process.env.PORT ?? 3000;

app.get("/", (_req, res) => {{
  res.json({{ name: "{cfg["name"]}", status: "ok" }});
}});

app.listen(port, () => console.log(`listening on :${{port}}`));
'''
    return path, contents


def build_plan(cfg: dict) -> tuple:
    """Return (target_dir, dirs, files) where files is dict path -> contents."""
    target = Path(cfg["outputDir"]).expanduser() / cfg["name"]

    dirs = ["src", "src/lib", "src/components", "tests", "public"]
    if cfg["stack"] == "next":
        dirs.append("src/app")
    else:
        dirs.append("src/routes")

    files = {}
    files["package.json"] = build_package_json(cfg)
    files[".env.example"] = build_env_example(cfg)
    files["README.md"] = build_readme(cfg)
    files[".gitignore"] = build_gitignore()
    files["app.config.json"] = build_app_config(cfg)

    entry_path, entry_contents = build_entry_file(cfg)
    files[entry_path] = entry_contents

    for feature in cfg["features"]:
        stub = FEATURE_STUBS.get(feature)
        if stub:
            rel_path, builder = stub
            files[rel_path] = builder()

    return target, dirs, files


# --------------------------------------------------------------------------- #
# Rendering and writing
# --------------------------------------------------------------------------- #

def print_tree(target: Path, dirs: list, files: dict) -> None:
    print(f"{target}{os.sep}")
    all_paths = sorted(set(dirs) | set(files.keys()))
    dir_set = set(dirs)
    for p in all_paths:
        suffix = os.sep if p in dir_set and p not in files else ""
        print(f"  {p}{suffix}")


def write_plan(target: Path, dirs: list, files: dict) -> None:
    target.mkdir(parents=True, exist_ok=True)
    for d in dirs:
        (target / d).mkdir(parents=True, exist_ok=True)
    for rel_path, contents in files.items():
        dest = target / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(contents, encoding="utf-8")


def print_next_steps(cfg: dict, target: Path) -> None:
    pm = cfg["packageManager"]
    install_cmd = {"npm": "npm install", "pnpm": "pnpm install", "yarn": "yarn"}.get(pm, f"{pm} install")
    run_cmd = "npm run dev" if pm == "npm" else f"{pm} dev"
    print("\nNext steps:")
    print(f"  cd {target}")
    print(f"  {install_cmd}")
    print("  cp .env.example .env   # then fill in your secrets")
    print(f"  {run_cmd}")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a new SaaS project skeleton from a config.json."
    )
    parser.add_argument("config", help="path to config.json describing the project")
    parser.add_argument(
        "--dry-run", action="store_true",
        help="print the plan without writing any files",
    )
    parser.add_argument(
        "--force", action="store_true",
        help="overwrite the target directory if it already exists",
    )
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    target, dirs, files = build_plan(cfg)

    print(f"Project:     {cfg['name']}")
    print(f"Stack:       {cfg['stack']}")
    print(f"Features:    {', '.join(cfg['features']) if cfg['features'] else 'none'}")
    print(f"Pkg manager: {cfg['packageManager']}")
    print(f"Target dir:  {target}")
    print()

    if args.dry_run:
        print("Plan (dry run — nothing written):")
        print_tree(target, dirs, files)
        print_next_steps(cfg, target)
        return 0

    if target.exists():
        if not args.force:
            die(f"target directory already exists: {target} (use --force to overwrite)")
        print(f"warning: overwriting existing files in {target} (--force)")

    write_plan(target, dirs, files)
    print("Created:")
    print_tree(target, dirs, files)
    print_next_steps(cfg, target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
