---
title: JengoWork score gate names review_confidence (not intent_confidence) for a direct backlog-to-testing-lane status move
source: JengoWork task 1616 (a client Insights, board 2)
type: discovery
date_integrated: 2026-09-07
tags: [jengowork, score-gate, clickup-refinement, status-transition]
relevance_to_jengo: The refinement skill prompt only documents the score gate in terms of intent_confidence blocking the backlog->refined transition. This session hit a DIFFERENT gate on a DIFFERENT transition (backlog -> acceptance, a testing-lane status), and it named a different field.
---

# JengoWork score gate: review_confidence blocks entry into a testing lane, separate from intent_confidence blocking refined

## Core Claims
1. The score-gate 422 contract (`{"gate": "...", "missing": [...], "reason": "..."}`) is not
   specific to the refined transition — it fires on ANY status move whose target lane requires
   a score field that is still null, and different lanes require different fields.
2. Moving a task directly from `backlog` to `acceptance` (skipping `refined`/`todo`/`review`
   entirely, because the real work was already done and just needed reconciling) tripped a gate
   naming `review_confidence` as missing, with the message "review_confidence must be set before
   a task can enter a testing lane" — not `intent_confidence`, which the refinement skill prompt's
   own SCORE-GATE section assumes is the one in play.
3. The standard one-repair-attempt protocol (PUT the named field from this session's own honest
   judgment, retry once) worked correctly once the actually-named field was supplied — the
   protocol itself didn't need to change, just the assumption about which field name to expect.

## Key Concepts
- **Testing lane**: a status whose `LaneKind` groups it with `testing`/`acceptance` (distinct from
  the `refined`-transition lane and the human-only `done`/`closed`/`obsolete`/`archive` lane
  already documented elsewhere).
- **review_confidence**: a score field parallel to `intent_confidence` but scoped to "was this
  work correctly reviewed/verified," gating entry into a testing-kind lane specifically.

## Implications for Jengo
When a task's real status resolution is a direct jump past `refined` (the LOW-END BLIND SPOT /
explicit-the owner-instruction pattern, where a backlog-labeled task actually already has a merged
PR and just needs its ClickUp status reconciled to acceptance/testing), do not assume
`intent_confidence` is the only score field the target lane needs. Attempt the status PUT with
whatever confidence fields seem obviously relevant, read the 422 body's `missing` array literally,
and supply exactly what it names — the field name is not guessable from the lane's display name
alone.

## Connections to Existing Knowledge
- Sibling to the existing SCORE-GATE 422 HANDLING procedure and the LOW-END BLIND SPOT guard
  (`knowledge/backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md`) — this
  note is the concrete "which field name actually showed up" data point those generic protocols
  were missing.

## Actionable Takeaways
- Never hardcode an assumption about which score field a status-gate 422 will name; always read
  `missing` from the response body and supply exactly those fields.
- When reconciling a task directly to `testing`/`acceptance` (not via `refined`), expect
  `review_confidence` to be the more likely gate, not `intent_confidence`.

## Update 2026-09-07 (task 1683, a client project board): the gate is a TWO-HOP CHAIN on a
never-refined task, not a single 422
1. Task 1683 was migrated straight from ClickUp into `todo` (no JengoWork refinement pass ever
   ran on it, so `value`/`effort`/`intent_confidence` were all still null). A TODO-dispatch
   session did pure verification work (no code/PR) and needed to land on `testing`.
2. First PUT `{"status":"needs input"}` succeeded with no gate at all — the `needs input` lane
   itself is NOT score-gated on entry.
3. From `needs input`, PUT `{"status":"testing"}` 422'd with
   `{"gate":"scores","missing":["value","effort","intent_confidence"],"reason":"value, effort
   and intent_confidence must be set before a task can leave backlog/needs input ..."}` — i.e.
   the *leaving-backlog/needs-input* gate (normally associated with the `refined` transition)
   also fires on a `needs input` -> `testing` jump that skips `refined` entirely, not only on
   `backlog` -> `refined`.
4. After repairing those three fields, retrying `{"status":"testing"}` 422'd AGAIN, this time
   with the review_confidence gate this doc already documents ("review_confidence must be set
   before a task can enter a testing lane").
5. Repairing `review_confidence` and retrying a third time succeeded.
Takeaway: on a task that never went through refinement, expect to satisfy BOTH gates in
sequence (leaving-backlog family, then entering-testing family) — two separate 422/repair
round-trips, not one. This is still fully handled by the existing "one repair attempt per 422,
retry once" procedure applied twice in a row; it is not a loop and should not trigger the
`needs input` fallback the loop-guard describes, since each retry surfaces a genuinely new
field name rather than repeating the same one.
