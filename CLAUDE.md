# CLAUDE.md

Guidance for AI coding agents working in this repository.

## Project

<!-- Replace with 2-3 sentences: what the product does and who it's for. -->

## Repository layout

- `api/` — Python backend (FastAPI): business logic, AI/LLM calls, integrations.
- `web/` — Frontend (Next.js, TypeScript, Tailwind). Next.js conventions: @web/AGENTS.md
- `supabase/` — Database migrations, seed data and local Supabase config.
- `docs/` — Product and engineering docs (map below).

## Docs map

| File | What it is |
|---|---|
| @docs/SPEC.md | What the app does. Source of truth for product rules and scope. |
| @docs/ROADMAP.md | Ordered steps, one PR each, with status and a link to the plan. |
| `docs/plans/NN-<slug>.md` | One plan per step, following `docs/plans/_template.md`. |
| `docs/decisions/NNN-<slug>.md` | Non-obvious decisions and why, following `docs/decisions/_template.md`. |

## Commands

Run from the repo root unless noted.

| Task | Command |
|---|---|
| Start local Supabase | `npm run db:start` |
| Reset local DB (migrations + seed) | `npm run db:reset` |
| Database tests (pgTAP, local stack) | `npm run db:test` |
| API dev server | `cd api && uv run fastapi dev app/main.py` |
| API checks | `cd api && uv run ruff check . && uv run ruff format --check . && uv run pyright && uv run pytest` |
| Web dev server | `cd web && npm run dev` |
| Web checks | `cd web && npm run lint && npm run typecheck` |
| End-to-end tests (Playwright, local stack; stop dev servers first) | `cd web && npm run e2e` |
| All hooks | `pre-commit run --all-files` |

## Conventions

- Code, comments, commits, plans and decisions in English. SPEC, ROADMAP and user-facing UI text in the product's language.
- Conventional Commits with a scope: `feat(api): ...`, `fix(web): ...`.
- Python: full type hints (pyright strict). Pydantic models for I/O. Never a bare ignore; use `# pyright: ignore[rule]` with a reason.
- TypeScript: strict mode. No `any` without a comment explaining why.
- API modules are vertical slices: `app/<module>/{router,service,schemas,repo}.py`. Abstract at the edges (external services behind a `Protocol`), concrete in the core.
- Config comes from env vars via `app/config.py`. Never hardcode URLs or keys. Document new vars in `.env.example`.
- Tests never read api/.env: build settings with make_settings from api/tests/settings.py.
- E2E tests (`web/e2e/`) seed their data with the test user's own token: each test signs up a new user and creates what it needs through the API and the Supabase Data/Storage APIs. Never the secret key (it bypasses RLS and hides broken policies), and no test-only endpoints or switches in production code. Playwright always starts its own servers (`reuseExistingServer: false`); don't change that to make a run pass.
- Database changes only via migrations (`npx supabase migration new <name>`). Every table has RLS enabled (`supabase/tests/database/00_rls.test.sql` checks it).
- New Supabase projects don't expose new `public` tables to the Data API: a table without grants fails with `42501`. So the migration that creates a table also, in the same file: enables RLS, adds one policy per operation, and grants explicitly to the roles that need it, e.g. `grant select, insert, update, delete on table public.x to authenticated;`. Grant to `anon` only for data that is public, and to `service_role` only if server code uses the secret key. Sequences and functions don't inherit table grants: grant `usage, select` on sequences of `serial` columns and `execute` on functions called through the API. The template sets `[api] auto_expose_new_tables = false` in `supabase/config.toml`, so the local stack behaves the same and a missing grant fails locally too.
- Logging: `structlog.get_logger(__name__)`, event names as `resource.action` (e.g. `invoice.parsed`). Never log secrets.
- Create and edit files with the edit tools, not shell heredocs.

## How to work (one ROADMAP step at a time)

1. **Plan** in plan mode with `/plan-step NN`: it reads SPEC, ROADMAP, decisions and earlier plans, and gives A/B options with a recommendation for each choice SPEC doesn't settle.
2. **Approve:** a hook saves the plan into `docs/plans/`; `/plan-step` renames it to `NN-<slug>.md` and stops.
3. **Execute** in a fresh session with `/run-plan NN` (add `PR n` for a multi-PR plan). One commit per step of the plan, each ending with passing checks; the first sets the step to `in progress`. Record unplanned decisions in the plan's "Decisions during execution". When executing a plan, run all steps without pausing to ask whether to continue. Stop only to ask a real question, when a check fails, or before any `--remote`, `--linked` or push command.
4. **Close** in the same PR with `/close-step` (`/run-plan` runs it in the plan's last PR): fill the plan's Learnings, set the step and the plan to `done` in the closing commit, push and open the PR.
5. **Ship:** apply migrations, then merge only after CI passes: `gh pr checks --watch --fail-fast && gh pr merge --squash --delete-branch`. Check in production.

## Deploy rules

- Apply migrations (`npx supabase db push --remote`) **before** merging, and keep them backward compatible with the code in production.
- Split a step into two PRs only when it changes the database or the API: backend first, deployed alone, then web.
- Set Vercel env vars for both Production and Preview. `NEXT_PUBLIC_*` changes need a redeploy.
- Previews use the production database: anything done on a preview changes real data.
- Before adopting a tool option or config file, check its current docs. Options get deprecated and settings get ignored.

## Permissions

`.claude/settings.json` sets what the agent may run. The rule: **secrets and remote databases are never touched by the model.**

- **Allowed without asking** (read-only or local-only): git status/diff/log/show/branch/add/commit/switch/checkout/fetch/pull; `uv run` pytest/ruff/pyright, `uv sync`, `uv add`; `npm run`, `npm install`, `npx tsc`, `npx eslint`; `pre-commit run`; `gh pr view/list/checks`, `gh issue view`, `gh run view`; local Supabase (`start`, `stop`, `status`, `db reset`, `migration new`, `test db`, `gen types --local`).
- **Always denied:** any command containing `--linked` or `--remote`, and `supabase link` (the cloud database is changed only by a human); `git push --force`/`-f`, `git reset --hard`, `git clean`, `--no-verify` and `git commit -n` (lost work or skipped hooks); reading or editing `.env*` files except `.env.example` (secrets).
- **Everything else asks**, including `git push`, `gh pr create` and `gh pr merge`.

Deny rules match text, so they also block a commit message or a `gh` body passed inline that contains `--linked` or `--remote`. Write those with `-F`/`--body-file`. Deny rules are a guardrail, not a security boundary: a command written in another form can get past them.

## Decisions

<!-- One line per record in docs/decisions/, e.g.
- 001 — Migrate before merge (ADR) -->

- None yet.

## Never

- Commit secrets or `.env` files.
- Commit directly to `main` (a hook blocks it) or bypass hooks with `--no-verify`.
- Edit a migration that was already applied; create a new one instead.
- Use the Supabase secret key in `web/`.
- Run `supabase db reset --linked`: it wipes the cloud database.
