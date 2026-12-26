---
name: jengo-agi-clickup-poller-retired-task3073-intake-dispatch-mismatch-3555
description: jengo-agi's ClickUp.com poller was fully retired by task 3073 — JengoWork is now the ONLY task source the orchestrator reads. Any code path still writing to real ClickUp.com (not just the intake default-list case) creates tasks nothing but a human can see.
metadata:
  type: project
---

## Finding (task 3555 refinement, 2026-09-16)

jengo-agi's `POST /api/intake/task` (`TaskIntakeService.CreateTaskAsync`) always creates tasks on
real ClickUp.com (`https://api.clickup.com/api/v2/list/{listId}/task`, `ClickUp:ApiKey`).
`POST /api/tasks/dispatch` only ever looks tasks up via `JengoWorkMonitor.GetTaskDetailsAsync`,
which only GETs `{JengoWork:BaseUrl}/api/v2/task/{taskId}` (tasks.a client project.com). No fallback
either direction.

The bug report that reached refinement assumed this was mainly a *default-list* problem (the
default intake list falls back to a disabled `ClickUp:ListIds[0]` board). Investigation found it's
bigger: **task 3073 removed the ClickUp poller from jengo-agi entirely** — `OrchestrationService.cs`
("`[Task 3073] The ClickUp worker is gone; JengoWork is the only task source.`") and
`JengoWorkMonitor.cs`'s own class doc confirm this. So a task created on real ClickUp.com is not
just invisible to `/api/tasks/dispatch` — it's invisible to the ENTIRE orchestrator (scheduled
poller included). Only a human looking directly at app.clickup.com ever sees it.

`VersionTrackingService.EnsureGapTaskAsync` still intentionally creates gap tasks on
`project.ListId` (real ClickUp.com), which is fine as a human-visible notification but does NOT
get picked up automatically by anything anymore either — worth knowing before assuming that path
still drives autonomous pickup.

## Reusable technique: probe a suspected-missing API endpoint with an empty-body POST

To confirm JengoWork already exposes a ClickUp-v2-shaped create-task endpoint (needed to scope the
fix) without creating any real task: `curl -X POST` with an empty JSON body (`{}`) to the candidate
URL. **400 with a field-validation error = the endpoint exists** (server got far enough to validate
the payload); **404 = it doesn't**. Confirmed: `POST <internal-url>`
returned `400 {"errors":{"Name":["The Name field is required."]}}` — proves the endpoint exists and
expects the same `name`/`description`/`status`/`tags` shape `TaskIntakeService.CreateTaskAsync`
already builds for real ClickUp.com. Cheap, safe, no cleanup needed — reuse this whenever refining
or reviewing a "does system X already support Y" question before proposing new infrastructure.

## How to apply

Before assuming any jengo-agi code path still relies on real ClickUp.com polling, grep for
`[Task 3073]` — it marks every place the ClickUp worker's removal already touched. A ClickUp.com
list id (`MonitoredProject.ListId`) and a JengoWork board id (`MonitoredProject.JengoWorkListId`)
are different small-integer-vs-big-integer id spaces that must never be passed to the wrong API —
`ProjectConfigurationService.GetProjectForBoard` already disambiguates by `source`, mirror that
pattern for any new write path.

See also [[jengo-agi-intake-dispatch-real-clickup-vs-jengowork-mismatch-3152]] (the originating
Sinema task 3152 finding this bug report was written from).

## Update 2026-09-24 (task 474): the in-process ClickUp.com callers are a list worth auditing

`TaskIntakeService.CreateTaskAsync(request, project.ListId)` (real ClickUp.com) is still called by `VersionTrackingService`, `AutoDeployService`, `SecurityScanService` (fixed in PR #213, now `ReportsToJengoWork` -> `CreateJengoWorkTaskAsync`) and, as fallback only, `BranchReconciliationService` (which already routes to `project.JengoWorkListId` first - copy that gate). 29 of 60 projects in `C:\deployed\jengo-agi\project-configuration.json` are `TaskSource: jengowork`, and many have a slug `ListId`, so the ClickUp call cannot even succeed for them. VersionTracking + AutoDeploy filed as JengoWork task 4091. Audit command: `git grep -n "CreateTaskAsync" -- '*.cs'` and check each hit for a JengoWork branch.
