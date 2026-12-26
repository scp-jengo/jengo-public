---
title: BACKLOG dispatch after a human's own needs-input -> backlog move with a scope answer - revise the finished deliverable, shrink the open decisions, return to needs input
date: 2026-10-05
task: 4981 (JengoWork board 1, Jengo AGI - repo hosting decision)
related: backlog-livestatus-guard-mid-decision-branch-950, needs-input-human-override-requests-decision-options-not-rediagnosis-1513
---

## What happened

Task 4981 (decision document: where Jengo's repos should live) was dispatched as BACKLOG. The live status was `backlog` (orderindex 1, below `refined` 3), but the thread showed the whole job already done: refined, document committed and pushed (b3e4fa95), moved to `needs input` with a six-item "needs you" list. The newest comment was the owner's: the a client project repos "and the other repos you mentioned" are code repos the Jengo agent works with, "so were not going to do anything with those".

`GET /api/items/{id}/activity` showed that the owner had commented AND moved the task `needs input` -> `backlog` himself, one second apart (18:59:46Z / 18:59:47Z). So the `backlog` status was a deliberate human routing, not a stale re-queue race.

## Why neither obvious move is right

- Re-running refinement (rewriting the description, re-scoring, `refined`) would discard a finished, pushed deliverable and re-derive what already exists.
- Silent exit or an immediate bounce back to `needs input` ignores that he gave new information on purpose and asked for it to be processed.
- His reply is a statement, not a question (so the 950 "answer the outstanding question" wording does not fit literally), and it answers only one of the six decisions.

## What worked

1. Read the activity log to confirm who moved the task (human, deliberate).
2. Read the finished deliverable in full and find every line the answer overrides (here: the client-ownership/consent framing, the mirror scope, the deploy-key phase, the per-owner table, decision item 5).
3. Edit those lines in place plus one dated "Update" block at the top that quotes the reply, states the reading, lists the effects with recomputed numbers (mirror scope 270 repos / 6.3 GB -> 231 / 4.9 GB, computed from the inventory CSV) and names the default for the one residual sub-question (include the five groups in the mirror: default no).
4. One comment: what changed, the new number, the one remaining ask as a one-letter reply, the intent_confidence delta. Description untouched.
5. Status back to `needs input`: the last Done-when item (the human picks an option) is still his, but now with a smaller, cleaner decision list.

## Reuse

On a BACKLOG dispatch, before choosing a branch of the LIVE-STATUS GUARD, fetch `/api/items/{id}/activity` (the plain `/history` and `/events` paths return the SPA shell, not JSON). `action: moved` with a human `userName` right after a human `commented` means: process that comment against the existing deliverable. Interpret ambiguous scope words conservatively ("not going to do anything with those" -> also exclude from a read-only mirror by default) and expose the choice as an explicit default he can flip with one word. Do not rewrite the task description; the update block in the deliverable and the comment carry the correction.
