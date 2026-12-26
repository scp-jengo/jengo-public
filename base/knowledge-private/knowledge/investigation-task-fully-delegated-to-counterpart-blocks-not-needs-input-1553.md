---
title: A fully-delegated investigation task routes to blocked, not needs input, once the human has already confirmed the split
source: JengoWork task 1553 (Jengo AGI board) + counterpart task 1581 (Password Manager board)
type: pattern
date_integrated: 2026-09-05
tags: [jengowork, orchestration-prompt, cross-board, needs-input, blocked, task-triage]
relevance_to_jengo: prevents a confirmed-but-unactuated split from looping a TODO task forever, and clarifies when "needs input" is the wrong terminal status even though a prior comment already used it
---

# A fully-delegated investigation task routes to blocked, not needs input

## Core Claims

1. When a TODO task's investigation concludes the entire scope belongs to a DIFFERENT repo/board
   ("jengo-agi contains zero connect/publish approval-window code"), and a counterpart task is
   created there with the full scope, and the human explicitly confirms the split ("yes thats
   good") — the ORIGINATING task's own remaining state is not "needs input" anymore. The input
   was already given. What remains is a genuine cross-board dependency: the originating task can't
   be closed out (Definition of Done still unmet) until the counterpart ships.
2. The correct status at that point is `blocked` (pointing at the counterpart task ID), using the
   same logic as the UPSTREAM-DEPENDENCY SHORT-CIRCUIT for a formal `dependencies` array entry —
   even though a cross-board "counterpart task" link is a PROSE relationship, not a formal ClickUp
   dependency edge, and even though the counterpart lives on an entirely different board/list.id.
3. The loop this pattern breaks: a prior session's comment said "This task stays in needs input
   for your confirmation of that split" — but that confirmation had ALREADY landed one comment
   earlier ("yes thats good"). The status-change intent was never actuated (task stayed at
   `todo`), so the orchestrator kept re-queueing it as fresh TODO work with two "needs input"
   recommendations already sitting unexecuted in the comment thread.

## Architecture / Mechanism

Detection sequence used this session:
1. Step 0 comment fetch on 1553 surfaced 3 comments: an investigation with file:line evidence
   that the cap lives in `owner/passwordmanager` (`CredentialApprovalService.cs`), not
   jengo-agi; the owner's one-line confirmation; and a follow-up noting counterpart task 1581 was
   created on the Password Manager board (list 12).
2. Live GET on 1553 showed status still `todo` — the confirmed split was never actuated as a
   status change.
3. Fetched the counterpart (1581) directly: `todo`, unassigned, zero comments — the real
   implementation has not started.
4. Recognized this as a variant of the existing UPSTREAM-DEPENDENCY SHORT-CIRCUIT, but with the
   human-confirmation step already satisfied — so `blocked` was correct immediately, not another
   round of `needs input`.

## Implications for Jengo

- Don't pattern-match "a prior comment already recommended needs input" straight into
  NEEDS-INPUT LOOP SHORT-CIRCUIT territory without reading what that comment was actually asking
  for. If the very next comment in the thread already supplies the answer, the open question is
  resolved and `needs input` would just re-ask a question that's already been answered — `blocked`
  (on the now-tracked counterpart) is the terminal status that actually matches reality.
- Cross-board delegation ("counterpart task on board X carries the full scope") is functionally an
  UPSTREAM-DEPENDENCY even without a formal ClickUp `dependencies` array entry linking the two IDs.
  Always resolve the counterpart's live status directly (`GET /task/<id>`) rather than trusting an
  old comment's description of it — it may have shipped since, in which case route by what the
  counterpart's own merge delivered instead (same "what remains" discriminator as the
  PR-ALREADY-MERGED SHORT-CIRCUIT).

## Connections to Existing Knowledge

- Sibling to [[companion-cross-board-task-vs-duplicate-ticket-1322-1324]] — that case is two tasks
  BOTH requiring independent real work in different repos (a true companion pair). This case is
  the opposite: ALL the work moved to one side; the originating task has zero remaining code
  surface of its own.
- Extends the existing UPSTREAM-DEPENDENCY SHORT-CIRCUIT and PROSE-DECLARED PREDECESSOR sections
  of the TODO-dispatch prompt to the case where the "predecessor" is actually a same-day sibling
  created BY this same investigation, not a pre-existing task.

## Actionable Takeaways

- When an investigation task's own comment thread shows (a) a file:line-evidenced conclusion that
  the fix lives entirely elsewhere, (b) a human confirmation of the resulting split, and (c) a
  counterpart task already created — check the counterpart's LIVE status before choosing between
  `needs input` and `blocked`. If the human already confirmed and the counterpart is unshipped,
  it's `blocked`, not another `needs input` round.
- Always actuate the status change in the same session that concludes it's needed — a comment
  saying "stays in needs input" without the matching `PUT status` is exactly the gap that lets
  the orchestrator re-queue a fully-diagnosed task as brand-new work indefinitely.
