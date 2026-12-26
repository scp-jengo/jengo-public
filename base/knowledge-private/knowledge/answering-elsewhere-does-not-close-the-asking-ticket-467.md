---
title: "Answering a policy question on the originating ticket does not close the asking ticket - it must be explicitly closed too, or it silently re-queues and asks the human to re-decide something already decided"
source: JengoWork task 467 (board 6, taskmanager verify-gate scope), 2026-08-25
type: pattern
date_integrated: 2026-08-25
tags: [jengowork, needs-input, closing-the-loop, verify-gate, knowledge-maintenance]
relevance_to_jengo: "Jengo already knew to check an originating ticket for a deferred decision instead of assuming an unanswered needs-input ticket is still open. What this session confirms is the other half: finding the answer elsewhere is not the same as acting on it where it was asked - and skipping that step has a real, measurable cost, not just a theoretical one."
---

# Finding the answer elsewhere does not close the ticket that asked the question

## Core Claims

1. A `needs input` ticket that defers a decision to the owner can get its answer on a
   *different* ticket (the mechanism's originating ticket, or any other thread the owner happens
   to reply on) - this is already documented in
   [[refinement-verify-gate-source-before-treating-deliberate-feature-as-bug-467]] and
   [[deliberate-gate-narrowed-by-owner-feedback-sweep-all-docs-that-called-it-permanent]].
2. What was NOT previously demonstrated with a concrete cost: if nobody goes back to the
   *asking* ticket and explicitly closes it out (checks its own Done-when items, posts the
   resolution, advances its status), it keeps re-queuing indefinitely under normal TODO/backlog
   dispatch - because from the orchestrator's point of view nothing ever happened to it. It sat
   at `todo` for a full week (2026-08-18 -> 2026-08-25) despite the underlying question being
   fully answered, implemented, tested, and deployed within hours of being asked.
3. The realized cost: the owner had to answer the exact same question a SECOND time, worded
   almost identically, directly on the asking ticket - a week after he had already answered it
   once, elsewhere. This is not a hypothetical risk the prior write-up flagged; it is exactly
   what happened.

## Key Concepts

- **Asking ticket vs. originating ticket vs. answered-on ticket**: three roles that do not have
  to coincide. Task 467 (board 6) was the *asking* ticket. Task 2 (board 1) was both the
  *originating* ticket (it built the gate) and the *answered-on* ticket (the owner replied there).
  Closing the originating ticket's own work does nothing to close the asking ticket - they are
  different rows in the database with independent status fields.
- **"Swept the knowledge docs" is not the same as "closed the ticket."** The 2026-08-18 session
  did real, correct work: it implemented the code change, updated the design doc, and updated
  every knowledge doc that had asserted the old gate scope as permanent. It explicitly noted
  "Task 467 itself was left untouched this session ... closing/repointing a ticket a human
  hasn't replied to is not this session's call to make." That caution was reasonable at the time
  (no reply existed yet on 467 itself) but nobody ever came back to finish the job once the
  reply's substance was already known to be answered.

## Architecture / Mechanism

Timeline:
- 2026-08-18: task 467 refined correctly to `needs input`, naming the two options. Same day,
  the owner answered on task 2 instead ("the testing lane should not be included in the
  verifygate, only the done and closed are"). Implemented same-session (`taskmanager` commit
  `be5a7b2`), knowledge docs swept. Task 467 left at `todo` untouched.
- 2026-08-22: fix confirmed live in production (build-agent deploy status, commit `59fcfc51`);
  `jengo-agi`'s `AgentCoordinator.cs` prompt text updated to match.
- 2026-08-25 (this session): task 467 re-queued as ordinary TODO work, a week after its
  question was already fully answered and shipped. the owner had, in the meantime, posted a
  SECOND comment directly on 467 restating the same decision almost verbatim ("the status gate
  only applies when tasks are moved to done or obsolete, and ai is allowed to move the task to
  testing after review") - independent evidence he was asked (or asked himself) about this same
  ticket again, despite having settled it a week earlier on task 2.
- This session's actual remaining work was zero new code: re-verify the already-shipped fix
  (fresh `dotnet test` run, 16/16 `VerifyGateApiTests` pass), check its Done-when boxes, post one
  consolidating comment, and move status to `testing`.

## Implications for Jengo

- When a decision-deferred ticket's answer is found on a different thread, do not treat
  updating the mechanism and its knowledge docs as the finish line. Immediately do the same
  three things you would do for a normal review-dispatch: check off the asking ticket's own
  Done-when items, post a comment ON IT stating the resolution and where it actually came from,
  and advance its status to the highest state the situation warrants. This is a small amount of
  additional work at the moment the answer is found - it is NOT small a week later, when a human
  has to spend attention re-deciding something already decided.
- `todo` (or `needs input`) is not a terminal loop-tracking status. A ticket left there - even
  for entirely defensible reasons in the moment - re-enters ordinary dispatch on the very next
  cycle and will eventually surface again, with no memory of the fact that its question was
  already answered elsewhere unless something explicit closes that loop.
- This is the same "verdict claimed but never actuated" failure family documented in
  `orchestrator-review-status-reque-loop.md`, just triggered by a cross-ticket answer instead of
  a missed status PUT. The fix is the same discipline: never leave a resolved question's
  ticket in a state that looks unresolved to the next reader (human or dispatcher).

## Connections to Existing Knowledge

- [[refinement-verify-gate-source-before-treating-deliberate-feature-as-bug-467]] - the original
  routing decision and its 2026-08-18 "left untouched this session" caveat that this doc closes
- [[deliberate-gate-narrowed-by-owner-feedback-sweep-all-docs-that-called-it-permanent]] -
  documents the code-and-knowledge-doc sweep; explicitly scoped itself to NOT include closing
  task 467
- `jengowork-agent-testing-lane-gate-blocks-status-put-globally.md` - the gate mechanism itself,
  including the 2026-08-22 live-deploy confirmation this session's fresh test run reconfirmed
- `orchestrator-review-status-reque-loop.md` - the general "verdict never actuated" pattern this
  is a specific instance of

## Actionable Takeaways

- The moment you find a deferred decision's answer on a ticket other than the one that asked
  for it, immediately close the loop on the asking ticket too (checkboxes, comment, status) -
  do not defer that half of the work to "whenever someone picks 467 up again."
- Treat "the mechanism is fixed and the knowledge base is swept" and "the ticket that asked the
  question is closed" as two separate deliverables of the same event, both required, neither
  implying the other.
