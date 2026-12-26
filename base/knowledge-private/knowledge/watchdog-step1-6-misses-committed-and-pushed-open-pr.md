---
name: watchdog-step1-6-misses-committed-and-pushed-open-pr
description: Watchdog STEP 1.6 only checks worktree uncommitted diff; misses a complete, already-pushed, open PR sitting unreviewed and unreported to ClickUp
metadata:
  type: project
---

## What happened

Task 869ea1dek (a client Insights, "Fix Manager Timeline mobile layout" v3) was flagged by the
loop-guard after 3 dispatches, all landing on status `todo`. Watchdog investigation found:

- `git worktree list` showed a worktree for the task (`fix/869ea1dek-timeline-mobile-layout-v3`)
  with a **clean working tree** — `git status --short` returned nothing.
- `gh pr list --search "869ea1dek" --state open` found PR #726, opened ~2 hours before this
  watchdog session ran, with a thorough description addressing all 5 v2/v3 acceptance-criteria
  items, a self-authored `AGENT_PROGRESS.md` entry documenting a real bug the implementer found
  and fixed in its own diff before pushing, and `mergeStateStatus: CLEAN` / `mergeable: MERGEABLE`.
- Zero ClickUp comments existed announcing the PR. Zero reviewer verdicts existed. Status had
  never left `todo`.

The implementing session did real, complete, well-verified work — committed it, pushed it, opened
a PR with a strong description — and then died (crash/timeout/token-limit) before its own
follow-up: posting the "PR opened" ClickUp comment and moving status to `review`. From ClickUp's
side this was indistinguishable from "nobody has attempted this task at all," so it kept
re-queuing at `todo` and burning fresh dispatches that would have re-implemented from scratch —
except that this watchdog session's `gh pr list` check happened to catch it first.

## The gap

STEP 1.6 in the watchdog prompt (`AgentCoordinator.cs::BuildWatchdogPrompt`) instructs checking
`worktrees.pool.md` / `git worktree list` for an existing worktree and inspecting it for
**uncommitted** changes. That check alone is insufficient: a worktree with a clean `git status`
gives zero signal about whether a complete PR already exists on the pushed branch. STEP 2.E
("Merged PR / stale ClickUp status") only looks for **merged** PRs. Nothing in the pre-STEP-2
checklist says "always list PRs for this task ID regardless of worktree state" — so an agent
that trusts a clean `git status --short` and moves straight to STEP 2/3/4 will miss an open,
unreviewed, ready-to-merge PR entirely and either re-implement duplicate work or misdiagnose the
loop as a "codebase bug" / "ambiguous description" problem.

## The fix

`gh pr list --repo <owner>/<repo> --search "<taskId>" --state all --json number,state,...` must
run as a mandatory, unconditional check before diagnosing a `todo`-stuck task from scratch —
independent of whether the worktree has uncommitted changes. A clean worktree is not evidence
that nothing was built; it's equally consistent with "everything was already committed and
pushed." See [[watchdog-live-concurrent-session-detection-before-worktree-edit]] for the sibling
case (worktree mid-edit, not yet committed) — this is the complementary case one step further
down the pipeline (already committed+pushed, not yet reported).

## Reuse

Any watchdog session on a `todo`-stuck task: run the PR search first, unconditionally, before
trusting `git status --short` on the worktree as "nothing happened here." If an open PR exists
and its diff/description looks complete: verify independently (build, tests, and for UI tasks a
real browser check against the actual mobile/target viewport with mocked API routes — see the
`localStorage` synthetic-JWT pattern used to pass this app's client-side auth gate, and note dev
servers on this shared box may auto-bump ports when 3000 is already taken by a concurrent
session's process — check the actual `npm run dev` log output, don't assume the default port).
If it holds up, merge it yourself and reconcile ClickUp — don't wait for a "review" dispatch that
the loop-threshold may never let happen, and don't re-implement from zero.
