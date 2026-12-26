---
title: Verifying a Migration-Chain Fix End-to-End When Its Own Predecessor Fix Is Still an Unmerged PR
source: task 869em0ngv, a client Insights (a client-platform), 2026-08-19
type: pattern
date_integrated: 2026-08-19
tags: [ef-core, migrations, sqlite, dotnet, a client-platform, migration-chain-repair, worktree, testing, pr-dependencies]
relevance_to_jengo: reusable technique for any multi-task repair series (see pr-dependencies.md conventions) where task N's own verification requires task N-1's fix to be present, but N must not actually be MADE to depend on N-1's still-open PR
---

# Verifying a Migration-Chain Fix End-to-End When Its Own Predecessor Fix Is Still an Unmerged PR

## Core Claims

1. In a multi-task repair series where each task fixes the *next* break discovered by re-running a long, ordered pipeline (here: a client-platform's 55-file EF Core migration chain, series 869ektjwn -> 869ekzn2n -> 869em0ngv), the task's own "how to test" instructions ("full chain completes end to end") can only be satisfied on `develop` once ALL prior fixes in the series are merged — but the repo's own PR-dependency convention (`pr-dependencies.md`) says NOT to stack a new PR on an unmerged sibling unless there's a real code dependency, precisely so each PR stays independently mergeable regardless of the sibling's review outcome.
2. These two things are not actually in conflict: the PR should be based on `develop` (no real dependency — different tables/columns entirely), but *testing* can still validate the fix will work once the sibling lands, by temporarily merging the sibling's branch into a disposable worktree used ONLY for that one test run.
3. A git worktree sharing the same branch name as another live worktree cannot be created (`fatal: '<branch>' is already used by worktree at ...`) — the throwaway test worktree needs its own scratch branch name (e.g. `tmp/<taskId>-combo-test`), not the task's real feature branch.
4. `git worktree add -b <scratch-branch> <path> <real-feature-branch>` clones the branch's CURRENT COMMIT state, not its working tree — any uncommitted edits in the original worktree do NOT appear in the new one. If the fix under test hasn't been committed yet, either commit it first or copy the specific new/changed files into the throwaway worktree directly (fine for a disposable test copy that will never be pushed).

## Key Concepts

- **Combo worktree**: a temporary, never-pushed git worktree created purely to `git merge` two independent branches together (the task's own fix branch + the unmerged predecessor's branch) so their combined effect can be exercised by a real command (`dotnet ef database update`) before either PR merges. Deleted (`git worktree remove --force` + `git branch -D`) immediately after the test run.
- **Fast-forward merge as a health signal**: if the predecessor branch merges into the combo worktree as a clean fast-forward (no conflict, no `--no-edit` prompt needed), that's independent confirmation the two PRs don't touch overlapping files — useful corroboration alongside `gh pr view <predecessor> --json mergeable`.
- **Testing reveals the NEXT break, not just confirms the CURRENT fix**: running the full chain with both fixes applied doesn't just prove "no such table: X" is gone — it's the only way to discover where the chain fails next, since nothing about the codebase declares the full list of drift points up front (see the parent doc, `ef-core-migrations-no-live-connection-in-up-method.md`, for why: `EnsureCreated()` + inline self-heal means the live schema silently diverged from the tracked migration history in multiple, independent, previously-undiscovered places).

## Architecture / Mechanism

```
Real feature worktree (fix/<taskId>-...)     Throwaway combo worktree (tmp/<taskId>-combo-test)
  base: origin/develop                          base: SAME commit as feature worktree's HEAD
  + this task's own migration fix (committed)    + this task's fix (copied in, uncommitted is fine)
                                                  + git merge origin/<predecessor-branch> --no-edit
                                                     (fast-forward if no file overlap)
  -> PR opened against develop, unaffected       -> dotnet ef database update against a fresh empty DB
     by whatever happens in the combo test           -> confirms fix works once predecessor lands
                                                       -> surfaces the NEXT break in the chain, if any
                                                  -> deleted after the test run, nothing pushed
```

## Implications for Jengo

- Don't let "I can't fully verify this without an unmerged sibling PR" become an excuse to skip the VERIFICATION GATE or to stack the PR on the sibling unnecessarily. A disposable combo worktree gets full end-to-end evidence without coupling the two PRs' merge order or review outcomes.
- This generalizes beyond EF migrations to any repair series with a real "does the whole pipeline complete" acceptance test whose full execution needs multiple independent, still-in-flight fixes present at once — apply the same disposable-combo-worktree pattern rather than either (a) waiting for the sibling to merge before starting this task's own verification, or (b) reporting unverified completion.

## Connections to Existing Knowledge

- `jengo-knowledge-private/knowledge/ef-core-migrations-no-live-connection-in-up-method.md` (869ekzn2n / 869em0ngv) — the specific migration-chain repair series this technique was used on; that doc's "Update 2026-08-19" section cites this one back.
- `jengo-knowledge-private/knowledge/a client-platform-ef-migration-chain-broken-verify-via-scoped-script.md` (869ekcbwf) — covers verifying a single migration's SQL in isolation; this doc covers verifying the FULL chain when a needed predecessor fix isn't on `develop` yet.
- `jengo-registry-machine/pr-dependencies.md` — general convention this technique serves: keep genuinely-independent PRs based on `develop` rather than stacking them, even when their *testing* has a temporal dependency.

## Actionable Takeaways

- When a task's own DoD requires "the full pipeline/chain completes end to end" and part of that pipeline was already fixed by a sibling task whose PR is still open: base your branch on `develop` (not the sibling's branch) unless there's a genuine file/code-level conflict, then verify with a throwaway `git worktree add -b tmp/<scratch> <path> <your-branch>` + `git merge origin/<sibling-branch> --no-edit` combo, run the real acceptance command there, then delete the combo worktree/branch. Never push or open a PR from the combo worktree itself.
- Remember the combo worktree only has your OWN branch's *committed* state — commit your fix (or copy the changed files in) before merging the sibling branch into it, or the test will silently run against your fix's absence.

