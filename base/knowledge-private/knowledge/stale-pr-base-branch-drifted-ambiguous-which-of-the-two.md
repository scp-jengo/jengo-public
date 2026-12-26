---
title: "Which of the two can be merged" means main-vs-develop, and a weeks-stale PR needs a real merge, not just retarget
source: JengoWork task 464 (taskmanager, opaque board/task PublicIds), PR #3
type: ops pattern
date_integrated: 2026-09-01
tags: [orchestration, git, github, pr-base, merge-conflict, taskmanager, ambiguous-instruction]
relevance_to_jengo: A PR left open for weeks on a fast-moving repo can have a base branch that both mismatches the current convention AND has drifted so far that retargeting alone doesn't make it mergeable — the fix is a real multi-file conflict resolution, not just `gh pr edit --base`. A terse human ClickUp comment referencing "two" options with no further detail is worth checking against the PR's own base-branch situation before assuming it means two competing PRs.
---

# "Which of the two can be merged" meant main vs develop, not two competing PRs

## Core Claim

When a human posts a short, ambiguous instruction on a stuck task ("check which
of the two can be merged and handle it"), don't assume it means two competing
PRs/implementations without checking first — `gh pr list --search <taskId>`
returning exactly one PR is strong evidence "the two" refers to something else
observable on that PR, most plausibly its two candidate base branches (`main`
vs `develop`) if the repo has both and the PR's own `baseRefName` doesn't match
the current convention. Confirm by comparing `gh repo view --json
defaultBranchRef` and the base branches of the repo's most recent merged PRs
against the stuck PR's own base.

Separately: `pr-base-mismatch-retarget-before-merge.md` covers the case where
retargeting a PR's base is enough on its own (the branches hadn't diverged
much). That does NOT generalize to a PR that has sat open for weeks on an
actively-developed repo — `git rev-list --left-right --count HEAD...origin/<new-base>`
can show dozens of commits of drift, and `gh pr edit --base` alone will still
leave `mergeable: CONFLICTING`. That case needs an actual `git merge
origin/<new-base> --no-edit` (never rebase) with real conflict resolution,
file by file, before the retarget makes the PR clean.

## Observed Case

- Task 464 (taskmanager, "Replace sequential board/task IDs with opaque
  PublicIds"): PR #3 opened 2026-08-18 against `main`, then blocked for
  ~3 weeks by an unrelated JengoWork evidence-gate auto-attach bug (fixed by
  jengo-agi PR #90, merged 2026-08-18 — the fix landed the same day the block
  started, but nothing re-visited the task until now).
- Only comment from a human on the task: *"can you check which of the two can
  be merged and handle it so that everything is correct."* No further detail,
  no second PR mentioned anywhere.
- `gh pr list --repo <github-org>/taskmanager --state all --search 464/opaque/PublicId`
  all returned exactly one PR (#3) — ruled out a competing-implementation
  duplicate (the usual reading of "two" in this codebase's other prompts).
- `gh repo view --json defaultBranchRef` → `develop`. The repo's PR history
  showed a clear split: PRs before ~2026-08-28 mostly based `main` directly;
  PRs after that date base `develop`, with periodic "release: develop → main"
  PRs. PR #3 (from 2026-08-18) was firmly in the old-convention camp.
- `git rev-list --left-right --count HEAD...origin/develop` on the PR's
  branch: 2 ahead, **42 behind**. `gh pr view 3 --json mergeable` was
  `CONFLICTING`/`DIRTY`.
- Conclusion: "the two" = main vs develop as the merge target. Retargeting
  alone (`gh pr edit 3 --base develop`) would still have left it CONFLICTING;
  the actual fix required `git merge origin/develop --no-edit` and resolving
  9 real file conflicts (entity model, 2 controllers, Program.cs's self-heal
  block, 4 frontend files, 2 test files) by keeping both sides' fields/logic
  in every case — none of the conflicts were a case of one side being simply
  wrong; every one was two independently-shipped features touching the same
  lines (e.g. `BoardDto` needed both the new `PublicId` field and a shipped
  `IsActive` field).

## Mechanism

A PR opened early against a project's default branch (or an older snapshot
of it) looks completely normal in isolation — CI-less repos like this one
show no red X to alert a human, `gh pr view` shows OPEN with no obvious
error banner unless someone actually reads `mergeable`/`mergeStateStatus`,
which GitHub itself only recomputes on demand. Meanwhile every other
feature branch in the same window quietly switches convention (main →
develop) as the team's process matures. The PR silently drifts from
"slightly behind" to "42 commits behind, 9-file conflict" with nothing
external announcing the transition — the only visible signal is the human
noticing, weeks later, that it still hasn't merged.

## Actionable Takeaways

1. When a ClickUp comment references "the two" (or similarly vague binary
   language) with no named second PR/task anywhere in reach, check whether
   the stuck PR itself has two plausible interpretations before escalating
   back to the human for clarification: (a) two candidate base branches if
   the repo has both `main` and `develop` and the PR's base doesn't match the
   current convention, (b) two competing PRs/worktrees for the same task
   (the far more common meaning elsewhere in this harness's prompts — check
   this first via `gh pr list --search`, since it's cheaper to rule out).
2. Before assuming a mismatched base can be fixed with a bare `gh pr edit
   --base`, always check drift: `git rev-list --left-right --count
   HEAD...origin/<new-base>`. Double digits behind is a strong signal a real
   merge with conflict resolution is coming, not a clean retarget.
3. When resolving conflicts caused by two independently-developed features
   touching the same lines (not a stale-vs-fresh situation), default to
   keeping BOTH sides' fields/logic unless one is a strict functional subset
   of the other — this was correct in all 9 conflicts here (DTOs gained
   fields from both branches, self-heal blocks are independent and both
   run, prop-drilled React component signatures took the union of both
   sides' new props). Build + the full test suite immediately after is the
   only real check that a "keep both" resolution didn't silently break one
   side's logic.
4. Re-verify `mergeable`/`mergeStateStatus` after the retarget+merge+push —
   `gh pr view` returns `UNKNOWN` for several seconds while GitHub
   recomputes; poll 3-4x ~4s apart before trusting CLEAN/CONFLICTING.

## Connections to Existing Knowledge

- `pr-base-mismatch-retarget-before-merge.md` — the simple case (retarget
  alone suffices); this doc is the escalation when drift has gone past that.
- `stacked-pr-predecessor-merges-mid-session-retarget-to-develop.md` — a
  related but distinct trigger (a sibling PR merging mid-session forces a
  retarget); this case's trigger was pure time-drift on an abandoned PR, not
  a concurrent sibling merge.
