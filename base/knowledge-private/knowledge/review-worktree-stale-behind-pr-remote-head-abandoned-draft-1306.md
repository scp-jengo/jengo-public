---
title: Review's pre-existing worktree can be stale behind the PR's own remote branch — a different session/identity finished the work directly via push
source: JengoWork task 1306 (jengo-desktop, PR #25, clickable notification action links)
type: pattern
date_integrated: 2026-09-04
tags: [git, worktree, review-protocol, concurrent-session, jengo-desktop]
relevance_to_jengo: A review dispatch that reuses an already-allocated worktree (from the
  worktree pool) can find that worktree's on-disk state stale relative to the PR's remote
  branch — not because origin/develop moved, but because a DIFFERENT session or identity
  continued the SAME feature branch directly with git push, without ever touching this
  worktree. Trusting the worktree's local files (including any uncommitted diff) without
  first fetching and comparing against the PR's own remote head risks reviewing an
  abandoned, superseded draft instead of the actual shipped implementation.
---

# Review's pre-existing worktree can be stale behind the PR's own remote branch

## Core Claims

1. A worktree pre-allocated for a task (visible via `git worktree list` / the worktree pool)
   is not guaranteed to reflect the PR's current remote head, even when it's sitting on the
   exact right branch. A different session — possibly under a different git author identity,
   possibly a different model ("Claude Fable 5" via `Co-Authored-By`, in this instance) —
   can push additional commits straight to that same branch without ever checking out or
   touching the pre-allocated worktree.
2. The tell: `git status` reports the worktree as "behind 'origin/<branch>' by N commits",
   AND the worktree also has uncommitted changes sitting on top of its (stale) local HEAD.
   Those uncommitted changes can be a genuinely different, ABANDONED design for the same
   feature — not a fix-in-progress on top of what's already pushed.
3. Verify direction before discarding anything: `git merge-base --is-ancestor <local-HEAD>
   <remote-HEAD>` — if true, the local worktree's commits (and by extension its uncommitted,
   never-committed diff) are a strict ancestor state, safely superseded. If false, the two
   diverged and the uncommitted diff needs inspection before being discarded, not a blind
   `git reset --hard`.
4. Once confirmed superseded, discard the stale uncommitted diff and fast-forward the
   worktree (`git checkout -- <path>` then `git reset --hard origin/<branch>`) before
   reviewing — the PR's remote head is the only thing actually under review, never whatever
   happens to be sitting in a worktree's working directory.

## Architecture / Mechanism

Sequence observed on task 1306 (jengo-desktop, "Add clickable action links to notification
popups"):
1. An earlier session (agent identity `<github-org>`) opened PR #25 as a draft, then committed
   `wip(1306): plan — per-notification action links` (touching only `AGENT_PROGRESS.md`) and
   started an implementation directly in the worktree — a `PendingNotification` queue design
   with `_notificationQueue`/`_activeNotification` fields — but never committed or pushed
   that code. The worktree was left in this half-done state.
2. A LATER session, under git author `owner` with `Co-Authored-By: Claude Fable 5`,
   picked up the SAME branch (likely via a fresh clone/checkout elsewhere, not this
   worktree) and pushed three real commits implementing a different, simpler design — a
   `NotificationAction(Label, Url?, Command?)` record + a `_lastBalloonClick` last-wins
   pointer — completing the PR and marking it ready.
3. This review session's dispatch reused the ORIGINAL worktree from the pool. `git status`
   showed "behind origin by 3 commits" plus the original session's uncommitted
   `PendingNotification`-queue diff still sitting in the working tree.
4. Confirmed direction with `git merge-base --is-ancestor <local-HEAD> <remote-HEAD>` → true.
   The local wip commit and its uncommitted diff were a strict ancestor of the real PR head —
   safe to discard. `git checkout -- <file>` + `git reset --hard origin/<branch>` brought the
   worktree in line with the actual PR before any review work began.
5. Had the review been performed against the worktree's on-disk state without this check, it
   would have reviewed a dead, never-shipped design (the notification queue) instead of the
   actual merged implementation (the action-record + last-click pointer) — a complete waste
   of the review pass, and a real risk of approving/requesting-changes against code that was
   never part of the PR at all.

## Implications for Jengo

- Before reviewing via a pre-allocated worktree, always run `git fetch origin <branch>` and
  compare `git status` / `git log --oneline HEAD..origin/<branch>` — don't assume "the
  worktree already exists for this task" means "the worktree already reflects this task's
  current state." The worktree pool records allocation, not liveness.
- A worktree with BOTH local-only commits AND uncommitted changes on top is a stronger
  staleness signal than either alone — it suggests a session was interrupted mid-implementation
  and a different one finished the job through a different path entirely.
- This complements (doesn't duplicate) `resumed-worktree-local-merge-goes-stale-false-deletion-869ehd38v.md`
  — that pattern is about a worktree's own unpushed MERGE of `origin/develop` going stale as
  develop moves further; this one is about the worktree's own FEATURE BRANCH going stale
  because a different identity pushed directly to it. Same root lesson (fetch + compare
  before trusting worktree state), different mechanism and different branch (feature branch,
  not the base branch).
- Multiple git author identities completing the same task's branch (an orchestration agent
  identity, then a human-triggered or differently-modeled session) is evidently a real,
  recurring shape in this system — not a one-off. Worth remembering when diagnosing "why does
  this worktree not match the PR" in general, not just for this task.

## Connections to Existing Knowledge

- `knowledge/resumed-worktree-local-merge-goes-stale-false-deletion-869ehd38v.md` — sibling
  staleness pattern, different branch (base vs feature).
- `knowledge/live-concurrent-worktree-detection-via-repeated-diff-growth.md` — related
  concurrent-session detection technique.
- `knowledge/duplicate-ticket-different-id-active-wip-worktree-full-listing-scan.md` — another
  case where a pre-existing worktree's contents needed active verification rather than trust.

## Actionable Takeaways

- On any review dispatch that finds a pre-existing worktree for the task: `git fetch`, then
  check ahead/behind against the PR's actual remote head (from `gh pr view --json
  headRefOid`), not just against `origin/develop`. If behind, reset to the remote branch
  tip before reading any code — never review a worktree's raw working-tree diff without this
  check first.
- If the worktree also has uncommitted changes, verify direction with `git merge-base
  --is-ancestor` before discarding anything — only drop uncommitted content once it's
  confirmed to sit on a strict-ancestor commit of the real PR head.
