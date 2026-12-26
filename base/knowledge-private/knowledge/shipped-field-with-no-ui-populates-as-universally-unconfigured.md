---
title: A merged PR that adds a config field but no UI to set it demos as universally broken
source: JengoAGI task 869e8dgq6, PR #101 (testing-failed round on merged PR #40, 2026-08-22)
type: pattern
date_integrated: 2026-08-22
tags: [testing-failed, ui-gap, backup, jengo-agi, verification]
relevance_to_jengo: recurring failure shape across "add a feature with per-project config"
  tasks — the code review checklist that catches wrong logic doesn't catch "there's no way
  to reach this code path from the UI at all"
---

# A merged PR that adds a config field but no UI to set it demos as universally broken

## Core Claims

1. A PR can be fully correct (clean build, passing tests, a verified real disk write) and
   still ship a feature that is indistinguishable from broken on first live use, if the only
   way to populate the new config field is a raw API call nobody will think to make.
2. This is not a logic bug — grepping the merged code, re-running its tests, or re-verifying
   its I/O all correctly report "working as designed." The gap only shows up when a human
   actually opens the UI expecting to configure something and finds no control for it.
3. The PR's own follow-up note (if the implementer left one) is the earliest, cheapest signal
   — "none of the currently managed projects have a real DbPath set yet, and there's no UI
   field to add one, only a raw API call" was written into PR #40's own merge comment a full
   month before the testing-failed round confirmed it live.

## Key Concepts

- **Structural gap vs. logic bug**: a logic bug fails a test. A structural gap (missing UI
  for an already-correct backend) passes every test that only exercises the backend directly
  — the review checklist needs a "can a human actually reach this from the dashboard" pass,
  not just "does the code do what it claims."
- **Testing-failed as observability signal, not functional signal** (cf. the existing
  ITERATIVE-TESTING-FAILED checks in the TODO-dispatch prompt): "all applications say no
  automated backup" from a human tester is the same shape as "12,500 tokens but no page
  list visible" — the underlying mechanism works, but nothing in the product surface lets a
  human confirm or drive it.

## Architecture / Mechanism

`MonitoredProject.DbType/DbPath/DbConnectionString/UploadsPath` (Services/ProjectConfiguration.cs)
were added by PR #40 alongside `BackupService`, `GET /api/backups`, and a Backups tab. The
existing `PUT /api/projects/{listId}` endpoint already accepted every one of those fields —
the backend was never the gap. But the Backups tab only ever *read* `DbType` (for a pill) and
the Projects tab's inline-edit fields never included `dbPath`/`dbConnectionString`/
`uploadsPath` at all. Every managed project's `DbType` could be genuinely correct (SQLite for
a client Insights, PostgreSQL for IAM System / Trip Planner) while `DbPath`/
`DbConnectionString` stayed permanently null, because there was no way to write them from the
product surface a human actually uses.

## Two smaller gotchas found while fixing it

1. **Parsing a fixed-format timestamp back out of a filename by "last underscore" breaks when
   the timestamp itself contains an underscore.** `BuildDestPath` names files
   `<safeName>_<label>_<yyyyMMdd>_<HHmmss>.<ext>` — the timestamp is TWO underscore-delimited
   segments, not one. A `GetBackupFiles`-style reverse-parse that strips "everything after the
   last underscore" to isolate `<label>` gets `label_yyyyMMdd` instead of `label` (e.g.
   `"db_20260822"` instead of `"db"`). Fix: strip the LAST TWO segments specifically, not the
   last one. A scratch console harness with a real file on disk caught this immediately;
   nothing about the code review would have (it looked reasonable on inspection).
2. **A plain `<a href>` doesn't go through this app's `window.fetch` monkey-patch.**
   `wwwroot/index.html` rewrites every `fetch()` call to prepend `/jengo-agi` (so the SPA
   works both at `/` locally and behind IIS at `/jengo-agi` in production) — but that patch
   only touches `window.fetch`, not anchor navigation. A new download link built as a plain
   `/api/...` href would 404 in production while working fine in every local/dev check. The
   existing SignalR hub URL (`new signalR.HubConnectionBuilder().withUrl('/jengo-agi/dashboardHub')`)
   already hardcodes the same prefix for the same reason — that's the precedent to grep for
   before adding ANY new non-fetch URL construction in this file.

## Implications for Jengo

- When implementing a "per-project config" feature end-to-end, explicitly check: is every new
  writable field reachable from a UI control, or only from the API contract? If a field is
  API-only, say so plainly in the PR/ClickUp comment as a known gap rather than letting the
  Definition-of-Done checkbox ("each project has a known DB type") pass while the adjacent,
  unstated requirement ("...and someone can set it") silently fails.
- When verifying a UI change headlessly (this session used a mocked static-file server, not
  the real backend — booting a second live jengo-agi instance is unsafe on this host, see
  [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]]), remember the
  fetch-prefix monkey-patch: a mock server must answer on `/jengo-agi/api/...`, not just
  `/api/...`, or the app renders as if every load failed.
- Don't stop at "did I set a value for this field" when the value is a live production secret
  — the safer default is to build the UI that lets a human set it, not to
  spend the session's own irreversibility budget writing a live credential into a running
  orchestrator's config from an unrelated ClickUp task.

## Connections to Existing Knowledge

- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — same
  "don't boot a second live jengo-agi" constraint, same ProjectReference-console-harness
  verification style, reused directly in this session.
- [[seo-god-page-assembly-orchestrator-566-pr671-review]] and the "opt-in-wiring-gap pattern"
  memory cluster (a client Undo/ChangeDetailsModal bundles) — the same family of bug: a field
  or bundle exists and is technically wired on one side, but nothing on the other side ever
  populates or consumes it.

## Actionable Takeaways

- Add "is every new config field reachable from a UI control, not just the API" to the
  mental checklist for any task that adds per-entity configuration alongside a dashboard tab.
- When reverse-parsing a filename built from a fixed `DateTime` format string, count the
  literal separator characters IN the format string itself (`yyyyMMdd_HHmmss` has one) before
  assuming a naming convention has exactly one variable segment.
- Grep for an existing hardcoded path-prefix precedent (e.g. `'/jengo-agi'`) before adding
  any new non-`fetch()` URL construction in a SPA that proxies its own path at deploy time.
