---
name: close-step
description: Close the current ROADMAP step. Runs the checks, compares the work with the step's plan, fills the plan's Learnings, sets the step to "done" and opens or updates the PR. Use when the user runs /close-step or says the step is done.
disable-model-invocation: true
---

# Close the current step

Work through these in order. Stop and ask the user whenever a check fails or
something doesn't match the plan. Never merge and never apply migrations:
those stay with the user.

## 1. Find the step and its plan

- The step is the ROADMAP row marked `in progress` whose work is on the
  current branch.
- Its plan is `docs/plans/NN-<slug>.md`. If it is still named with a date
  (`YYYY-MM-DD-HHMM-...`), rename it to `NN-<slug>.md` and fill its header
  from `docs/plans/_template.md`.
- If there is no plan (plan mode was left with Shift+Tab, so the hook never
  ran), write one now from `docs/plans/_template.md`, based on the commits
  on this branch, and tell the user you did.

## 2. Run the checks

Run the API and web checks from CLAUDE.md for every part this branch
touched (`git diff --stat main...HEAD`). If `supabase/` changed, also reset
the local database and run the database tests. Report any failure and stop.

## 3. Compare the work with the plan

- Map each step in the plan's "Steps" to a commit
  (`git log --oneline main..HEAD`).
- List what was planned but not done, and what was done but not planned.
- Every unplanned choice must have an entry in "Decisions during execution"
  (Asked / Answered / Applied as). Add the missing ones and confirm them
  with the user.

## 4. Promote non-obvious decisions

For each decision someone might later undo thinking it was a mistake, ask the
user whether to record it. If yes, write `docs/decisions/NNN-<slug>.md` from
`docs/decisions/_template.md` and add its one-line entry to the Decisions
index in CLAUDE.md.

## 5. Fill the Learnings

Draft the plan's "Learnings": what surprised us, what to repeat, what to
avoid. Show the draft to the user and apply their edits. Keep it to what a
future step would want to know.

## 6. Update status and commit

The step is `done` in this closing commit, never `in review`: the status
lands on `main` with the merge.

- In the plan: `Status: done` and the branch name.
- In `docs/ROADMAP.md`: set the row to `done` and link the plan.
- Commit only these docs: `docs: close step NN`.

## 7. Open or update the PR

- Push the branch.
- Read `.github/pull_request_template.md` and fill it in (What, the plan path,
  `Closes #N` if an issue exists) into a file. Always pass the body as a
  file, never with `--body`.
- Check for an open PR on this branch:
  `gh pr view --json number,state --jq 'select(.state == "OPEN") | .number'`.
  - None: `gh pr create --title "<conventional title>" --body-file <filled file>`.
  - One exists: update its body instead of creating a new PR, with
    `gh api -X PATCH repos/{owner}/{repo}/pulls/<number> -F body=@<filled file>`.
    Don't use `gh pr edit`: it fails on repos touched by Projects classic.
- Leave the checklist boxes unticked: they are for the user.

## 8. Report

Tell the user, briefly:
- the PR link;
- deviations from the plan, if any;
- what they must do before merging (migrations, env vars), taken from the
  plan's "Verification", or "nothing";
- what to check in production after the deploy.
