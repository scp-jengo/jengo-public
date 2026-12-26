# Status collapse can wipe out a human's own triage decision, not just an agent verification outcome — CONFIRMED 3x in one batch, systemic not coincidental

Task 3103 (SEO God, board 5): fully refined 2026-09-10 (value=8, effort=8, intent_confidence=75,
solid Problem/Solution/Done-when spec, no open decision). On 2026-09-27 the owner posted a comment
and moved it to `someday` himself: "Requires real client case study data that only the owner can
provide or approve for publication." On 2026-09-30 a routine BACKLOG-workflow dispatch fired on
this same task ID again — live GET showed status back at `backlog` (orderindex 0), with
`implementation_confidence`/`review_confidence` already non-null despite no PR ever existing in
the comment thread (a second, unrelated stray refinement/scoring comment had also landed at some
point, id 12738, setting those fields without doing real implementation work).

**Second confirmed instance, same session, same board:** task 3350 (SEO God, board 5) shows the
identical shape. Refined 2026-09-12 to `needs input` with a decision proposal (A/B/C on a deploy
credential). the owner's comment 16362, timestamp `1790546734934` — within 2 SECONDS of his comment
on 3103 (`1790546736685`) — moved it to `someday`: "Registering in Search Console requires access
to the Google Search Console account. the owner needs to confirm credentials access and prioritize
this task." On 2026-09-30, same BACKLOG dispatch batch, live status was back at `backlog` again.
Two tasks the owner triaged within the same 2-second window both got silently reverted by
2026-09-30 — this reads as a BATCH-WIDE bug (something ran across many/all `someday`-lane tasks
around that date and reset them to `backlog`), not two independent one-off races. Flagged to the
the owner inbox after this second instance.

**Third confirmed instance, same 2-second window, DIFFERENT resolution:** task 4136 (SEO God,
board 5), fully refined 2026-09-24 (value=3, effort=2, intent_confidence=95). the owner's comment
16370, timestamp `1790546737911` — the third comment in the same ~3-second cluster as 3103's
`1790546736685` and 3350's `1790546734934` — read: "In 'someday' lane and not yet prioritized.
Move to 'planned' or 'todo' to unblock autonomous implementation." Unlike the other two, this was
NOT a parking decision — the owner was actively answering an earlier "is this parked or do you want
it built" question with "build it." On 2026-09-30 this task, too, was found back at `backlog`.
Three-for-three in one ~3-second window is no longer plausibly two coincidental races; treat any
`someday`-dated comment cluster from the same human session as a batch, and check EVERY task from
that session, not just the one dispatched.

**Key correction to "How to apply" below:** the reconciliation target is NOT always "restore to
someday" — it is whatever the human's own comment actually said to do. Here the honest action was
advancing straight to `todo` (skipping `planned`, since the spec was already complete), not
parking. Read the human's comment as an instruction, not just a status label.

## Why this matters
The existing LOW-END BLIND SPOT guidance (`backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md`)
covers a 3-way branch keyed on "was a shipped fix verified" (never verified → feedback; verified
passed → testing; verified failed → todo). That doesn't fit here: there was no PR, no shipped fix,
nothing to verify. This is a NEW branch — the comment thread's last real action was a HUMAN's own
pre-implementation triage call (parking the task, not accepting/rejecting a build), and the status
collapse silently reverted that call back to the floor, not just the standard testing-verification
states.

## How to apply
Before running full refinement on any backlog task whose live GET looks suspicious (low
orderindex + already-populated score fields that shouldn't exist yet for a fresh backlog item,
e.g. `implementation_confidence`/`review_confidence` non-null with zero PR mentioned anywhere):
read the FULL comment thread regardless of orderindex. If the most recent real decision is a human
comment naming a specific status or instruction (e.g. "In 'someday' lane... because X", or "move
this to todo to unblock autonomous implementation") rather than a verification outcome, do NOT
re-refine and do NOT default into the 3-way testing/feedback/todo branch. Reconcile: post one
comment naming the mismatch (found status back at X despite human's own instruction on date), then
PUT status to whatever the human's comment actually instructed — a park (`someday`) or an explicit
advance (`todo`/`planned`) are both valid outcomes, read the comment's intent rather than assuming
"reconcile" always means "go back" — carrying forward the existing scores unchanged (or
reaffirming intent_confidence with this session's own judgment, since that field's ownership is
per-session). No spec rewrite needed — the existing refined spec was never in question.

See also: [[backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog]] (sibling
3-way branch, shipped-fix case).
