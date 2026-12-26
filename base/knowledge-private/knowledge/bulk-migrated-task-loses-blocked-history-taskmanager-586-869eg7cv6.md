# Bulk-migrated task re-created at `todo`, losing its 3x-repeated `blocked` history (TaskManager 586 / ClickUp 869eg7cv6)

## What happened

JengoWork task 586 ("[PoC-3] White-label boekingsdemo: 1 engine, 3 thema's") arrived as a
fresh TODO dispatch with zero comments and status `todo`. Its title and description are
word-for-word identical to ClickUp task 869eg7cv6, which memory already recorded as blocked
3 times by the owner with the same explicit instruction each time: this specific demo needs
its own separate app/repo, not jengo-agi work, and must wait for a not-yet-created "Demo
Factory" board.

Cross-checking `GET /api/v2/list/1/task` showed tasks 585-598 (the entire ai-werkteam plan,
PoC-3/PoC-4, F0.1-F4.1) were all created within ~1.4 seconds of each other (`date_created`
1787417628551-1787417629916) — a bulk import of the whole plan into JengoWork board 1
("Jengo AGI"). Every other F-number task in that batch landed at `needs input` (matching
their genuinely-unresolved HARD PREDECESSOR gates), but 586 (and sibling 590) landed at
`todo` — the importer had no way to know 586 specifically already carried a 3x-repeated
human `blocked` decision on the old tracker, because comment/status history did not carry
over in the migration.

`GET /api/boards` confirmed no "Demo Factory" board exists yet (14 boards total, none named
Demo Factory or ai-werkteam), so the underlying blocker the owner cited is still unresolved.

## Why this matters

None of the existing Step 0 short-circuits catch this case:
- DUPLICATE-INVOCATION / AUTO-BLOCKED markers require the SAME task ID's own comment
  thread — a bulk-migrated task has a blank thread by construction.
- CROSS-TASK-TRACKER SIBLING-DUPLICATE (item 5f) assumes the sibling is a separate,
  still-findable ticket on the live board — here the "sibling" is the same task under an
  ID format (`869eg7cv6`) that plainly no longer resolves on the new tracker's API at all
  (returns the SPA HTML shell, not a 404 or JSON — a silent-empty-style failure mode worth
  recognizing on its own).
- Only long-lived cross-session MEMORY (not anything queryable live on JengoWork) recorded
  the actual human decision.

## Fix applied

Recognized the identical title+description text, pulled the matching memory file, confirmed
live that (a) no Demo Factory board exists and (b) no new go-ahead comment exists anywhere,
then re-applied the same `blocked` status a prior ClickUp-side session had already
established, citing the old task ID and instruction in one consolidating comment. No
implementation work was attempted.

## Generalized check

When a `todo` task has an empty comment thread AND its description text closely or exactly
matches a memory file describing a repeated human `blocked`/`needs input` decision under a
different (often old-tracker-format) task ID: treat the memory as still-binding evidence of
that decision, re-verify the cited external condition live (a board's existence, a resolved
predecessor's status), and re-apply the same status rather than treating a blank thread as
proof the decision was never made. A tracker migration (ClickUp -> JengoWork, or any future
one) is a structural way for `blocked` history to silently evaporate without anyone deciding
to reverse it.

See [[ai-werkteam-poc3-869eg7cv6-blocked-demo-factory-board]].


## Addendum (2026-08-26, JengoWork task 597 / ClickUp 869efw35j) - the same migration also drops a needs-input gate's DECISION thread, and a later board-move collapses status to `backlog`

Second confirmed shape of the same loss. 597 ("[F0.1] Beslis vijf openstaande launchvragen voor
AI-Werkteam") is the decision-gate ticket of the F-cluster: no code, just five the owner-only
decisions. On ClickUp (869efw35j) it sat at `needs input` with four comments that already
resolved part of the gate - decision 2 (free first task) DECIDED "no, short demo plus a paid entry
product with money-back", the VPS direction chosen (k3s, namespace per klant, on 869efw35p),
and decision 1 (pricing) REOPENED after an objection that a public low hourly price under
the owner's own name collides with his consultancy rate. None of that carried over: 597 arrived on
2026-08-22 with the title+description only, hoofdtaak 598 has zero comments on JengoWork, and the
description still listed all five decisions as open.

Then on 2026-08-26 the task was moved from board 1 to board 3 (TaskManager) and its status
collapsed to `backlog` (orderindex 0) - which re-triggered a BACKLOG dispatch on a ticket that
had been refined 17 days earlier. The LOW-END BLIND SPOT check ("read the comment thread however
low the orderindex") is structurally blind here: the thread that matters is on the OLD tracker
under an ID that no longer resolves on the new one.

What worked: the description itself carried the ClickUp ID (869efw35j) and the hoofdtaak ID
(869efuk6t); fetching both originals' comments via the ClickUp API (vault key `clickup`, not the `taskmanager` key) recovered the full decision state. The refinement then
became: rewrite Done-when to the CURRENT state (decision 2 checked off, decision 1's reopened
sub-questions spelled out, decision 3 "direction chosen, provider/order open"), post ONE comment
carrying the recovered history, set `needs input` (matching hoofdtaak 598), and leave a pointer
comment on the ClickUp original so answers land in one place.

Generalized: when a migrated ticket's body cites an old-tracker ID, the old tracker's comment
thread is part of the ticket's live state until someone folds it into the new description. For a
decision gate that is the whole ticket - re-asking an already-decided question is the failure
mode, not a stale spec. See [[ai-werkteam-f0-cluster-needs-input-confirmed-via-hoofdtaak-precedent]]
and [[jengowork-taskmanager-vault-key-not-clickup]].

## Addendum (2026-08-26, JengoWork task 592 / ClickUp 869efw36f) - the whole predecessor chain collapses together, not just one ticket at a time

Same-day, third confirmed occurrence - and it shows the collapse is not an isolated per-ticket
event. 592 ("[F1.4] Laat AI eerst verhelderingsvragen stellen bij vage klanttaken") arrived as a
BACKLOG dispatch with its full Definition-of-Ready description intact (Problem/Solution/Done
when/How to test/How to review/Technical notes - the migration preserves the description text,
only the status/comment history is lost) but zero comments and status `backlog`. Checking its two
named HARD PREDECESSORS live - hoofdtaak 598 and F1.2 594 - found BOTH also sitting at `backlog`
with zero comments on JengoWork, both also moved to board 3 (598 had been on board 1 per the 597
addendum above; it moved to board 3 alongside 597 at some point between 2026-08-22 and today).
592 itself sits on board 6, a third board - the collapse hits siblings regardless of which board
they currently live on, so board membership is not a useful filter for finding affected tickets.

Confirmed via the ClickUp originals: 869efw36f (592), 869efuk6t (598), and 869efw366 (594) are ALL
still `needs input` with no comments newer than 2026-08-09 - the open decision (customer
identity/SSO, hoofdtaak open point 1) genuinely has not moved in 17 days. No new decision to
recover this time, just confirmation the old one still holds.

**New takeaway:** when one ticket in this cluster is found collapsed to `backlog`, its named HARD
PREDECESSORS are worth checking live too, not assumed still consistent - the same migration/board-
move event appears to hit an entire predecessor chain at once. A future session with the bandwidth
to do it should sweep every ID in the cluster's ID map (see the addendum in
[[ai-werkteam-f0-cluster-needs-input-confirmed-via-hoofdtaak-precedent]]) in one pass rather than
letting them surface one at a time via re-dispatch, since each one found this way costs a full
ClickUp-recovery round-trip that a batch check would do once.
