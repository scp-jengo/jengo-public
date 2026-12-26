---
title: A human's "someday"/deferral comment can be silently resolved by a LATER description edit — check date_updated vs comment date before honoring it
source: JengoWork task 593 (Jengo AGI, F1.3 bundle administration), 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [clickup-refinement, jengowork, needs-input, decision-proposal, predecessor-chain]
relevance_to_jengo: refinement sessions routinely encounter a human comment recommending a status (e.g. "someday - X needs my decision") that looks like it should still govern the task, but the task's own `description` can have been rewritten AFTER that comment to resolve the exact concern it raised - the live status just never caught up.
---

# Stale human deferral comment vs. a later description update

## Core Claims
1. A ClickUp/JengoWork comment timestamp and the task's `date_updated` field are independently orderable — a comment recommending deferral ("someday", "needs input") is not automatically still the operative instruction if `date_updated` is later than that comment.
2. When `date_updated` postdates a deferral comment, read the CURRENT description for language that appears to directly answer the comment's stated concern (e.g. a "prices are already fixed, not up for renegotiation, see the already-approved figures in task X" line responding to an objection about unfixed pricing). That is strong evidence a subsequent session already resolved the objection, even if the status field was never advanced to reflect it.
3. This does not license ignoring the human's instruction — it means verifying whether the SPECIFIC thing they were blocked on is still blocked, using their own stated reason as the falsifiable test, not the status label they asked for.

## Key Concepts
- **Deferral comment**: a human comment naming a business/architecture decision that blocks work and recommending a specific holding status (`someday`, `needs input`).
- **date_updated drift**: the task's content can move forward (via another agent session or the human themself) without the status field or a follow-up comment ever announcing it.
- **HARD PREDECESSOR framing** (existing policy, `clickup-refinement.md`): a predecessor task's own open decision does not by itself justify `needs input` on a dependent task — name it, state what's blocked, and still move to `refined`. Confirmed on task 593: an earlier session's own Technical notes explicitly said "needs input, not because of pricing" citing a predecessor's open SSO decision — a correct read of the *predecessor's* state, but an incorrect status conclusion for *this* task, per the existing predecessor-chain policy.

## Key Relations
- Comment.timestamp < task.date_updated ⇒ the description may have moved past the comment's concern; verify before treating the comment as current.
- Predecessor.status == "needs input" AND dependency is purely sequencing (not a separate decision for THIS task) ⇒ still `refined`, not `needs input` — even when a prior session's own Technical notes reasoned otherwise.
- value/effort/risk are per-field idempotent once non-null (existing rule) — re-scoring only intent_confidence and the still-null fields (effort, risk) in a follow-up refinement pass, not overwriting a set value, is the correct partial-repair action for a task that was left mid-refinement (translated fields missing, scores partially set).

## Architecture / Mechanism
On task 593: the owner commented 2026-09-27 that pricing/billing/quota needed his decision, recommending `someday`. The task's `date_updated` (2026-09-30, this session's predecessor dispatch) postdated that comment — the description had been rewritten to cite the exact fixed prices from the parent task's own approved Done-when, explicitly marked "not up for renegotiation." That resolved the pricing objection. The remaining reason for a holding status in the stale Technical notes (an SSO decision open on the parent task) was, per existing policy, a predecessor-chain matter, not a separate blocker for 593 — so the correct move was `refined`, not `someday` or `needs input`, with the residual uncertainty (whether the owner meant the whole feature area, not just pricing) captured honestly in the intent_confidence rationale rather than silently assumed away.

## Implications for Jengo
- Before honoring any status-recommending human comment during refinement, diff its timestamp against `date_updated` and read the current content for a direct rebuttal of the comment's stated concern.
- A partially-completed refinement (description rewritten, but translation/scores/status left undone) is a legitimate mid-session handoff state, not evidence of a stuck task — finish it rather than re-doing the analysis from scratch.

## Connections to Existing Knowledge
- `jengo-knowledge-private/knowledge/todo-task-own-dod-requires-pre-implementation-human-goahead.md` (decision proposals, when to bounce to needs input)
- `jengo-knowledge-private/knowledge/refinement-decision-proposal-not-bare-diagnosis-1573.md`
- clickup-refinement.md's existing HARD PREDECESSORS guidance (predecessor chain alone ≠ needs input)

## Actionable Takeaways
- Always compare comment dates to `date_updated` before treating a deferral comment as the operative instruction.
- When correcting a predecessor's stale self-diagnosis baked into Technical notes ("needs input, because X"), rewrite that framing to match current policy rather than propagating it forward untouched.
