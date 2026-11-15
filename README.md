# startup-template

Opinionated starter for shipping MVPs fast without cutting corners:
FastAPI + Supabase + Next.js, with linting, strict typing, tests, hooks and CI from day one.
Product docs live in `docs/`: the spec, the roadmap, a plan per step and decision records.

## Stack

- **api/** — Python 3.14, FastAPI, Pydantic, structlog. Managed with uv.
- **web/** — Next.js, TypeScript, Tailwind.
- **supabase/** — Postgres, Auth, Storage. Migrations live in the repo.
- **Quality** — ruff, pyright (strict), pytest, ESLint, tsc, pre-commit, GitHub Actions.

## Prerequisites

- git and [gh](https://cli.github.com/)
- [uv](https://docs.astral.sh/uv/)
- Node.js (version in `web/.nvmrc`)
- Docker Desktop (with WSL integration on Windows)
- pre-commit: `uv tool install pre-commit`

## Getting started

```bash
# 0. Only once, right after creating the repo from the template
python3 scripts/init_project.py <your-project-name>

# 1. Install repo tooling and start local Supabase
npm install
npm run db:start

# 2. API
cd api
cp .env.example .env   # fill in the keys printed by db:start
uv sync

# 3. Web
cd ../web
npm install

# 4. Git hooks
cd ..
pre-commit install
```

## Running

```bash
cd api && uv run fastapi dev app/main.py   # http://localhost:8000/docs
cd web && npm run dev                      # http://localhost:3000
```

Supabase Studio runs at http://127.0.0.1:54323.

## Quality checks

Hooks run automatically: lint and format on commit, type checks and tests on push.
CI runs everything again on every push and pull request.

```bash
pre-commit run --all-files
```

### Database tests

The schema is tested with [pgTAP](https://pgtap.org/) against the local stack. Tests live in
`supabase/tests/database/NN_<topic>.test.sql`. Each file runs in a transaction that is rolled
back (`begin; select plan(n); ... select * from finish(); rollback;`), so tests leave no data
behind.

```bash
npm run db:start   # Supabase must be running
npm run db:reset   # apply every migration from scratch
npm run db:test    # run the pgTAP tests
```

In CI, the `db` job starts a fresh stack with only `db`, `gotrue` and `storage-api`, which applies
every migration from scratch, then runs `npm run db:test`. It needs no secrets. A broken migration
or a failing assertion turns the PR red.

### End-to-end tests

[Playwright](https://playwright.dev/) tests the web, the API and Supabase together, in Chromium,
from `web/e2e/`. The starter test checks that the home page loads and that a browser on the
web's origin can call the API's `/health`.

```bash
npm run db:start               # Supabase must be running
cd web
npx playwright install chromium   # once
npm run e2e                    # starts the API and `next dev`, runs the tests, stops them
```

Every run starts its own API (`:8000`) and web (`:3000`) and never reuses a running one, so it
can't test a stale server. Stop your dev servers first, or the run fails at once with "is
already used". Playwright reads `web/.env.local` and the API reads `api/.env`. Locally it uses 2
workers, because `next dev` compiles each route on its first request and more workers time out.
To test the production build as CI does: `npm run build && CI=1 npm run e2e`.

**Seeding data:** each test signs up its own user and creates what it needs through the same
doors a user has (the API and the Supabase Data and Storage APIs), with that user's own access
token. Never use the secret key (service role): it bypasses RLS, so a broken policy would go
unnoticed, and the key would have to live in the test environment. No test-only endpoints or
switches in production code either. Tests never share data, so they run in parallel without
cleanup.

In CI, the `e2e` job starts Supabase (without Studio and the other extras), builds the web, runs
the suite against `next start` with 4 workers and uploads the report and traces only when it
fails. It needs no secrets: the publishable key comes from `supabase status`.

## Workflow

Every change goes through a pull request. `main` only moves by squash merge.

1. Branch off `main`: `git switch -c <type>/<slug>` (e.g. `feat/upload-invoice`).
2. Commit in small steps with Conventional Commits. Hooks block commits to `main`.
3. Push and open a PR: `gh pr create`. The template's checklist covers what to do before and after merging.
4. Apply migrations before merging, if any: `npx supabase db push --remote`.
5. Merge only after CI passes (no green, no merge):
   `gh pr checks --watch --fail-fast && gh pr merge --squash --delete-branch`,
   then `git switch main && git pull`.
6. Check the change in production once the deploys finish.

AI-assisted steps follow the plan → approve → execute → close cycle in [CLAUDE.md](CLAUDE.md),
one ROADMAP step at a time:

1. In plan mode, `/plan-step NN` writes the step's plan; approving it saves it to `docs/plans/`.
2. In a fresh session (`/clear`), `/run-plan NN` creates the branch and makes one commit per
   step, then stops before pushing. For a plan split into PRs, `/run-plan NN PR 2` runs that PR.
3. In the plan's last PR, `/run-plan` ends with `/close-step`, which fills the Learnings,
   sets the step to `done` and opens the PR.

**Branch protection:** GitHub rulesets don't apply to private repos on the free plan,
so the `no-commit-to-branch` hook protects `main` locally. On a public repo or a paid
plan, also add a ruleset on `main` that requires a PR and passing CI.

## Deploy

Every merge to `main` deploys automatically: Vercel publishes `web/` and Railway publishes `api/`.
Pushes to other branches create Vercel preview deployments.

### Vercel (web)

- **Root Directory:** `web`
- `web/vercel.json` skips builds when nothing in `web/` changed.

### Railway (API)

Set these in the Railway dashboard (service → Settings):

- **Root Directory:** `/api` (it builds from `api/Dockerfile`)
- **Healthcheck Path:** `/health`
- **Watch Paths:** `/api/**` (patterns are matched from the repo root, even with a Root Directory set)
- **Wait for CI:** on, so a merge to `main` deploys only after GitHub Actions passes.
- **`CORS_ALLOW_ORIGINS`** (Variables): the Vercel production domain plus `http://localhost:3000`,
  comma-separated with no trailing slash, e.g. `https://<app>.vercel.app,http://localhost:3000`.
  Leave out Vercel preview origins: previews use the production database. Empty means no
  browser can call the API.

Variable changes are staged: open the purple banner at the top of the canvas and
click Deploy. A git push or a Redeploy doesn't apply them. With Wait for CI on,
that deploy also waits for CI.

### Supabase (database)

Apply migrations to the cloud project **before** merging, so the new API never runs against the old schema.
Write migrations to be backward compatible with the code currently in production.

```bash
npx supabase db push --remote
```

### Environment variables

- Set every Vercel variable for both **Production** and **Preview**, or preview builds fail.
- `NEXT_PUBLIC_*` values are baked in at build time, so changing one needs a redeploy.
- Previews use the production Supabase project, so anything done on a preview changes real data.

## Working with AI agents

See [CLAUDE.md](CLAUDE.md) for project conventions and agent guidance.
