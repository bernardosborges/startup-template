---
name: plan-step
description: Plan a ROADMAP step in plan mode. Reads the SPEC, ROADMAP, decisions and earlier plans, checks the step's dependencies are done, and writes the plan from docs/plans/_template.md. Use when the user runs /plan-step <NN>.
argument-hint: <NN>
disable-model-invocation: true
---

# Plan step $ARGUMENTS

Run this in plan mode. Only read and plan: nothing is implemented in this
session, not even after the plan is approved.

`NN` is the step number from `$ARGUMENTS`, padded to two digits in file
names (`3` → `03`). If it is missing or there is no such row in
`docs/ROADMAP.md`, say so and stop.

## 1. Read the context

- `docs/SPEC.md`: the source of truth for product rules and scope.
- `docs/ROADMAP.md`: the step's row and the steps around it.
- Every file in `docs/decisions/`: choices already settled. Don't reopen
  them as options.
- `docs/plans/_template.md`: the shape of the plan.
- For every plan in `docs/plans/` with `Status: done`: its "Decisions
  during execution" and "Learnings". Apply what they say to this plan.
- The code the step will touch, so the steps name real files and modules.

If `main` is behind `origin/main` (`git fetch && git status -sb`), say so:
the plan should be written against the latest `main`.

## 2. Check the dependencies

Work out which earlier steps this one needs (from the ROADMAP and SPEC, and
from what the code already has). If any of them isn't `done` in the ROADMAP,
list them, say this step can't be planned yet, and stop.

## 3. Check current docs

For every library, framework or service the plan relies on (Next.js,
Supabase, FastAPI, an LLM provider, a third-party API...), check its current
docs before choosing how to use it: `web/node_modules/next/dist/docs/` for
Next.js, the official docs on the web for the rest. Options get deprecated
and settings get ignored. Mention in the plan any docs that changed a choice.

## 4. Write the plan

Follow `docs/plans/_template.md` section by section. The first line must be
`# NN — <Step name>` (the hook names the saved file after it).

- **Header:** `Status: in progress`, the branch (`<type>/<slug>`), the
  dependencies and the SPEC sections and decisions it relies on.
- **Goal:** what the user gets, in one paragraph.
- **Out of scope:** what this step deliberately leaves out, so it isn't
  built by accident.
- **Decisions:** one entry per choice SPEC and `docs/decisions/` don't
  settle, each with A/B options (pros and cons) and a recommendation. Keep
  the rejected options.
- **Steps:** one commit per step, as a Conventional Commit message with a
  scope, each ending with the checks green.
- **Tests:** what is tested and at which layer, including authorization
  (another user or company can't see or change the data).
- **Verification:** local (commands to run), before merge (migrations, env
  vars, or "nothing") and production (what to check by hand after deploy).

### Splitting into PRs

Follow the deploy rules in CLAUDE.md: split into two PRs only when the step
changes the database or the API and the web depends on that change. Then:

- PR 1 is the backend (migrations, API), deployed alone; PR 2 is the web.
- Group the "Steps" under `### PR 1 — <name>` and `### PR 2 — <name>`
  headings, each with its own branch, and list both branches in the header.
- The closing `/close-step` goes in the last PR only.

Otherwise it is one PR, and the last step is the closing `/close-step`.

## 5. Present it

Show the plan for approval with `ExitPlanMode`. Put the decisions with
their recommendations where the user can see them, and ask about any that
really need their call.

## 6. After approval: stop

The hook saves the approved plan into `docs/plans/` with a date in its name.

- Rename it to `docs/plans/NN-<slug>.md` by dropping the date prefix
  (`2026-11-15-1030-03-login.md` → `03-login.md`).
- Don't create a branch, edit the ROADMAP, commit or implement anything:
  `/run-plan` does that.
- Tell the user the plan is saved at that path, and that the next step is
  `/clear` and then `/run-plan NN`.
