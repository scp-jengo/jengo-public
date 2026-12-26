---
title: Verifying jengo-agi service logic via a ProjectReference console harness, and a pre-existing backup filename collision it surfaced
source: JengoWork task 473 (Flag projects with no automatic backup coverage), PR #95
type: pattern
date_integrated: 2026-08-18
tags: [jengo-agi, verification, review, backup-service, headless-testing]
relevance_to_jengo: refines the existing jengo-agi-isolated-harness-verify-without-booting-live-orchestrator pattern to a lighter-weight variant, and documents a real narrow bug found by using it
---

# Verifying jengo-agi backend logic without booting the app at all

## Core Claims

1. jengo-agi cannot be safely re-booted as a full second process for review verification even
   with `Backup:SchedulerEnabled=false`/`Vault:Enabled=false`/etc. env overrides — the app's own
   `OrchestrationService.ExecuteAsync` startup path (merging `DefaultProjects.GetAll()` into a
   possibly-empty `configuration.json`) is fragile enough that a *minimal* config
   (`{"boards":[],"statuses":[]}`) makes the whole host crash at startup with an opaque
   `"The format of value '' is invalid."` (root cause not identified — happens after "Loaded
   configuration for N projects" prints, inside the same BackgroundService, before the try/catch
   around `app.RunAsync` can do more than print `ex.Message`; no stack trace surfaces). This is
   independent of the reviewed PR's own files (none of which touch `OrchestrationService.cs`).
2. An even lighter-weight alternative to standing up a full Kestrel harness (see
   `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md`) exists for changes
   scoped to plain C# service classes with no HTTP/hosted-service dependency at all: a throwaway
   **console** project (`dotnet new console`, `TargetFramework=net9.0-windows` to match
   `UseWindowsForms`) with a single `<ProjectReference>` to `JengoAGI.csproj`. Even though that
   project is `OutputType=WinExe`, .NET SDK-style builds still emit `JengoAGI.dll` alongside the
   apphost `.exe`, so referencing it as a library works with zero source changes on either side.
3. `ProjectConfigurationService(ILogger<T>)` and `BackupService(ILogger<T>, ProjectConfigurationService, IConfiguration)`
   both have narrow constructors with no other DI dependencies — instantiate them directly with
   `NullLogger<T>.Instance` and an in-memory `IConfigurationBuilder`. Critically, override
   `Backup:RootPath` to a scratch temp directory — its default is `C:\deployed\backups`, the
   REAL production backup destination, and a naive harness run would write real zip/db files
   there.
4. This harness caught a real, reproducible, pre-existing bug in `BackupService.BuildDestPath`:
   its destination filename uses second-precision (`yyyyMMdd_HHmmss`) timestamps with no
   uniqueness guard. Two `BackupProjectAsync` calls for the same project+source landing within
   the same wall-clock second throw `IOException`/`InvalidOperationException: The file '...'
   already exists.` — confirmed live by calling "Backup now" equivalent twice in a row on a tiny
   scratch project (both calls completed within the same second). This exists identically in the
   pre-PR code (same second-precision naming, just without the new `label` segment) — task 473's
   PR did not introduce it, and its own multi-source model doesn't self-collide (`db`/`uploads`
   get different filenames within one call). Narrow, fails safe (surfaces as a visible
   `LastError`, not a silently-wrong `Covered=true`), out of that ticket's explicit scope — noted
   as a non-blocking follow-up in the merge comment rather than a CHANGES REQUESTED finding.

## Implications for Jengo

- When a review needs live-executed evidence for jengo-agi's own service logic and the change
  doesn't touch HTTP routing/hosted-service wiring, skip both "boot the real app" and the
  heavier "copy files into a scratch `dotnet new web`" harness from the existing pattern —
  reach for the ProjectReference console harness first. It's the cheapest correct level of
  verification: exercises the REAL compiled classes (not a re-implementation), with zero risk
  of colliding with the live orchestrator's real ClickUp/JengoWork polling or writing into the
  real `C:\deployed\backups`.
- Any future task that touches `BackupService.BuildDestPath` should add a uniqueness suffix
  (a short GUID segment, or millisecond precision, or a retry-with-incrementing-counter) —
  flagging this here so it isn't rediscovered as "surprising" in a future review.
- Don't spend more than one attempt debugging an unrelated jengo-agi startup crash surfaced
  incidentally while building a verification harness for a different PR — note it here and move
  to the lighter-weight harness instead of chasing root cause on a file the PR under review never
  touched.

## Connections to Existing Knowledge

- Refines `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` (the
  `dotnet new web` + copied files + curl/Playwright variant) — that pattern is still correct for
  HTTP-routing-shaped changes; this is the lighter sibling for pure-service-class changes.
- Same family as `headless-verify-internal-startup-migration-via-projectreference-console-harness.md`
  different specific constructor shape.

## Actionable Takeaways

- Default to the ProjectReference-console-harness first for any jengo-agi service-class-only
  review; escalate to the full Kestrel harness only when HTTP routing or SignalR is actually
  under test.
- Always override `Backup:RootPath` (or any similarly production-pointing default path) to a
  scratch directory before invoking `BackupService` outside the real app.
- File a small follow-up task for the `BuildDestPath` filename-collision gap if repeated
  same-second manual "Backup now" clicks ever turn out to matter in practice; not urgent today.

## Update 2026-08-18 — root cause of the startup crash identified (sibling task)

The "open question" in Core Claim 1 above is answered: JengoWork task 475 / PR #96 (opened same
day, independently) root-caused this exact crash. It is NOT specific to a minimal/empty
`configuration.json` — it's the checked-in `appsettings.json`'s empty `"ClickUp":{"ApiKey":""}`
default. `ClickUpMonitor`'s constructor does `HttpHeaders.Add("Authorization", apiKey)` with no
empty-string guard (only a `?? throw` for a genuinely *missing* key) — `HttpHeaders.Add` throws
`FormatException: The format of value '' is invalid.` for an empty value, during DI construction,
before any hosted service or app.RunAsync try/catch ever gets a chance to log a real stack trace.
PR #96 also found two more copies of the identical bug (`ClickUpFolderScanner`,
`OrchestrationService`) masked behind the first by DI construction order, upgrading
`Program.cs`'s two `app.RunAsync` catch blocks from `ex.Message` to `ex.ToString()` (permanent)
is what surfaced them. Confirms this session's Vault-disable env override was irrelevant — the
crash reproduces with the checked-in blank key alone, independent of Vault. Not acted on in this
task 473 review session (different task, different PR, correctly left to task 475's own review
per cross-task scope discipline) — noted here purely so this doc doesn't keep listing it as
unexplained.
