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
| API dev server | `cd api && uv run fastapi dev app/main.py` |
| API checks | `cd api && uv run ruff check . && uv run ruff format --check . && uv run pyright && uv run pytest` |
| Web dev server | `cd web && npm run dev` |
| Web checks | `cd web && npm run lint && npm run typecheck` |
| All hooks | `pre-commit run --all-files` |

## Conventions

- Code, comments, commits, plans and decisions in English. SPEC, ROADMAP and user-facing UI text in the product's language.
- Conventional Commits with a scope: `feat(api): ...`, `fix(web): ...`.
- Python: full type hints (pyright strict). Pydantic models for I/O. Never a bare ignore; use `# pyright: ignore[rule]` with a reason.
- TypeScript: strict mode. No `any` without a comment explaining why.
- API modules are vertical slices: `app/<module>/{router,service,schemas,repo}.py`. Abstract at the edges (external services behind a `Protocol`), concrete in the core.
- Config comes from env vars via `app/config.py`. Never hardcode URLs or keys. Document new vars in `.env.example`.
- Tests never read api/.env: build settings with make_settings from api/tests/settings.py.
- Database changes only via migrations (`npx supabase migration new <name>`). Every table has RLS enabled.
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