## Update 2026-08-19 (task 869em0z3d) — confirmed near-miss

The very next task in this same series (869em0z3d, PR #1134) initially got this wrong despite
this doc already existing: the implementing session reasoned "the chain literally can't reach
`AddSystemSettings` without #1132's fix, so this feels like a real dependency" and created its
`fix/869em0z3d-...` branch/worktree directly from `origin/fix/869em0ngv-...` (the still-open
predecessor's branch) instead of `origin/develop` — opening PR #1134 stacked on #1132. This
worked functionally (the combined diff was correct, tests passed) but violated the registry's
explicit "do NOT stack on an unmerged sibling in this series" rule (`pr-dependencies.md`), and
was only caught by reading this doc and the registry entry during the **end-of-session**
mandatory knowledge-integration search — not before implementing. By that point #1132 had
merged mid-session, so the stacked PR's diff had ballooned to show #1132's full ~3700-line
changeset riding along with the actual 3-file fix.

**Root cause of the near-miss:** "does the chain *reach* the break" (a runtime/testing
question) and "does the code *depend on* the sibling's files" (a git/PR-structure question) are
different axes, and it's easy to conflate them under time pressure — this doc's whole point is
that they're independent, but that's easy to forget mid-task if you haven't actually re-read it.

**Fix, cheap and fully recoverable:** `git reset --hard origin/develop` on the feature branch,
`git cherry-pick <own-commit-sha>` (picks up merge conflicts only in files touched by both sides,
e.g. a shared `AGENT_PROGRESS.md` log — trivial to resolve, just keep both entries), force-push,
`gh pr edit --base develop`. No work was lost; only the branch's base commit and the PR's diff
view needed correcting.

**Process takeaway (elevated into the registry's own merge-notes now):** for any task whose
description explicitly names a repair/fix *series* (shared root cause, sequential predecessor
tasks), check `pr-dependencies.md` for an existing registry entry for that series — and read any
knowledge doc it links — **before** deciding branch/worktree strategy at the start of
implementation, not only during the mandatory end-of-session integration search. The registry
entry for this series already stated the rule in plain language before this task even started.
