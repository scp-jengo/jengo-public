---
title: jengo-agi backup visibility gap — refined as task 473
date: 2026-08-18
tags: [jengo-agi, backups, dashboard, refinement]
---

## Pattern: a working mechanism with no alerting is functionally invisible

PR #40 (task 869e8dgq6, merged 2026-07-23) shipped a real, tested backup mechanism in
jengo-agi: `BackupService` (SQLite `VACUUM INTO`, Postgres `pg_dump`, SQL Server
`BACKUP DATABASE`, files-zip fallback), `BackupSchedulerService` (hourly, throttled),
and a Backups tab in the dashboard (`GET /api/backups`, `POST /api/projects/{id}/backup`).

Confirmed still true 26 days later (2026-08-18): **none** of the actively managed
projects had a database path or connection string
set in the default project configuration. Nobody had
noticed, because the failure mode renders as quiet grey text:

- `wwwroot/index.html` Backups tab: unconfigured/never-backed-up projects show
  `"Not configured"` / `"No backup yet"` in muted grey (`color:#7d8aa3`) — visually
  identical in weight to a normal idle state, not an error.
- The Backups nav-tab badge is hard-coded `badge: 0` (line ~1419) — never reflects the
  real gap count, unlike the Inbox tab's badge, which already does exactly this
  (`inboxUnread.value`).
- `BackupSchedulerService.RunDueBackupsAsync()` silently `.Where(BackupService.IsConfigured)`
  filters out unconfigured projects — no log warning, no surfaced error, nothing.

**The generalizable insight:** a feature can be fully built and tested and still fail
its purpose if the "this isn't working" state is rendered with the same visual/alerting
weight as "nothing to report." A human doesn't scan every tab looking for grey text that
might secretly mean "you are unprotected." Any dashboard feature whose job is to catch a
silent failure (backups, health checks, version drift) needs its *own* non-zero-by-default
signal (badge count, red state) proportional to the actual risk, not just a passive log
line buried in a tab nobody opens.

## Second gap found: no "user-uploaded/generated files" backup concept exists

The task that surfaced this (JengoWork 473) asked specifically about backing up "database
and user uploaded/generated files." The codebase currently has **no field or code path**
for a project's uploads/content directory at all — only:
- `DbPath`/`DbConnectionString` (the database), and
- `PublishTargetPath` (the *deployed app binaries* directory, zipped as a DbType=None
  fallback) — this is not user content, it's the app's own deploy target.

Refined into task 473's scope as a new optional `UploadsPath` field on `MonitoredProject`,
mirroring the existing `DbPath` pattern exactly, with `BackupService` extended to zip it
on the same schedule, and "covered" redefined as *all* configured sources (DB + uploads)
having a successful backup, not just one.

## Reuse

Before refining or reviewing any jengo-agi dashboard-visibility ticket, check whether the
underlying data/mechanism already exists (`GET /api/backups`, `GetSummaries()`, etc.) —
the gap is very often in *surfacing* the state loudly enough, not in the state itself. See
[[jengo-agi-backups-shipped-but-unconfigured-for-real-projects]] (harness memory) for the
original PR #40 finding this extends.
