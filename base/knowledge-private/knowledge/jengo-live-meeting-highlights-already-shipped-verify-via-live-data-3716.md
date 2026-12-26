---
title: A plain feature-request-shaped backlog task can turn out to be fully shipped with zero hint of that in its own text — confirm via live production data, not just code reading
source: task 3716 (JengoWork board 6, jengo-live-meeting), 2026-09-19, backlog refinement session
type: pattern
date_integrated: 2026-09-19
tags: [jengo-live-meeting, refinement-shortcut, already-shipped, stale-checkout, verification-technique]
relevance_to_jengo: extends the existing ALREADY-SHIPPED / BRANCH-RECONCILIATION shortcut family with a trigger-free variant, plus a reusable "mine live persisted output" verification technique
---

# Task 3716: "Auto-fill Highlights section in meeting report from transcript content" was already fully built and live — nothing in the task text said so

## Core claim

Task 3716's title read like an ordinary feature request. Unlike the two shortcuts already in the
refinement prompt (an "Evaluate & merge PR #N" title, or a branch-reconciliation scanner's
"Already merged" classification), nothing in the task hinted this was already done — no PR
number, no prior comment, no scanner verdict. The local dev checkout
(`<jengo-root>-live-meeting`) also grepped clean for "Highlights"/"highlight" — it was 60
commits behind `origin/master` (same class of gap as
[[jengo-live-meeting-local-checkout-behind-origin-hides-recently-merged-files-3049]]). Only after
fetching `origin/master` into a detached worktree did the feature appear: the extraction prompt
in `server.js` already asks the model for up to five "key moments" (highlights) with a source
timestamp/quote, `lib/drafts.js` already normalizes them into `type: "highlight"` items, and the
report UI already has a wired Highlights tab with a live count — all three layers already
matching, plus the README already documents "highlights" as a shipped capability.

## The verification technique that closed the loop

Code reading alone proves the pipeline is *wired*, not that it actually *fires* in production —
an LLM prompt asking for a field is not proof the model ever populates it, or that a later bug
silently drops it. Rather than writing a fresh synthetic test, this session located the live
deployed instance (`C:/meeting`, per `jengo-registry-machine/services-registry.json`'s
`jengo-meeting-dev` entry) and grepped its own **persisted output files**
(`transcripts/*.drafts.json`) directly for `"type":"highlight"` — found in 4 of 26 real,
recent (2026-09-17, 2026-09-18) meeting draft stores, each with a genuine transcript quote and
timestamp. This is cheaper and more convincing than reproducing the feature synthetically: it is
organic proof the exact code path already ran successfully on real user data, unprompted by this
session.

## Actionable takeaway

1. When a backlog task's local-repo grep comes back empty, always check `git status`/fetch
   `origin/<default_branch>` before concluding the feature doesn't exist — the local checkout
   lagging is the default assumption to rule out first for this repo (now the third occurrence).
2. Add a THIRD entry to the "is this already shipped?" checklist run during Phase 2 investigation,
   alongside the two already in the refinement prompt: even with zero PR reference and zero
   scanner verdict, actually trace the full code path (prompt → normalization → rendering) before
   drafting a Problem/Solution/Done-when spec for what reads as a plain feature request.
3. When a candidate "already shipped" finding depends on an AI-generation step (LLM
   extraction, classification, etc.), don't stop at "the code asks for it" — check whether the
   deployed instance's own persisted output actually contains real generated instances of it.
   Grepping live data files for the field/type in question is a fast, free way to get organic
   proof instead of standing up a synthetic reproduction.

## Connections to existing knowledge

- [[jengo-live-meeting-local-checkout-behind-origin-hides-recently-merged-files-3049]] — the
  stale-local-checkout gap this session hit again, third confirmed occurrence.
- [[jengo-live-meeting-board6-teams-view-3714-cross-repo-stale-checkout]] — sibling stale-checkout
  case on the same board.
- Sibling of the two already-prompted refinement shortcuts (ALREADY-SHIPPED CHECK keyed on
  "Evaluate & merge PR #N" titles; BRANCH-RECONCILIATION keyed on scanner classification) — this
  is the same underlying move (verify-then-close instead of drafting fictional new-work scope)
  triggered by neither of those signals, found only through full Phase-2 investigation.
