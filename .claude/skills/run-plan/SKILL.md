---
name: run-plan
description: Execute a saved step plan from docs/plans/. Creates the plan's branch from main, makes one commit per step with the checks green, records unplanned choices, and stops before any push. Use when the user runs /run-plan [NN] [PR n].
argument-hint: "[NN] [PR n]"
disable-model-invocation: true
---

# Run the plan

Arguments: `$ARGUMENTS`, read as `[NN] [PR n]`, both optional.

Run every step without pausing to ask whether to continue (CLAUDE.md rule).
Stop only to ask a real question, when a check fails, or before any push,
`--remote` or `--linked` command.

## 1. Find the plan and the PR

- With `NN`: the plan is `docs/plans/NN-*.md` (pad to two digits: `3` →
  `03`). Without it: the newest plan in `docs/plans/` (by step number, not
  `_template.md`). If none matches, or more than one does, say so and stop.
- If the plan's "Steps" are split into `### PR n` sections, run only one PR:
  - With `PR n`: that PR.
  - Without it: the first PR whose branch has no merged PR
    (`gh pr list --head <branch> --state merged --json number`).
  - If that PR depends on an earlier one that isn't merged, say so and stop.
- If every PR of the plan is already merged, say so and stop.

## 2. Check the starting point

- `git fetch`, then `git switch main` and `git pull --ff-only`.
- The working tree must be clean (`git status --porcelain`). The only
  exception is the plan file itself, untracked or changed, which `/plan-step`
  leaves behind; it goes into the first commit. Anything else: list it and
  stop.
- Create the branch named in the plan (or in this PR's section) from `main`:
  `git switch -c <branch>`. If it already exists, say so and stop.

## 3. First commit: start the step

Only in the plan's first PR (later PRs find the step already in progress
on `main`):

- In `docs/ROADMAP.md`, set the step's row to `in progress` and link the plan.
- In the plan, `Status: in progress` and the branch.
- Commit those two files: `docs: start step NN`.

## 4. Run the steps

For each step of the plan (or of this PR), in order:

1. Implement it. Follow CLAUDE.md conventions and, for `web/`, read the
   relevant guide in `web/node_modules/next/dist/docs/` first.
2. Write the tests the plan's "Tests" section lists for this step.
3. Run the API and web checks from CLAUDE.md for the parts the step touched.
   If `supabase/` changed, reset the local database (`npm run db:reset`) and
   run the database tests. On a failure you can't fix within the step's
   scope, stop and report it.
4. Commit with the step's message from the plan.

Every choice the plan didn't settle (a library version, a name, a behaviour,
a step done differently or skipped) gets an entry in the plan's "Decisions
during execution" (Asked / Answered / Applied as), committed with the step
it belongs to. If the choice changes what the user sees or the scope, ask
first.

## 5. Finish

- **Last PR of the plan** (or the only one): follow
  `.claude/skills/close-step/SKILL.md` steps 1–6 (it can't be invoked as a
  skill from here). Stop before its step 7.
- **Any PR:** before pushing, stop and show the user:
  - the commits (`git log --oneline main..HEAD`) and the checks' result;
  - the entries added to "Decisions during execution";
  - what the plan's "Verification" says to do before merging.

Then wait. Once the user says go: push and open the PR as in close-step
step 7 (template filled into a file, `--body-file`), and report the link.
