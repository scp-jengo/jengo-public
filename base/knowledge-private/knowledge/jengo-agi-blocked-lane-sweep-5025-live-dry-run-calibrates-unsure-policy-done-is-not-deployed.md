---
title: Blocked-lane sweep (task 5025) - a live read-only dry run of the real code settled the "not sure" policy; done is not deployed
source: JengoWork task 5025 (meeting 07-10 procedure), <github-org>/jengo-agi PR #250
type: discovery
date_integrated: 2026-10-07
tags: [jengo-agi, jengowork, blocked-lane, sweep, dry-run, calibration, orchestration]
relevance_to_jengo: Any automation that bulk-mutates task state should be dry-run against live data before the design is frozen; this one changed its default because of what the data looked like.
---

# What shipped

PR #250 (jengo-agi): `BlockedLaneSweepService` sweeps the `blocked` and `feedback` lanes of every enabled JengoWork board every 2 h.
Decisions are pure (`Services/BlockedLaneSweeper.cs`), I/O is a runner behind `IBlockedSweepBoard` (`Services/BlockedLaneSweepService.cs`),
config is `BlockedSweep:*`, docs in `docs/blocked-lane-sweep.md`. Rule: a blocked task whose named predecessor tasks are all done/testing/acceptance
goes back to todo with a `[BLOCKED SWEEP:UNBLOCK preds=..]` comment; a task naming no predecessor ("not sure") gets one comment + one move so the
agent re-verifies it; feedback is comment-only. The tagged comments are also the loop guard.

# What the live dry run taught (the reusable part)

Method: a throwaway xunit test (never committed) built the REAL `JengoWorkMonitor` + REAL runner with `DryRun=true`, wrapped in a board whose
write methods throw, and ran over the 21 enabled boards. Cost: ~20 minutes. It changed three things the unit tests could not have:

1. **The "unsure" default flipped from comment-only to comment + move.** 28 of the blocked tasks name no predecessor (20 are Live Meeting tasks);
   the sampled ones are blocked on an ENVIRONMENT problem (dead <ci-account> PAT), not on a task. A comment in `blocked` is read by nobody - only the
   agent acts, and only on `todo` - so comment-only meant 28 notes nobody sees. the owner's wording ("add a comment ... and move it to to do - Jengo will
   look at it") was the right default. Added `MaxUnsureMovesPerSweep=2` so 20 unsure tasks cannot starve moves that rest on evidence.
2. **`done` does not mean deployed.** Task 3906's predecessor 3726 is `done`, but the real blocker was a human deploy + a placeholder vault key. The
   sweep moves it; the pickup re-check must move it back. The loop guard (same predecessor set never unblocked twice) bounds the cost at one run.
3. **Regex grammar held on real text** (4799 <- 4798, 4971 <- 4966 correct). One soft dependency was missed (4971 also mentions 4968 "for
   notifications" in a comment after a weak trigger) - acceptable because the re-check on pickup weighs it.

# Platform facts confirmed live

- `GET /api/v2/list/{id}/task?statuses[]=blocked` filters server-side (also URL-encoded `%5B%5D`); the bare `status=blocked` form is ignored and returns
  100 tasks of every status. The runner still checks each task's own status against the lane (defence in depth: a `done` task must never be "unblocked").
- A status PUT can answer HTTP 200 with an error body; the runner reads the status back before commenting.
- Moving todo -> review is refused on board 1 ("transition ... not in the allowed transitions"); hop via `busy`, then the comment gate wants a comment
  posted after entering busy. Already documented in [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].

# Session mechanics worth knowing

- Adopted a dead session's worktree (`jengo-agi-wt-5025`, committed checkpoint + large uncommitted diff, newest file 36 min old); build + 61 tests were
  green before any change, so it was shipped, not rebuilt.
- `git push` returned "Internal Server Error" repo-wide for ~15 min (even re-pushing an existing object to a new ref) while REST worked: landed the
  commits through the Git Data API with a tree-equality assertion against the local tree, then `git reset --hard` to the published commit. See
  [[github-push-internal-server-error-land-commit-via-git-data-api-5050]].
- The default `GH_TOKEN` env var was the <ambient-account> account; the <ci-account> token came from `git credential fill` (see [[gh-token-env-var-overrides-gh-auth-switch-per-bash-call]]).

# Resume / follow-up

Merge self-deploys jengo-agi, so the first live sweep needs the owner's go. Knobs: `SchedulerEnabled`, `DryRun`, `UnsureAction` (todo|comment),
`MoveLanes` (add `feedback` to move those too). Not built: a completion-triggered sweep (timer only).
