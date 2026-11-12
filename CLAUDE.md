# CLAUDE.md

Guidance for AI coding agents working in this repository.

## Project

<!-- Replace with 2-3 sentences: what the product does and who it's for. -->

## Repository layout

- `api/` — Python backend (FastAPI): business logic, AI/LLM calls, integrations.
- `web/` — Frontend (Next.js, TypeScript, Tailwind). Next.js conventions: @web/AGENTS.md
- `supabase/` — Database migrations, seed data and local Supabase config.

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

- All code, comments, commits and docs in English. User-facing UI text may use the product's language.
- Conventional Commits with a scope: `feat(api): ...`, `fix(web): ...`.
- Python: full type hints (pyright strict). Pydantic models for I/O. Never a bare ignore; use `# pyright: ignore[rule]` with a reason.
- TypeScript: strict mode. No `any` without a comment explaining why.
- API modules are vertical slices: `app/<module>/{router,service,schemas,repo}.py`. Abstract at the edges (external services behind a `Protocol`), concrete in the core.
- Config comes from env vars via `app/config.py`. Never hardcode URLs or keys. Document new vars in `.env.example`.
- Database changes only via migrations (`npx supabase migration new <name>`). Every table has RLS enabled.
- Logging: `structlog.get_logger(__name__)`, event names as `resource.action` (e.g. `invoice.parsed`). Never log secrets.

## How to work

1. For anything non-trivial, propose a short plan before writing code.
2. Work in small slices; each slice ends with passing checks.
3. Add or update tests for every behavior change.
4. Run the relevant checks before saying a task is done.
5. If a requirement is ambiguous, ask instead of guessing.

## Never

- Commit secrets or `.env` files.
- Bypass hooks with `--no-verify`.
- Edit a migration that was already applied; create a new one instead.
- Use the Supabase secret key in `web/`.
