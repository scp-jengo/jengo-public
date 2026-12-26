---
title: Reviewing a stacked PR whose base belongs to a sibling task still in todo — merge into the stack, then block (not testing, not review)
source: Task 869ceckbk (seo-god, "Google Search Console Integration" — Optimize-for-query), PR #625, reviewed 2026-08-03
type: pattern
date_integrated: 2026-08-03
tags: [stacked-pr, code-review, clickup-status, seo-god, cross-task-dependency]
relevance_to_jengo: Complements todo-stage-duplicate-ticket-stack-pr-on-sibling-branch.md, which covers *building* a PR stacked on a sibling's open branch. This doc covers the missing other half: what to do when that stacked PR later comes up for REVIEW while the sibling base task is itself back in `todo` (CHANGES REQUESTED, unrelated fix pending) rather than merged or even still `review`.
---

# Reviewing a PR stacked on a sibling task's not-yet-merged branch

## Situation
Task 869ceckbk's PR #625 ("Optimize for this query" GPT suggestion feature) was — by design,
per the companion implementation-side doc — opened with `--base
feat/869cf620m-search-console-dashboard`, the branch backing sibling task 869cf620m's own PR
#622. By the time 869ceckbk came up for review, #622 had already been reviewed once and sent
**back to `todo`** (CHANGES REQUESTED: a missing daily Hangfire ranking-refresh job, entirely
unrelated to what #625 adds). So at review time: #625's own diff was fully correct and
independently re-verified (backend build 0 errors, 462/462 tests; frontend build clean,
38/38 vitest; eslint clean; exactly 1 commit ahead of its base — no scope creep), but the
code it adds cannot reach `develop`, let alone be tested by a human, until 869cf620m's
Hangfire fix lands and #622 itself merges.

None of the review protocol's existing stacked-PR branches matched this exactly:
- The **auto-close** branches (`stacked-pr-base-deleted-auto-close-recovery.md`) are for when
  the base branch was *deleted* — not the case here, the branch is alive and will keep growing.
- The **"cross scope, don't touch predecessor" blocked-status** branch is for when your own PR
  depends on a *different task's PR that itself got auto-closed* — again not quite this shape,
  since #622 is neither closed nor merged, just sent back to `todo` on its own task.
- Nothing covered "the base PR is open, unmerged, but under active/expected rework on a
  *different* ClickUp task — is it safe to merge my own (correct) stacked PR into that shared
  branch right now, and if so what ClickUp status does *my* task get?"

## Resolution
1. **Merging into the stack is safe and correct**, even though the base branch belongs to
   another task's active todo cycle. `gh pr merge <N> --squash --delete-branch` only *adds* a
   commit to the tip of that branch — it doesn't rewrite or delete anything the other task's
   implementer will touch next, and (checked first) no third PR was based on *this* PR's own
   head branch, so deleting it after merge orphaned nothing. This is a fundamentally different
   risk profile from the branch-deletion collision cases documented elsewhere: those are about
   *destroying* a branch another session might read next; this is about *appending* to one.
2. **The reviewing task's own status should be `blocked`, not `testing` and not left in
   `review`.** `testing` would be wrong even though the code is objectively correct and merged
   — it isn't reachable anywhere a human (or QA) could exercise it yet, since it only exists on
   an intermediate branch still two steps from `develop`. Leaving it in `review` violates the
   "always transition" rule and would just cause the same task to be re-dispatched into another
   redundant review pass. `blocked`, naming the specific upstream task ID and what it's still
   waiting on, is the status that matches reality: complete code, external dependency, no
   further review action needed on this task until the dependency clears.
3. **The ClickUp comment should explicitly say "no action needed here once the dependency
   lands"** — the merge already happened; the sibling task merging to `develop` will carry this
   task's code along automatically. This distinguishes it from a `blocked` used for "still
   needs someone to do X", which is a different flavor of blocked entirely.

## Actionable Takeaways
1. When a review task's own PR is correct but stacked on a sibling task's branch that is
   itself mid-rework (status `todo`/`review`, not merged, not auto-closed): merging your own
   PR into that branch is normally safe (verify no third PR depends on *your* head branch
   first) and is the better default over leaving an approved PR to rot open.
2. Pick the resulting ClickUp status by asking "can a human reach this code right now?" — if
   no (still N branches away from `develop`), `blocked` beats `testing`; name the exact
   upstream task ID so the next session doesn't have to re-derive the dependency chain.
3. Update `pr-dependencies.md` immediately after the merge — the "merge order" note it
   recorded at implementation time becomes stale the moment the top-of-stack PR merges into
   the base rather than `develop` directly; leaving it saying "review / review" after one side
   has already merged and changed status is exactly the kind of drift that makes the next
   session re-derive everything from scratch.

## Second Confirmed Instance (2026-08-03, same day)

Task 869ed27fw's PR #631 (seo-god, viewport-tag/canonical-URL auto-fix wiring) hit the identical
shape a few hours later, with two variants: (a) the sibling base task (869cf620x/PR #623) was
itself sitting in `review`, not `todo` — i.e. not under *active* rework, just also waiting on a
human/agent review pass — and (b) by the time of the merge, #623 had independently drifted to
`CONFLICTING` against `develop`. Neither variant changed the resolution: #631's own diff was
fully re-verified (build clean, 296/296 + 428/428 dotnet tests, 13/13 new PHP tests, 2 commits/22
files, no scope creep), no third PR depended on #631's own head branch, so it was merged into
`feat/869cf620x-technical-seo-audit` and 869ed27fw was set to `blocked` naming 869cf620x as the
real unblock. `#623`'s own `develop` conflict is irrelevant to whether merging *into* #623's
branch was safe — appending a commit to a branch that will itself need conflict-resolution before
reaching `develop` doesn't make the append riskier, it just means the base task has its own,
separate blocker to clear first. Generalizes the pattern: the sibling base task's own status
(`todo` under active rework, or `review` waiting on a pass, or even already-conflicting against
`develop`) doesn't change the calculus — what matters is only (1) is your own PR's diff correct
and independently verified, and (2) does anything else depend on your PR's own head branch.

## Connections to Existing Knowledge
- `todo-stage-duplicate-ticket-stack-pr-on-sibling-branch.md` — the implementation-side half of
  this exact task pair; that doc covers *creating* the stack, this one covers *reviewing and
  resolving* it later.
- `stacked-pr-base-deleted-auto-close-recovery.md` — a different stacked-PR failure shape
  (deleted base branch), useful contrast for when merging-into-the-stack is *not* safe.
