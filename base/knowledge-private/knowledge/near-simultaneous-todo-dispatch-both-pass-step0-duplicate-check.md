---
title: Near-simultaneous TODO dispatch — two sessions can both pass Step 0's "no open PR exists" check and build competing full implementations
source: task 869efnhaz (jengo-agi, "Assign tasks to Jengo's own ClickUp user while an agent session is running")
type: pattern
date_integrated: 2026-08-08
tags: [orchestration, duplicate-dispatch, clickup, agentcoordinator, worktree-hygiene, race-condition]
relevance_to_jengo: extends the existing fresh-concurrent-dispatch family of short-circuits to a tighter race window than any of them currently cover
---

# Near-simultaneous TODO dispatch race

## Core Claim

Two orchestration sessions were dispatched to the exact same ClickUp TODO task
(869efnhaz) essentially simultaneously — worktrees created and PRs opened 14 seconds
apart (PR #64, PR #65 on <github-org>/jengo-agi). Both sessions' Step-0 "check for an
existing open PR" search (`gh pr list --search <taskId>`, comment scan, topic-keyword
search) legitimately returned empty for both, because *neither PR existed yet* at the
moment either session ran that check — the race window is the entire implementation
phase, not just the instant of dispatch.

This is a different, tighter case than the existing
[[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] pattern, which covers a
*second* session dispatched *minutes after* a *first* session already finished — there,
the first session's PR/comment already exists by the time the second session's Step 0
runs, so Step 0 itself catches it. Here, both sessions are genuinely mid-flight at once;
Step 0 cannot catch a PR that doesn't exist yet.

Ironically, this happened on the exact task implementing a fix for double-dispatch (the
self-assignment lock) — the fix that would have prevented this race didn't exist yet in
the deployed orchestrator when the race occurred.

## Detection

Neither PR's author noticed the race from Step 0. It surfaced as a side effect: one
session, while live-testing its own ClickUp assign/unassign calls against the task itself
(as evidence for the verification gate), re-fetched the task and found its status had
already flipped to `review` with a comment neither session had posted — the other
session had finished first. Without that incidental re-fetch, the first session could
plausibly have run all the way to `gh pr ready` / moving status to review a second time,
producing two competing open PRs on the same task with no signal to either session that
the other existed.

## Resolution Applied

1. Fetched the sibling PR's full diff and independently verified it (build, plus a
   standalone scratch-harness logic check mirroring the filtering rules) rather than
   trusting its self-reported "build clean" claim.
2. Found it functionally equivalent to the session's own independent implementation (same
   design: fail-open self-assign/unassign around the session lifecycle, dispatch filter
   distinguishes human vs. self assignees, loop-tracking reconcile excludes self) — no
   real defect.
3. Closed the session's own duplicate PR (`gh pr close --delete-branch`) referencing the
   sibling, rather than trying to merge or reconcile two branches touching the same three
   files.
4. Added one substantive finding the sibling PR's own "Rollout note" didn't cover — see
   [[clickup-self-identity-is-owners-personal-account-not-a-bot-seat]] — as a GitHub PR
   review comment on the surviving PR, not a ClickUp comment (ClickUp state was already
   correct; a second comment there would be pure noise).
5. Left the ClickUp task's status/comment untouched — the sibling session's `review`
   status change and comment already covered it correctly.

## Implications for Jengo

Added a **PRE-FINALIZE DUPLICATE-DISPATCH RE-CHECK** clause to `AgentCoordinator.cs`'s
`BuildTodoTaskPrompt`, right before the `gh pr ready` step: re-run the open-PR search one
more time immediately before finalizing, not only at Step 0. This closes the specific gap
this task hit — Step 0 alone cannot see a sibling PR that doesn't exist yet at the moment
it runs. Committed directly to `develop` (2def0f0), matching this repo's existing
convention for agent-prompt self-improvement commits.

## Connections to Existing Knowledge

- [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] — the related but distinct
  minutes-apart race; that one is caught by Step 0 itself, this one needs a second check.
- [[clickup-self-identity-is-owners-personal-account-not-a-bot-seat]] — the substantive
  finding surfaced while reconciling this race.

## Actionable Takeaways

- A clean Step-0 result ("no open PR, no comments") is only a point-in-time fact. For
  tasks that are fast to implement (well-specified, narrow scope), the entire
  implementation window is a live race window, not just the dispatch instant.
- Before finalizing (marking a PR ready, moving a task to review), a cheap re-check for a
  sibling PR is worth the one extra `gh pr list` call — the cost of missing this is a
  fully-built, fully-tested duplicate implementation thrown away.
- When two independently-built implementations of the same task are functionally
  equivalent, prefer closing one over trying to merge them — diffing and reconciling two
  branches that both touch the same files is more work and more risk than picking one.
