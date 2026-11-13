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
