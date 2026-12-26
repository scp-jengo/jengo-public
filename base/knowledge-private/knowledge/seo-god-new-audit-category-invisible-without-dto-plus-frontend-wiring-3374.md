---
title: SEO God — a new AuditCategory is invisible on the Technical Audit dashboard unless BOTH the controller DTO and the frontend CATEGORIES whitelist are updated
source: task 3374 (JengoWork board 5), review of PR #881
type: pattern
date_integrated: 2026-09-17
tags: [seo-god, technical-audit, review, frontend, dto, audit-category]
relevance_to_jengo: every new Technical Audit checker task risks shipping a warning that a customer/reviewer can never actually see, despite green tests and a correct checker implementation.
---

# SEO God Technical Audit — new AuditCategory needs backend DTO wiring AND frontend wiring, not just checker registration

## Core Claims

1. Adding a new `IAuditChecker` + `AuditCategory` enum member + `AuditRun.<Name>Score` property is
   NOT sufficient for that checker's warnings to ever appear on the product's Technical Audit
   dashboard. Two more, easy-to-miss wiring points exist:
   - `backend/SEOGod.API/Controllers/TechnicalAuditController.cs`'s `ToResultsDto` (the main
     `/results` endpoint mapper) and `GetHistory` (the `/history` endpoint) both hand-maintain an
     explicit whitelist of `*Score` fields as an anonymous-object literal — a new category's score
     property on `AuditRun` is silently dropped from the API response unless added here too.
   - `frontend/src/pages/TechnicalAuditPage.tsx`'s `CATEGORIES` array is the ONLY thing that
     drives both the tab list and the `tabIssues = results?.issues.filter(i => i.category ===
     activeTab)` filter. `activeTab`'s type (`CategoryKey`) is derived from this exact array, so a
     category absent from it can never be selected — the issues for that category still arrive in
     the API's raw `issues` array (which IS unfiltered), but there is no way to view them anywhere
     in the UI, no tab, no score column, no fix button.
2. Every one of the 12 pre-existing `AuditCategory` values has a `CATEGORIES` entry — confirmed on
   `MetaTags`/`SocialShareImages`, the two sibling checkers (tasks 746/3373) that merged the same
   day as this one. This is an established, consistent convention: every checker PR to date
   included its own frontend tab.
3. Task 3374's own "Technical notes" section named only `Repo C:\projects\seo-god\backend` as the
   location, which reads as (and was implemented as) backend-only scope — the task's Done-when
   criteria ("Locale checker warns... naming all 4 values") are checker-level correctness claims
   that unit tests can and did verify, so the omission passed a green test suite (1071/1071,
   1083/1083) cleanly. The gap only surfaces by tracing the live consumer path (grep the frontend
   for the score field name / the new category string), not by reading the backend diff in
   isolation.

## Architecture / Mechanism

`TechnicalAuditService.RunAsync` iterates every DI-registered `IAuditChecker` (correct, generic —
no wiring gap there) and persists both `AuditIssue` rows (all categories, unfiltered) and the
per-category `AuditRun.<Name>Score` properties. The gap is entirely downstream of that, at the two
hand-maintained whitelists:

- `TechnicalAuditController.ToResultsDto`/`GetHistory`: anonymous-object DTO mappers, one field per
  category, added by hand for each new category.
- `TechnicalAuditPage.tsx`'s `CATEGORIES` const: `{ key, label, Icon }` tuples, also one per
  category, also added by hand. `scoreKeyByCategory` and the `AuditResults` TS interface need the
  matching new field/entry too, though these are lower-severity (missing a TS interface field is a
  silent no-op, not a runtime error, since the object is only read via known keys).

## Implications for Jengo

Whenever reviewing (or implementing) a new Technical Audit checker task:

- Confirm `TechnicalAuditController.cs`'s `ToResultsDto` explicitly maps the new
  `AuditRun.<Name>Score` property — grep the file for the new property name; zero hits is the
  finding.
- Confirm `TechnicalAuditPage.tsx`'s `CATEGORIES` array has an entry for the new `AuditCategory`
  value — grep the file for the new category's string literal; zero hits means the checker's
  issues, however correct, are permanently unreachable from the product UI.
- Do not read a checker task's "Technical notes" naming only the backend repo path as license to
  skip this check — that phrasing describes where the CHECKER LOGIC lives, not the full scope of
  what "the warning appears" (a Done-when/How-to-test phrase nearly every one of these tasks uses)
  actually requires.

## Connections to Existing Knowledge

- [[seo-god-auditcategory-enum-collision-hotspot-3356]] — documents the OTHER shared-resource trap
  in this same feature area (two sibling PRs picking the same enum ordinal). That doc's own
  "Update 2026-09-17" section already notes `TechnicalAuditPage.tsx` needs "both sides' new
  lucide-react icon import" for the sibling tasks that DID wire their frontend correctly — this
  doc is the complementary case: the one sibling task (3374) that DIDN'T, and the concrete
  DTO-mapper gap on top of the missing tab.
- General pattern: `BACKEND-FLAG-UNCONSUMED-BY-FRONTEND CHECK` in the review protocol (task
  869e876b5 / PR #643 precedent) — this is a fresh, repo-specific confirmed instance of that same
  shape.

## Actionable Takeaways

- Reviewing a Technical Audit checker PR: grep both whitelist files for the new category/score
  name before approving, every time — this is now a THIRD occurrence of a Technical-Audit-feature
  wiring gap in one week (enum collision x2, this DTO/frontend gap x1), confirming the feature
  area is generally under-guarded against exactly this class of easy-to-miss, test-invisible
  omission.
- Sent PR #881 back CHANGES REQUESTED with the 4 exact file:line fixes rather than merging with a
  follow-up note — unlike the ORTHOGONAL-DEFERRED-DECISION-style precedents elsewhere in the
  review protocol, there is no partial-credit path here: the two new checkers' warnings are
  totally unreachable by a human today, and the task's own explicit acceptance criteria are about
  a warning "appearing," not just being computed.
