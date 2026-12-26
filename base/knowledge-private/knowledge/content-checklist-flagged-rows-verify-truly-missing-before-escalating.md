---
title: Content-verification checklist "flagged" rows need a second pass before escalating to human-only
source: JengoWork task 1358 (a client project, client content checklist)
type: pattern
date_integrated: 2026-09-15
tags: [content-verification, human-in-the-loop, scope-splitting, data-recovery]
relevance_to_jengo: recurring pattern for any "review checklist flags N rows as errors" task across projects (a client project, a client dossiers, any CMS content-QA flow)
---

# Content-verification checklist "flagged" rows need a second pass before escalating

## Core Claims
1. A row flagged "missing core fact" by an automated consistency checker is not automatically an "ask the human" item — it can be (a) genuinely absent everywhere, (b) a technical/data-integrity bug the agent can fix directly, or (c) recoverable from source data already sitting elsewhere in the repo.
2. Before routing "the checklist found errors, go fix them" to a human/needs-input catch-all, classify every flagged row into one of those three buckets first — the bucket sizes are usually very uneven and only (a) is a genuine blocker.

## Key Concepts
- **CSV row-level flag ≠ CSV row-level truth.** A flag only says "this specific (page, language, fact-type) cell is empty" — it says nothing about whether that fact exists in a DIFFERENT language row for the same page, or in an entirely different source document in the repo (seed/import scripts, partner curation files).
- **Seed/import scripts are a durable research record, not just bootstrap noise.** A script like `seed-startvulling.json` that says "initial fill from public sources, business to verify/complete" often already contains real, publicly-sourced facts (a real business website, a real address) that were captured once during initial content population but never round-tripped back into the live CMS fields being checked today.

## Key Relations
- Automated consistency checker → produces flagged rows → flagged rows require a **triage pass**, not a blanket "ask the client/human" → triage splits into: truly-missing (needs real human/business input), technical bug (agent-fixable directly), recoverable-from-repo (agent-fixable via cross-reference, no invention).

## Architecture / Mechanism
On task 1358, the checklist-generation script (`build-client-checklist.py`) grouped 420 flagged rows under 4 distinct `toelichting` (reason) values:
- 396 rows: "kernfeit ontbreekt op een gepubliceerde pagina" (core fact missing) — verified via a groupby across ALL languages/rows for that (page, fact-type) pair that the value truly does not exist anywhere in the CSV → genuinely blocked on human/business input (task 1531's existing client-review process).
- 15 rows: "gepubliceerd onder een niet-gepubliceerde ouder" (published under an unpublished parent) — a technical publish-order/data-integrity bug, fully agent-investigable (check the parent's status, decide publish-parent vs unpublish-children).
- 6 rows: "zelfde naam als een andere pagina met afwijkende kernfeiten" (name collision) — often a false positive (two different businesses coincidentally sharing a generic product name like "Ontbijt"/Breakfast), needs a quick verification pass, not a data fix.
- 3 rows: literal placeholder test data live in production (`0612345678`, `test eigenaar`, `user@example.com`) — a priority bug regardless of the human-input blocker, AND cross-referencing `seed-startvulling.json` turned up the business's real public website already captured during initial seeding and never applied to the live contact field.

## Implications for Jengo
- When a task says "fix the flagged errors" or "add the missing info" on a content-verification checklist, don't treat the flagged count as one big blocked bucket. Group by the checker's own stated reason/category first — it's usually already doing most of the triage for you.
- For the "missing" bucket specifically, verify with a real groupby (not a glance) that the value is absent in EVERY row/language for that page before concluding it needs human input — and always grep the repo for prior seed/import scripts that may have already researched the same facts from public sources once.
- Don't fabricate business facts (amenities, prices, hours) that don't exist anywhere in the CMS — that's a correctness/trust risk on a live public site. But don't default an entire "add missing info" request straight to needs-input either — split it: file a scoped follow-up task for the agent-actionable subset, and let the existing human-review task (if one exists) keep owning the rest.

## Connections to Existing Knowledge
- Complements `jengowork-lango-board64-preseeded-backlog-verify-trim-advance-3150.md` (verify existing content against the live codebase rather than trusting or rewriting blindly) — same discipline, applied to CSV/data-verification rather than task descriptions.
- Relevant to any future a client project content-QA task: task 1531 ("Content review of all business profiles before go-live") is the standing human-owned counterpart to this checklist and was still unanswered by the client as of 2026-09-15 — check its live status before assuming any "waiting on the client" framing is current.

## Actionable Takeaways
- On any "checklist flagged N rows, fix them" task: pull the raw data, group by the checker's own stated reason, and produce actual counts before writing a single line of the response. A breakdown with real numbers turns a vague "check with the human" into either a small, scoped, agent-doable follow-up task or a precise, evidenced escalation.
