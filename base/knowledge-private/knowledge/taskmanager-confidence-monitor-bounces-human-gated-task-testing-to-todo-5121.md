---
title: TaskManager confidence monitor (5275) bounces a task with a human-only stage from testing back to todo - ship the remaining agent gaps, keep the score honest, say it will recur
source: JengoWork task 5121 (central notification service), TODO dispatch 2026-10-12, follow-up PR <github-org>/taskmanager #324
type: pattern
date_integrated: 2026-10-12
tags: [taskmanager, jengowork, confidence-monitor, 5275, human-gated, testing, todo-loop, status-transitions]
relevance_to_jengo: A merged, partly human-gated task re-queues as TODO every time it reaches testing with implementation_confidence below the monitor threshold; the right response is neither inflating the score nor a no-op.
---

# What happened

Task 5121 had stage A (service, consent, quiet hours, idempotency, audit) and stage C (risk doc) merged in PR #294 and was
in `testing`. Stage B (real Echo Dot, nl-NL, the voice intent) needs the owner, an Amazon developer account and task 5120, so
`implementation_confidence` stayed at 68. The cross-stage monitor (task 5275, `[CONFIDENCE] implementation_confidence dropped
to 68 < threshold 80: sent back from 'testing' to 'todo'`) then moved the task to `todo`, and the next dispatch was a TODO
session on an already-merged PR with nothing obviously left to do. The AI Test Score comment (42/100, "merged_in_version null")
is automated too, not a human verdict - do not treat it as HUMAN-TESTING-FAILED-AFTER-MERGE.

# What worked

1. Do not short-circuit as "already merged, no action": the monitor will re-fire. Re-read the DoD against the *product*,
   not the PR: two in-scope gaps were still agent-doable (the consent / quiet-hours API had **no screen** - only curl could set
   them; and "what are my notifications?" by voice had no MCP tool, only a REST endpoint). Both shipped as follow-up PR #324.
2. Keep the score honest (68 -> 72, not 80+). Name every unverified item as its own line and say plainly in the comment that
   the score will stay under the threshold while stage B is untestable, so the ticket will bounce again, and suggest splitting
   stage B into its own ticket blocked on 5120/Echo or accepting `testing` with the known gap. That turns a silent loop into a
   one-comment human decision.
3. Do not re-split or reword the ticket yourself to get above 80 - that is the inflation the score exists to prevent.

# Status-transition facts confirmed on this run

* `todo -> review` returns **HTTP 403** `{"err":"transition from 'todo' to 'review' is not in the allowed transitions configured
  for this lane"}`. The working path (already in jengo-system-private CLAUDE.md, "JengoWork lane path") is: PUT `busy`, POST a
  comment *after* that move, then PUT `review` with the score. Do the `busy` move at the START of a TODO session.
* A rejected status PUT can still **persist the other fields in the same payload**: my first PUT
  `{"implementation_confidence":72,"status":"review"}` got 403, yet the next GET showed `implementation_confidence: 72`. Re-GET
  before assuming a failed PUT changed nothing (and before re-sending the score, which is harmless).
* Moving to `review` without a comment since the last status change: 422 `{"gate":"comment","missing":["comment"]}`.

# Connections

* `taskmanager-review-5121-notification-service-pr294-api-key-callers-are-admin-and-submit-response-leaked-personal-state.md` - the review of PR #294
* `taskmanager-dev-bypass-admin-mismatch-seed-agent-key-3732.md` - the dev-bypass user is not admin; this run needed a variant:
  with no unscoped key mintable by a non-admin, the responsibility role row was inserted straight into the scratch SQLite DB and the
  UI was exercised as the plain cookie user (the better persona for a per-person settings screen anyway)
* `taskmanager-selfheal-block-placed-after-first-workitems-query-5275-pr307.md` - the monitor's own history

# Actionable takeaways

* On a TODO dispatch for a task whose last comment is the monitor's `[CONFIDENCE] ... sent back` line: diff the DoD against the
  shipped product, ship what is agent-doable, set an honest score, and state the human-gated remainder and the expected re-bounce.
* Flag to the owner (in the task comment, not WhatsApp) when a ticket structurally cannot reach the threshold: split the
  human-only stage out, or accept `testing` with the gap.
