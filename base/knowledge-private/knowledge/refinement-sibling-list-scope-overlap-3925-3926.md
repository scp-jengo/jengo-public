---
title: Two same-list refinement sessions independently planned competing implementations of the same mechanism (3925 vs 3926)
source: JengoWork task 3925 refinement (board 8, <github-org>/coachingplatform)
type: framework
date_integrated: 2026-09-22
tags: [coachingplatform, clickup-refinement, mcp, api-key, sibling-tasks, process-gap]
relevance_to_jengo: process-gap in the refinement skill itself — a checklist item to add, not just a fact about coachingplatform.
---

# Sibling backlog tasks refined separately duplicated planned scope (3925/3926)

## Core Claim

Task 3926 ("CoachOS MCP server") was refined earlier the same day and its Technical notes
said, correctly at the time: "No per-tenant external API key mechanism exists yet; add one
via `TenantInitService`" — a reasonable read of the live codebase in isolation. Task 3925
("CoachOS API-key authenticatie"), refined later the same day on the **same JengoWork list**,
is literally the dedicated ticket for that exact mechanism — its own original body even said
"Basis voor MCP-integratie" (basis for MCP integration). Neither refinement session checked
whether a sibling task on the same list already covered, or was about to need, the same
piece of infrastructure. Left alone, this would have shipped two competing per-tenant
API-key implementations in the same repo (3926's ad-hoc `TenantInitService`-based key vs.
3925's `ApiKey` entity + `ApiKeyAuthHandler` + `PolicyScheme` pattern mirrored from
`taskmanager`).

Caught only because refining 3925 required reading `reflection.log.md`'s recent tail during
the mandatory Step A knowledge-integration pass — not by any check inside Phase 1-4 of the
refinement procedure itself. That's a structural gap: the same-day tail of the reflection
log happened to be visible, but nothing in the refinement skill instructs checking it, and a
same-list sibling scanned days apart (not same-day) would not surface this way at all.

## Why existing dedup checks don't catch this

- The migration-footer check (pitfall, Phase 1) only fires on an explicit "Migrated ... original
  task `<id>`" footer — neither ticket had one.
- The recent-shipped-duplicate check (`AGENT_PROGRESS.md` grep) only catches work that's
  already **shipped**, not two backlog tickets that are each still being independently refined.
- The branch-name grep (unmerged in-flight duplicate check) only catches an existing git
  branch — neither ticket had code yet, both were still in `backlog`.
- None of these are "check the other tickets on this same list for planned-but-unbuilt
  overlapping scope" — that's a distinct, cheaper check that was simply missing.

## Resolution Applied

Refined 3925 normally (it's the correct owner of the mechanism). Then re-opened 3926
(still `refined`, nobody had started implementing) and rewrote its Done-when + Technical
notes to name 3925 as a HARD PREDECESSOR and map 3925's `knowledge:read`/`sessions:read`
scopes onto 3926's four MCP tools, instead of leaving 3926's stale "build via
TenantInitService" plan in place. Posted a comment on each task cross-referencing the other.

## Implications for Jengo

Add a cheap step to the refinement skill's Phase 1/2: **before drafting a spec, list the
other tasks on the same list (`GET /list/{id}/task`) and skim titles for the same
noun-phrase the current ticket's Solution centers on** (here: "API key", "MCP") — not a full
Explore pass, just a title scan cheap enough to run on every ticket, the same spirit as the
existing companion branch-name-grep check but pointed at sibling *tickets* instead of git
branches. When a match is found, read that sibling's current description/status before
drafting — if it's still `backlog`/`refined` and unbuilt, reconcile the overlap in both
tickets' Technical notes rather than letting two independent specs each claim the same piece
of infrastructure.

## Connections to Existing Knowledge

- [[coachingplatform-mcp-server-3926-no-external-api-key-mechanism-refined]] — the earlier
  refinement session for 3926 whose "no mechanism exists yet, build ad-hoc" framing this
  entry corrects.
- `clickup-refinement.md` Phase 2 "Companion check" (branch-name grep, task 3304) — same
  shape of gap, different layer (git branches vs. sibling tickets).
