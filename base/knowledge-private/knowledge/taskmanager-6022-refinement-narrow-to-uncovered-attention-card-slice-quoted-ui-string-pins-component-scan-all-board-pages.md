# Task 6022 (board 3): refinement of a meeting ticket whose siblings already cover most of it - narrow to the uncovered slice, read PR bodies + diffs

**Date:** 2026-10-20 (refinement handler run 187, dispatched under the TODO template)

## What happened

6022 ("Approve/reject buttons: make clearly visible on tasks needing approval", meeting A8NAKO) had been triaged as a probable duplicate of 5996 and answered with a `What I need from you` question nobody answered. The refinement pass settled it without a human: it read the open PRs of the siblings and found one real gap.

- PR #571 (5996): Approve/Reject in the task-detail header for input lanes.
- PR #550 (6023): which lane the header Approve/Reject send the task to (by lane role).
- PR #599 (6032, a team member: "not a duplicate"): green/red/size/pending on every surface.
- Gap none of them touches: on the Needs Human Attention screen the `approval` and `decision` card kinds still render one `Decide` button (HumanAttentionView.tsx `cardButtons()`); hold/quote/obsolete/acceptance cards already have action buttons.

Result: 6022 became "Approve + Reject on those two card kinds", with a server-side destination (`approveLaneId`/`rejectLaneId` on the card DTO, same rule as `laneHeaderTargets` in #550) because the HOME scope has no lane config for foreign boards. Outcome posted as a comment (comment 30978), task not moved, no scores written (5958 gap, see [[jengowork-handler-session-no-correlation-id-cannot-report-outcome-5958]]).

## Three reusable moves

1. **A quoted UI string in a transcript pins the component.** The screenshots are unreadable to the transcript tool, but the owner read the card aloud ("Sign off before this continues - open the task to decide"). Grepping the locale file (`en.ts`) for that fragment gave `calloutApprovalFallback`, i.e. the generic `approval` card with the `Decide` button. Do this before arguing about which screen was meant.
2. **Scan EVERY page of the board before calling something a duplicate.** `GET /api/v2/list/3/task?include_closed=true&page=N` returns 100 tasks per page (640 over pages 0-6). Page 0 alone missed 6032, the sibling with a team member's explicit "keep this task" and the PR that shaped the scope. Loop pages until empty.
3. **Read the sibling PR BODIES, not only titles.** #599's body says it styles "task-detail header, attention cards, approvals views" - so colours are not this task's job - while its diff (3 lines of AGENT_PROGRESS.md) proves nothing was built yet. Body for intent, `git diff --stat origin/develop...origin/pr-N` (after `git fetch origin +refs/pull/N/head:refs/remotes/origin/pr-N`) for what exists.

## Small facts

- A description-only PUT on a refinement-backlog task that already has value/effort set did NOT auto-advance it (status stayed `refinement backlog`); the 4-field auto-advance caveat in the dispatch prompt is real in both directions.
- The handler run row (187) stays `dispatched`; `GET /api/items/{id}/handler-runs` still shows no correlation id.
- Effort note went into the description instead of a score write: the server field is why the prior Effort 3 looks low (about 5).

Related: [[feedback-meeting-sourced-ticket-read-transcript-before-scoring-and-correlation-id-is-not-a-handler-run]], [[taskmanager-board3-agent-finish-move-is-execute-ready-not-review-5972]].
