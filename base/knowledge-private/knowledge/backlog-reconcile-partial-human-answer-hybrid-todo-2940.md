---
title: Reconciling a stale-status task when a human comment only partially unblocks it
source: JengoWork task 2940 (example.com NL-entity-signals), 2026-09-07
type: pattern
date_integrated: 2026-09-07
tags: [jengowork, refinement, status-reconciliation, low-end-blind-spot]
relevance_to_jengo: refines an existing pattern (the LOW-END BLIND SPOT 3-way branch) that assumed a binary "PR merged / not merged" verification outcome, and shows the correct move when the true state is a mix of already-actionable and still-blocked work
---

# Reconciling a stale-status task when a human comment only partially unblocks it

## Core Claims
1. The existing LOW-END BLIND SPOT protocol (`backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md`) frames status reconciliation as a 3-way branch: never verified -> `feedback`; verified and passed -> `testing`; verified and failed -> `todo`. This assumes the verification outcome is binary.
2. A real case can be a HYBRID: part of the original blocker is answered by the human in a comment (unblocking new actionable dev work), while another part of the same ticket remains genuinely human-only. Neither "testing" (nothing is fully done) nor a flat "todo naming one blocking action" (there are two: one resolved, one still open) fits cleanly.
3. Task 2940 asked for KvK+NAW+GBP+ContactPoint+sameAs. A prior session shipped PR #9 (ContactPoint+sameAs, still open/unmerged) and flagged a live city mismatch in the schema, moving the task to `needs input`. Between sessions the status had collapsed back to `backlog` (orderindex 0) despite real work existing in comments — textbook low-end blind spot trigger. But the owner had also replied in-thread, answering the location question (the business had moved town) — a partial unblock the original 3-way branch doesn't have a slot for.

## Key Concepts
- **Partial unblock**: a human reply that resolves one sub-question of a multi-part ticket without resolving all of them. Common on tickets that mix a "MENS-STAP" (human-only data/decision) with a genuine either/or clarification question.
- **Hybrid resting status**: when some sub-items are actionable-now and others remain human-blocked, the correct status is the one that lets the actionable work proceed (`todo`), not the status that reflects the slowest-moving sub-item (`needs input`).

## Key Relations
- A hybrid outcome is resolved the same way as the FOURTH BRANCH (intentional re-scope) and FIFTH BRANCH (own-session correction) additions to the low-end blind spot doc: rewrite the description to explicitly split resolved vs. still-blocked Done-when items, post one comment naming both, and pick the status that unblocks the resolved part.
- This does NOT count as "needs input" just because part of the ticket is still human-blocked — `needs input` should be reserved for tickets with NO agent-actionable remainder (mirrors the Human-Only-Actionable-Tasks "split tickets" rule in the operational manual, applied one stage earlier at refinement time instead of at implementation time).

## Architecture / Mechanism
Resolution sequence used this session:
1. Re-GET the task live (not just trust the dispatch's BACKLOG label) — found status had reverted to `backlog` despite `value`/`effort`/`intent_confidence` already being non-null and an `implementation_confidence` of 78 present (a signal that a TODO-stage session had already run on this task).
2. Read the full comment thread, not just check orderindex — found PR #9 (verified still OPEN via `gh pr view`, not merged) and a human reply answering part of the original ask.
3. Rewrote the description into the standard Problem/Solution/Done-when/How-to-test/How-to-review/Technical-notes structure, but with Done-when items explicitly split: two items actionable now (merge PR #9; fix the Person schema's city to match the owner's answer) and two items explicitly marked BLOCKED with the reason (KvK/BTW number, GBP creation — still MENS-STAP).
4. Sent the description PUT WITHOUT `value`/`effort` in the same payload, specifically to avoid the documented auto-advance-to-`refined` behavior (`PUT description+value+effort while backlog auto-advances to refined`) — since the target status here is `todo`, not `refined`, and those fields were already set from a prior session.
5. Updated `intent_confidence` in a separate PUT (85, up from the previous session's 4) reflecting that the location ambiguity is now resolved and the remaining scope is well-specified as split actionable/blocked items — this session's own honest judgment, not copied forward.
6. Posted one comment reconciling the state and moved status directly to `todo` (skipping `refined` — this is a correction of a stale status, not a forward refinement pass, matching the low-end blind spot doc's explicit sanction for that).

## Implications for Jengo
- When investigating a LOW-END BLIND SPOT case, always read the comment thread fully before assuming the outcome is binary. A human reply mid-thread can resolve only one branch of a multi-part ticket.
- `implementation_confidence` (or any later-stage score field) already being non-null on a task sitting at `backlog` is itself a strong tell that real work happened and the status is stale, independent of orderindex or comment presence.
- Don't bundle `value`+`effort` into a description PUT on a `backlog` task unless an auto-advance to `refined` is actually the desired next status — separate them out when reconciling toward a different target status (e.g. `todo`).

## Connections to Existing Knowledge
- `backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md` (the 3-way branch this extends)
- `clickup-intentional-rescope-via-comment-vs-accidental-requeue-869ekj972.md` (fourth branch, sibling pattern)
- `live-status-guard-fires-against-own-session-corrective-comment-not-silent-exit-869em0qqn.md` (fifth branch, sibling pattern)
- `ownernl-kvk-naw-gbp-2940-pr9-needs-input.md` (this task's own prior-session memory note)
- `ownernl-wp-theme-mockup-legal-data-untrustworthy-2940.md` (the mockup-KvK distrust finding referenced in Done-when)

## Actionable Takeaways
- Add a fifth branch to the low-end blind spot decision tree (in a future update to that doc): "verified and PARTIALLY unblocked by a human reply" -> split Done-when into actionable-now vs. still-blocked items, move to `todo`, name both explicitly in one comment.
