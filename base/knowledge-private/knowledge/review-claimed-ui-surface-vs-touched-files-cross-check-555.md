---
title: Cheap pre-filter for BACKEND-FLAG-UNCONSUMED-BY-FRONTEND — cross-check claimed UI surfaces against the PR's own touched-file list
source: JengoWork task 555 (SEO God, PR #679, "Add brand-vs-link authority risk check")
type: pattern
date_integrated: 2026-08-21
tags: [code-review, seo-god, frontend-consumption, dto-unconsumed, cheap-heuristic]
relevance_to_jengo: extends the existing BACKEND-FLAG-UNCONSUMED-BY-FRONTEND CHECK in the review dispatch protocol with a much cheaper first-pass filter
---

# Cheap pre-filter for BACKEND-FLAG-UNCONSUMED-BY-FRONTEND

## Core Claim

Before doing the expensive version of the BACKEND-FLAG-UNCONSUMED-BY-FRONTEND CHECK (grep every
frontend file for a DTO field name), do the cheap version first: when a task or a PR's own
comment/AGENT_PROGRESS entry names MULTIPLE distinct UI surfaces a feature should appear on (e.g.
"Surface in the technical audit report and dashboard"), diff the PR's own file list
(`gh pr view <N> --json files`) against those named surfaces. If the diff only touches frontend
files for ONE of the named surfaces, that mismatch alone is a strong, nearly-free predictor of a
missing consumer — confirm it with one targeted grep, don't need the full field-by-field sweep.

## Evidence

Task 555 (SEO God) asked for a brand-vs-link authority risk check "surfaced in the technical
audit report and dashboard" — two named surfaces, plus an explicit scope bullet "Dashboard/audit
UI card with quadrant visual." The PR's own comment (and its AGENT_PROGRESS.md entry) claimed:
"Shown as a new card on the Technical Audit page and on the SEO Health Dashboard summary
(DashboardSummaryDto.AuthorityRisk)."

`gh pr view 679 --json files` showed the PR's frontend diff touched exactly 2 files:
`frontend/src/pages/TechnicalAuditPage.tsx` and its test — zero touch on
`frontend/src/pages/SEODashboard.tsx` (confirmed, via `App.tsx` routing, to be the actual "SEO
Health Dashboard" page at `/seo-dashboard`). That one `--json files` call, cross-referenced
against the claim's own "and dashboard" clause, was enough to predict the gap before reading a
single line of frontend code. Confirming grep (`grep -rn "authorityrisk" -i frontend/src/`)
then showed zero hits outside TechnicalAuditPage — the backend correctly computes and returns
`DashboardSummaryDto.AuthorityRisk` (verified: `DashboardAggregatorService.ComputeAuthorityRiskAsync`
is real and wired into `GetDashboardAsync`), but `SEODashboard.tsx`'s own local `DashboardSummary`
TS interface never declares an `authorityRisk` field at all — unlike the sibling `outcomes` field
(added by a concurrently-merged task 551), which got its own dedicated `OutcomesPanel` card. That
asymmetry (one DTO field wired to a full panel, the other silently dropped) is the same tell the
existing BACKEND-FLAG-UNCONSUMED-BY-FRONTEND CHECK describes for a bug-fix field — this confirms
the pattern generalizes to a brand-new feature field, not just a bug-fix flag.

## Implications for Jengo

- When a task names N distinct UI surfaces (or a PR/AGENT_PROGRESS claims N surfaces), run
  `gh pr view <N> --json files` FIRST and bucket the files by surface before reading any code.
  A named surface with zero matching files in the diff is presumptively unimplemented — verify
  with a targeted grep for the DTO/field name, not a full manual read-through.
- This is strictly cheaper than the existing BACKEND-FLAG-UNCONSUMED-BY-FRONTEND CHECK's own
  method (grep every frontend file for the field name) when the number of claimed surfaces is
  small (2-3), because it uses information already fetched for the SCOPE CHECK step (file list)
  and needs no new tool call beyond the confirming grep.
- Don't stop at "the backend field exists and is correctly computed" — a correctly-computed,
  correctly-wired backend field with a false completion claim about its frontend surface is
  exactly as unfinished as one that was never computed at all, from the end user's perspective.
- A PR's own claim of "shown on X and Y" is exactly as much a claim-to-verify as any other
  self-reported completion claim (per the review protocol's general anti-sycophancy stance) —
  the specificity of naming two surfaces makes it feel more credible, not less falsifiable.

## Connections to Existing Knowledge

- Extends `knowledge/review-backend-flag-unconsumed-by-frontend-ui-fix-incomplete.md` (task
  869e876b5 / PR #643) — same failure class, applied here to a newly-added feature field rather
  than a bug-fix flag, and caught via a file-list diff instead of a field-name grep.
- Same PR also required a real 3-way non-overlapping merge conflict resolution against a
  concurrently-merged sibling task (551, outcome dashboard) touching the same
  `DashboardSummaryDto`/`DashboardAggregatorService.cs`/`AGENT_PROGRESS.md` files — a clean
  instance of the "combine both sides, don't pick one" resolution pattern already documented
  for non-overlapping DTO field additions.

## Actionable Takeaways

- Add "diff claimed UI surfaces against the PR's own file list" as a near-zero-cost first step
  whenever a task or PR claims multiple UI surfaces for one feature, before running the full
  per-field grep sweep.
