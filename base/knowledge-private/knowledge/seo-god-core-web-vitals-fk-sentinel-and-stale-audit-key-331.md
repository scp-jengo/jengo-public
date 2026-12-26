---
title: Core Web Vitals bounce-back — int sentinel colliding with a real FK, and a stale Lighthouse audit key
source: task 331 (SEO God, JengoWork board 5), PR #829
type: pattern
date_integrated: 2026-09-03
tags: [ef-core, foreign-key, sentinel-value, google-pagespeed, lighthouse, seo-god]
relevance_to_jengo: two reusable, structurally distinct bug patterns caught while fixing a
  task that had already round-tripped through implement -> merge -> live QA -> bounced back
  to todo once with 4 concrete bugs (one of the 4 had already been fixed by a sibling task's
  PR before this session started).
---

# Core Web Vitals bounce-back — int sentinel colliding with a real FK, and a stale Lighthouse audit key

## Core Claims

1. Using a numeric sentinel (`0`) to mean "no related row" on a column that has a REAL
   foreign-key constraint to a table whose primary key never contains that value is a
   silent, deterministic `SaveChangesAsync` failure — it always throws, on every write,
   with no code path that could ever succeed. It is not a race condition or an edge case.
2. A wrapper around a third-party API (Google PageSpeed / Lighthouse) that reads a
   specific JSON key from the response can go permanently stale the moment the upstream
   API evolves that key's name, with zero error signal — the code just always gets `null`
   for that one field, forever, and nothing in the response shape changes to reveal it.
3. Both bugs were introduced at initial implementation and passed unit/integration tests
   AND an early manual "PASS" QA round, because none of those checks exercised the
   specific code path (an EF InMemory test provider silently ignores FK violations; the
   local-dev PageSpeed API call 503'd before ever reaching the JSON-parsing branch,
   masking the field being permanently null). Only a live-production QA pass against the
   real API and a real save actually caught them.

## Key Concepts

- **FK-sentinel collision**: a common footgun where `0` (or `-1`) is chosen to mean "not
  applicable" for an `int` column that also carries a real foreign key. It "looks" like a
  reasonable convention (0 = default `int`, `0 = false`, etc.) but silently assumes the
  referenced table's primary key can be 0 — false for any auto-increment/identity PK. The
  fix is always to make the column nullable and use `null` as the sentinel; SQL FK
  constraints already treat `NULL` as automatically satisfying referential integrity.
- **Stale experimental API key**: Google's PageSpeed Insights API exposed Interaction to
  Next Paint under `experimental-interaction-to-next-paint` before INP became an official,
  stable Core Web Vital (March 2024). Current API responses use the plain
  `interaction-to-next-paint` key. Code written against the old key silently gets nothing
  back for that field forever — this is a general risk pattern for any wrapper written
  against an "experimental"/"preview" named field in a third-party API.

## Architecture / Mechanism

`CoreWebVitals.PageId` (int, non-nullable) had a migration-level `FK_CoreWebVitals_Pages_PageId`
constraint to `Pages(Id)`. The website-level ("homepage") vitals endpoint stored
`vitals.PageId = 0` as a "not tied to a specific page" sentinel. No `Pages` row can ever have
`Id = 0` (SQL Server/SQLite identity columns start at 1), so every save on that code path threw
a `DbUpdateException`, caught by a generic `catch (Exception ex) => StatusCode(500, ...)`.

`CoreWebVitalsService.FetchVitalsAsync` read
`audits.TryGetProperty("experimental-interaction-to-next-paint", ...)`. Real PageSpeed API
responses (confirmed via the actual endpoint, `runPagespeed?...&strategy=mobile`) now only ever
populate `audits["interaction-to-next-paint"]`, so `vitals.INP` was always `null`, even though
the field existed correctly end-to-end (model, migration, DTO, frontend rendering) — only the
extraction step was reading the wrong key.

## Implications for Jengo

- When reviewing/writing any EF Core entity where an `int` FK column needs an "N/A" state,
  default to `int?` + `null` sentinel, never `0`/`-1` + a non-nullable column. Grep sibling
  entities in the same codebase for the same anti-pattern when one instance is found — it is
  a design decision made once and often copy-pasted (worth an explicit sweep if time allows,
  not done in this session since it was out of the task's scope).
- When wrapping any third-party API field whose real-world source (Lighthouse audits,
  ad-platform reporting APIs, etc.) uses an `experimental-`/`preview-`/`beta-` prefixed key
  name, treat that prefix as a maintenance liability from day one: check whether the
  underlying spec has since stabilized (INP graduated from experimental to a stable Core
  Web Vital in March 2024), and read BOTH the current and the legacy key name defensively
  (current first, old as fallback) rather than assuming a prefix that was accurate at
  write-time stays accurate.
- Both bugs are structurally silent: no test suite catches an EF InMemory FK violation
  (the provider doesn't enforce FK constraints at all — use a real SQLite in-memory
  connection via `Microsoft.Data.Sqlite` + `EnsureCreated()` for any test that needs to
  prove a real FK constraint doesn't fire), and a stale JSON key produces a "successful"
  response with one field quietly always null. When a task's DoD mentions FK-scoped
  columns or third-party JSON field extraction specifically, assume "it built and the
  happy-path test passed" is insufficient signal on its own.

## Connections to Existing Knowledge

- Sibling of the general "verify against a real relational provider, not EF InMemory"
  lesson already present in several a client-platform migration-chain knowledge docs
  (`ef-core-migrations-no-live-connection-in-up-method.md`,
  `ef-migration-full-chain-run-batches-transactions-hides-earlier-fix-on-later-failure.md`)
  — same root cause class (EF Core relational-only behavior not visible under
  InMemory/design-time assumptions), different specific bug.
- Task 331 itself is documented across many prior `seo-god-*` knowledge notes (see
  MEMORY.md index) — this note closes out the final round of that task's 2026-08-26 QA
  bounce; the 4th bug from that round (SEODashboard `.toFixed` crash) was already fixed
  by a sibling task's PR (#743, task 348) before this session started, confirming the
  "check merged sibling PRs before re-implementing" step in the TODO-dispatch protocol
  earns its keep even within the same feature area across different task IDs.

## Actionable Takeaways

- Reflexively make any EF Core FK-backed `int` column nullable rather than reaching for
  a numeric sentinel, in both new code and code review.
- When wrapping a third-party API, grep both the code and the API's current official docs
  for any `experimental-`/`beta-`/`preview-` prefixed field name used as a permanent
  extraction key — flag it for a periodic re-check rather than a write-once assumption.
