---
name: foglamp-scan
description: Analyzes a codebase's AI usage (models, agents, tools, integrations, and main flows) and publishes a shareable "codebase scan" diagram to foglamp.dev as a public, unlisted link. Use this whenever the user asks to "scan this repo", "map the codebase", "show how this app uses AI", "publish an architecture diagram", "generate a foglamp scan", or wants a shareable visual summary of their AI-powered application's architecture. Always confirms with the user before uploading anything externally, since data leaves the local environment.
compatibility: Requires network access to api.foglamp.dev (curl) and read access to the target repository.
---

# Foglamp Scan

Produce a small JSON "scan" describing how a codebase uses AI, then publish it to
foglamp.dev, which renders it into a shareable architecture diagram. You only ever
produce the JSON data — never write HTML/CSS/rendering code yourself; foglamp's
renderer handles that.

## When to use this

Trigger on requests like:
- "scan this repo and publish it to foglamp"
- "map how this codebase uses AI"
- "generate an architecture scan / codebase map"
- "show our agents, models, and tools as a diagram"
- "update our foglamp scan"

## Overview of the flow

1. Investigate the target repository (read-only).
2. Build the JSON described in **Output contract** below.
3. Write it to `.foglamp/scan.json`.
4. **Get explicit consent before uploading anything.** Tell the user plainly:
   > "This uploads a high-level summary of your architecture (models, tools,
   > integrations, and main flows — no code or secrets) to foglamp.dev and
   > creates a public, unlisted link."

   Do not proceed to the publish step until the user agrees. If they decline,
   stop after step 3 and leave `.foglamp/scan.json` on disk for them to inspect.
5. Publish it (see **Publish**) and capture the JSON response.
6. Save the response to `.foglamp/scan.lock.json` so a later run updates the
   same URL instead of creating a new one. Make sure `.foglamp/` is gitignored
   — `editToken` in the lock file is a secret credential, not a shareable one.
7. Open the returned `url` and give it to the user.

## How to investigate the repo

- Find where AI actually runs: `generateText` / `streamText` / `generateObject`
  / `streamObject`, `@ai-sdk/*` providers, agent loops, tool definitions
  (`tool({...})`), or equivalent patterns in other SDKs (OpenAI SDK, Anthropic
  SDK, LangChain, etc.).
- Identify the models in use and their provider (OpenAI, Anthropic, Google, …).
- Identify tools models can call (web search/Exa, scraping/Firecrawl, Parallel,
  DB queries, internal functions) and external integrations/services (Stripe,
  Twilio, Slack, etc.).
- Map the main flows: entry points (routes, webhooks, pages, CLIs), scheduled
  jobs (crons/queues/workers), the agents, the models/tools they use, and the
  datastores/services they read and write.
- Prefer reading actual source (grep for the patterns above) over inferring
  from README/docs alone — the scan should reflect what the code does.

## Output contract — write EXACTLY this shape to `.foglamp/scan.json`

```json
{
  "version": 1,
  "project": {
    "name": "string (<=48)",
    "slug": "lowercase-dashed (<=48)",
    "tagline": "one line (<=80, optional)",
    "iconDomain": "favicon domain for the project, e.g. acme.com (optional)",
    "date": "YYYY-MM-DD"
  },
  "stats": { "agents": 0, "models": 0, "tools": 0, "integrations": 0 },
  "topModels":       [ { "id": "gpt-4o", "label": "GPT-4o", "domain": "openai.com" } ],
  "topTools":        [ { "id": "exa", "label": "Exa", "domain": "exa.ai" } ],
  "topIntegrations": [ { "id": "stripe", "label": "Stripe", "domain": "stripe.com" } ],
  "graph": {
    "nodes": [
      { "id": "chat", "label": "Dashboard chat", "kind": "entry", "sub": "/api/chat" },
      { "id": "agent", "label": "Support agent", "kind": "agent", "sub": "streamText",
        "detail": "src/agents/support.ts — answers tickets with order lookups (<=200, optional)" },
      { "id": "gpt4o", "label": "GPT-4o", "kind": "model", "domain": "openai.com" }
    ],
    "edges": [ { "from": "chat", "to": "agent" }, { "from": "agent", "to": "gpt4o", "label": "calls" } ]
  }
}
```

## Rules (keep every scan consistent — do not break these)

- Caps: `topModels` <= 3, `topTools` <= 10, `topIntegrations` <= 10,
  `graph.nodes` <= 24, `graph.edges` <= 48. Aim for 14-22 nodes on a
  substantial codebase — the map should feel rich, not sparse.
- Give every distinct agent its OWN node when there are <= 10 agents; only
  merge agents into one node when they are numerous and near-identical (then
  say so in `sub`, e.g. "12 near-identical scrapers"). Chain agents with
  agent->agent edges when one feeds the next.
- `group` (optional, on nodes, <=24 chars): tag sequential pipeline stages with
  a shared group name (e.g. "Setup pipeline") — those nodes render as one
  labeled vertical stack, keeping deep chains compact. Use 2-3 groups of 3-6
  nodes for long pipelines; leave hub-and-spoke nodes ungrouped.
- Node `label` <= 28 chars, `sub` <= 40 chars, edge `label` <= 24 chars.
- `kind` is one of: `entry` (trigger/route/page/CLI), `cron` (scheduled job),
  `agent`, `model`, `tool`, `store` (DB/cache/index), `external` (3rd-party
  API).
- `domain` is a favicon domain with no scheme (`openai.com`, `anthropic.com`,
  `exa.ai`, `clickhouse.com`). Add it to anything a recognizable
  company/product owns; omit it for purely internal nodes (entries, crons,
  internal tools). Use the product domain for models (`gemini.google.com` for
  Gemini, `claude.ai` for Claude).
- `detail` (optional, <=200 chars) is shown when a node is clicked — file path
  plus one sentence of what it does is ideal.
- Every edge's `from`/`to` must reference an existing node id; ids unique.
- Use today's date for `project.date`.

Before publishing, run the bundled validator to catch violations early:

```bash
python3 scripts/validate_scan.py .foglamp/scan.json
```

Fix any reported issues and re-run until it passes. On a 422 from the API,
the same script's checks are the first place to look.

## Publish

First run (no `.foglamp/scan.lock.json`):

```bash
curl -sS -X POST https://api.foglamp.dev/scan \
  -H 'content-type: application/json' --data @.foglamp/scan.json
```

Update run (a `.foglamp/scan.lock.json` exists) — keep the same URL:

```bash
jq -n --slurpfile d .foglamp/scan.json \
      --arg t "$(jq -r .editToken .foglamp/scan.lock.json)" \
      '{data: $d[0], editToken: $t}' \
| curl -sS -X POST https://api.foglamp.dev/scan \
    -H 'content-type: application/json' --data @-
```

The response is JSON: `{ "slug", "url", "editToken", "expiresAt" }`. Save it to
`.foglamp/scan.lock.json`, then open `url`. On a 422 error, fix
`.foglamp/scan.json` to satisfy the rules (re-run the validator) and retry.

**Note on environments with restricted network egress:** if `api.foglamp.dev`
isn't reachable (e.g. an allowlisted-domains sandbox), tell the user the JSON
was generated and validated successfully but couldn't be published from this
environment, and offer the `.foglamp/scan.json` file directly instead.
