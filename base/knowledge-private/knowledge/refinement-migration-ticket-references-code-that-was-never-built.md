---
title: Backlog "migration" ticket referenced a feature and service class that were never built
type: pattern
date_integrated: 2026-08-05
tags: [clickup-refinement, false-premise, hallucinated-ticket, needs-input]
relevance_to_jengo: refinement agents must verify a "migration"/"backfill" ticket's presupposed prior work actually exists before drafting a spec against it
---

# Backlog ticket presupposed prior work that never happened

## Core Claim

A backlog ticket can be written as a narrow, plausible-sounding data migration
("13/13 existing rows are missing a field, backfill it in `TenantInitService.cs`")
while every concrete entity it names — the service class, the data model, the
field, the endpoint, and the "feature that shipped last month" it's patching —
does not exist anywhere in the target repo, on any branch, or in git history.
This is a different failure mode from the usual "ticket is vague" or "ticket
undersells what already exists" cases: the ticket *oversells* prior state that
was never built at all.

## What happened

Task 869eed8cd ("Migratie: plan-stap plekken categorieSlug invullen") described:
- A `TenantInitService.cs` that runs a categories migration
- A `PlanStapDetails` entity with a `MeditatiePlekkenJson` field per tenant
- A prior "categorieSlug-feature (aug 2026)" that had already shipped
- A specific claim of "13/13" existing rows lacking the new field
- A `GET /api/deelnemers/{id}/plan-stap/{weken}` endpoint to verify against

`jengo-registry-machine/worktrees.pool.md` as the correct "Yoga Studio App"
mapping) across the working tree, all branches, and full git history (`git log
--all -S "<term>"` for every named entity) found **zero hits for all five**.
The app additionally has no multi-tenancy concept whatsoever — it's a
single-client product (a yoga studio lead). Two sibling
tickets in the same list, created in the same batch, were checked as a control
and were both grounded in real, verifiable current behavior (one cited a live
`GET /api/status` response shape, the other cited a live-verified 200 vs. empty
page after SSO login) — so this wasn't a wholesale bad batch, just one
fabricated ticket mixed into an otherwise-real backlog.

## Why this matters

Refining this ticket at face value — writing a "loop over PlanStapDetails,
deserialize MeditatiePlekkenJson, backfill CategorieSlug" spec — would hand a
TODO-executing agent a task with no ground truth to check itself against: no
existing model to extend, no existing endpoint to test against, no existing
data to migrate. The agent would either (a) silently invent the entire feature
under the guise of "just adding a slug field," producing an undersized PR for
a wildly oversized scope, or (b) get stuck immediately and burn a cycle
re-discovering exactly what this refinement pass should have caught.

## Signal to check for

Before refining any ticket that reads as a *migration*, *backfill*, *repair*,
or *cleanup* of prior work (as opposed to a fresh feature or bug), verify the
prior work's existence directly — don't just check "does this class of problem
make sense":
1. Does the specific service/class/file name it cites exist? (`grep -rl "<ClassName>"` across working tree + `git log --all -S "<ClassName>"`)
2. Does the specific field/entity it says already has data exist?
3. Does the endpoint it names for verification (Done-when / How-to-test) exist?
4. Does the architectural concept it presupposes (e.g. multi-tenancy) exist in this repo at all?

If 2+ of these come back negative, the ticket's premise is false — this is not
a normal Phase 2 codebase-analysis gap, it's a signal the ticket itself may be
fabricated (possibly an artifact of an earlier AI-generated backlog pass that
imagined a feature had shipped). Do not silently reframe it into "build the
feature from scratch" either — that inflates scope without confirmation.

## Disposition applied

Did not refine. Posted one plain-language ClickUp comment naming exactly what
was checked and what came back empty, and asked the owner to confirm whether
this should become a full feature-build ticket or was created in error. Moved
`backlog` → `needs input` (not `refined` — there's an open premise question,
not just an open implementation-approach question). Left the original
description untouched (no destructive PUT) since there's nothing verified yet
to replace it with.

## Update 2026-08-05 — second occurrence in the same batch, "wholesale bad batch" conclusion revised

A second ticket from the exact same same-day creation cluster (5 tasks,
`date_created` within ~2 minutes of each other, list 901219765213), task
**869eed8hn** ("Handmatig testen: [pauze N] in script-editing AI"), was also
fabricated. It described `[pauze N]` pause markers as "toegevoegd aan
`CoachChatEndpoints.cs`" in August 2026 and "gedeployed", ready for manual
testing. Verification found: no `CoachChatEndpoints.cs` anywhere in
`[pauze N]` bracket-marker syntax in code, `git log --all -S"pauze"`, or any
merged PR. The real Aug 2026 work (PR #3, merged Aug 4) built the meditation
script-writer + ElevenLabs audio feature, but it always fully regenerates the
script with no marker-preservation logic, and sends script text to ElevenLabs
verbatim with no pause/break-tag handling — so even if a `[pauze N]` tag were
typed in by hand today, it would be read aloud as literal text, not create
silence. Same disposition applied: comment naming what was checked, moved to
`needs input`, description left untouched.

**Batch tally after checking 4 of the 5 same-cluster tickets:** 2 real and
already refined (869eed8g4, 869eed8f3), 1 real but blocked on a physical/business
action — record a real voice + buy an API key (869eed8n3, see
`insights.jsonl` 2026-08-05T20:30:05Z), 2 fabricated (869eed8cd, 869eed8hn).
**This retracts the original "not a wholesale bad batch, just one fabricated
ticket" conclusion above** — 2 of 4 checked tickets in this single creation
batch were fabricated, a 50% rate. Whatever produced this batch (most likely
an AI-assisted backlog-generation pass that imagined features had already
shipped) should not be trusted to have scoped any adjacent same-batch ticket
correctly, even ones that don't use migration/backfill language — the
`[pauze N]` ticket was phrased as a manual-QA "verify already-deployed" task,
not a migration, and the false-premise check still caught it once applied.
Flagged to the owner via inbox given the batch-level rate crossed from
"isolated anomaly" to "systemic pattern in this specific batch."

## Connections

- [[refinement-corrected-premise-can-mask-existing-native-implementation]] — mirror-image failure: ticket *undersells* what exists. This one *oversells* what exists.
- [[todo-task-describes-predecessor-as-more-primitive-than-current-code]] — related "ticket's mental model of repo state is wrong" family, at TODO stage rather than backlog-refinement stage.
- `clickup-refinement.md` Phase 2 — this pattern is now called out there as a check to run before treating a migration/backfill ticket as legitimate scoped work.
