---
name: saas-scaffolder
description: "Use this skill when bootstrapping a brand-new SaaS project structure or skeleton — i.e. when the user wants to spin up the initial scaffolding for a SaaS app rather than write feature code in an existing one. This includes: generating the directory layout (src/, lib, components, tests, public); writing a starter package.json with dependencies inferred from the chosen stack and features; producing an .env.example with the right keys (DATABASE_URL, STRIPE_SECRET_KEY, AUTH_SECRET, RESEND_API_KEY, etc.); creating a README, .gitignore, and config file; and dropping in stub modules for auth, billing, database, and email. Trigger whenever the user says things like \"scaffold a SaaS,\" \"bootstrap a new project,\" \"set up the skeleton/boilerplate for a SaaS app,\" or supplies a project config describing stack and features. Supports Next.js and Express stacks."
---

# SaaS Scaffolder Skill

## Quick Reference

| Task | Command |
|------|---------|
| Preview the plan (no writes) | `python saas-scaffolder/scripts/project_bootstrapper.py config.json --dry-run` |
| Scaffold the project | `python saas-scaffolder/scripts/project_bootstrapper.py config.json` |
| Overwrite an existing target | `python saas-scaffolder/scripts/project_bootstrapper.py config.json --force` |

The script uses only the Python 3 standard library — no install step needed.

---

## Workflow

1. Write (or have the user provide) a `config.json` describing the project — see schema below.
2. **Always run with `--dry-run` first** to review the directories, files, and inferred dependencies.
3. Run for real once the plan looks right. Use `--force` only when intentionally overwriting.
4. Hand off the printed next steps (`cd`, install, copy `.env`, run dev).

---

## config.json Schema

```jsonc
{
  "name": "my-saas",                 // required, non-empty string — also the target subdir name
  "description": "...",              // optional, used in package.json + README
  "stack": "next",                   // optional, "next" (default) or "express"
  "features": ["auth", "billing",    // optional list; any of:
               "database", "email"], //   auth | billing | database | email
  "packageManager": "npm",           // optional, "npm" (default) | "pnpm" | "yarn"
  "outputDir": "./generated"         // optional, defaults to "./generated"
}
```

Scaffolding lands in `<outputDir>/<name>`.

### Field details

- **name** — required. Becomes the project folder and the `package.json` "name".
- **stack** — `next` produces `src/app/page.tsx` and Next deps; `express` produces `src/index.ts`, `src/routes/`, and Express deps. Unknown stacks error out.
- **features** — each enabled feature adds its dependencies, `.env.example` keys, and a stub module under `src/lib/`. Unknown features error out.
- **packageManager** — only affects the install/run commands printed in the README and next steps.
- **outputDir** — where to scaffold; created if missing.

### What each feature contributes

| Feature | Stub file | Deps added | .env keys |
|---------|-----------|------------|-----------|
| `auth` | `src/lib/auth.ts` | jsonwebtoken, bcryptjs | `AUTH_SECRET` |
| `billing` | `src/lib/billing.ts` | stripe | `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` |
| `database` | `src/lib/db.ts` | @prisma/client, prisma | `DATABASE_URL` |
| `email` | `src/lib/email.ts` | resend | `RESEND_API_KEY` |

---

## Examples

### Full Next.js SaaS (the bundled `config.json`)

```json
{
  "name": "acme-saas",
  "description": "Acme — a subscription SaaS for managing widgets.",
  "stack": "next",
  "features": ["auth", "billing", "database", "email"],
  "packageManager": "npm",
  "outputDir": "./generated"
}
```

### Minimal Express API with auth + database

```json
{
  "name": "api-service",
  "stack": "express",
  "features": ["auth", "database"],
  "packageManager": "pnpm"
}
```

---

## What Gets Generated

Always written:

- `package.json` — deps inferred from stack + features, with dev/start/build/test scripts
- `.env.example` — keys inferred from features
- `README.md`, `.gitignore`, `app.config.json`
- A stack entry file (`src/app/page.tsx` for Next, `src/index.ts` for Express)

Directories: `src/`, `src/lib/`, `src/components/`, `tests/`, `public/`, plus `src/app/` (Next) or `src/routes/` (Express).

Feature stub files are written **only** for enabled features.

---

## Flags & Error Handling

- `--dry-run` — prints the full tree and next steps without touching disk.
- `--force` — overwrites files in an existing target directory (otherwise the script refuses and exits non-zero).
- Missing config file, invalid JSON, missing `name`, or unknown stack/feature all produce a clear `error:` message on stderr and a non-zero exit.

---

## Dependencies

None beyond Python 3 standard library (`argparse`, `sys`, `json`, `os`, `pathlib`).
