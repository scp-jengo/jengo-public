---
title: jengo-agi MonitoredProject.ListId is a load-bearing primary key — a blank value 404s every save, not just new fields
source: task 1308, PR #140, <github-org>/jengo-agi
type: discovery
date_integrated: 2026-09-03
tags: [jengo-agi, project-configuration, save-path-bug, data-invariant, self-heal]
relevance_to_jengo: sibling of jengo-agi-updateprojectfull-whitelist-drops-new-fields-1144.md — a second, independent way the Projects-tab Save button can be structurally broken for a specific project, this time at the routing layer rather than the field-copy layer.
---

# jengo-agi MonitoredProject.ListId must never be blank (task 1308)

## Core Claims

1. `MonitoredProject.ListId` is jengo-agi's own primary key for every `/api/projects/{listId}/…` route — deploy, backup, version-check, delete, and critically the Projects-tab Save button itself (`saveProject(p)` in `wwwroot/index.html` builds `PUT /api/projects/${p.listId}`).
2. `POST /api/projects` (`Program.cs`) already enforces this invariant for brand-new JengoWork-only projects: if `ListId` is blank it backfills `project.ListId = project.JengoWorkListId!` before calling `AddProject`. This fallback only runs at creation time.
3. A project that predates this invariant (or was edited directly in the JSON config, bypassing `POST /api/projects` entirely) can have a blank `ListId` in the live config with no error anywhere — `GetConfiguration()`/`GET /api/projects` returns it fine, it just can't be saved. `PUT /api/projects/` (empty route segment) 404s before the request body is even read, so this breaks the Save button for **every field** on that project's card, not just a newly added one.
4. Confirmed live: `TaskManager` was the only project (of 49) in the deployed `project-configuration.json` with `ListId: ""` — found incidentally while populating DoR/DoD text for task 1144's own follow-up (round 4), not from a symptom report.
5. Fix: `ProjectConfigurationService.BackfillKnownUrls()` (already an existing startup self-heal pass — see its docstring, it fills ClickUp/GitHub/HealthCheckUrl from derivable sources) now also backfills `ListId` from `JengoWorkListId` when blank, placed as the FIRST check in its per-project loop since the URL/GitHub lookups later in the same loop key off `ListId` too.

## Key Concepts

- **Invariant enforced at one write path only**: `POST /api/projects` guarantees `ListId` is non-blank for anything created through it, but that guarantee has no reach over rows that entered the config a different way (manual JSON edit, a pre-invariant creation path, a future import script). A per-field validation check would catch this at write time; nothing here validates the invariant on load.
- **Startup self-heal as the general fix for this class of gap**: rather than a one-off data patch (editing TaskManager's row in the live JSON), the fix lives in the same `BackfillKnownUrls()` pass that already exists for exactly this purpose — filling in derivable-but-missing data on every app start, so ANY future project that ends up with a blank `ListId` heals automatically instead of needing a human to notice and hand-edit JSON again.

## Key Relations

- Sibling of `jengo-agi-updateprojectfull-whitelist-drops-new-fields-1144.md`: both are ways the Projects-tab Save button silently doesn't work for a specific project/field. That one is a field-copy whitelist gap (`UpdateProjectFull` drops a field the wire format carries fine); this one is a routing gap (the URL itself is malformed before the field-copy layer is ever reached). Different layers, same user-visible symptom ("Save doesn't work"), both found while working the same parent task (1144)'s own DoR/DoD population.
- Confirms `jengo-agi-per-project-config-extension-point-1144.md`'s claim that `PUT /api/projects/{listId}` "deserializes straight into MonitoredProject, no backend mapping needed" is true for the JSON layer but says nothing about the ROUTE itself being reachable — a third precondition (non-blank `ListId`) sits even earlier than either the whitelist-copy or the deserialization step.

## Implications for Jengo

- Any project added to `project-configuration.json` other than through `POST /api/projects` (manual edit, future migration/import script, a bulk seed) must independently satisfy `ListId != ""` — there's no schema-level guard, only this startup backfill, which only helps when `JengoWorkListId` is set (a ClickUp-only project with a genuinely missing `ListId` would need a different fallback, since there'd be no other id to promote).
- When adding a new `MonitoredProject` field or write path in the future, check both: (a) `UpdateProjectFull`'s copy-list (per the 1144 gotcha) AND (b) whether the new path can ever leave `ListId` blank.

## Connections to Existing Knowledge

- `jengo-agi-updateprojectfull-whitelist-drops-new-fields-1144.md` — sibling save-path gap, same parent task's data-population work.
- `jengo-agi-per-project-config-extension-point-1144.md` — names the extension point this bug sits upstream of.

## Actionable Takeaways

- Fixed via `BackfillKnownUrls()` (PR #140): blank `ListId` self-heals from `JengoWorkListId` at every app start, ahead of the existing URL/GitHub-default lookups in the same loop.
- Added a regression fixture + 3 assertions to `tools/KnownProjectContextHarness` (a blank-`ListId` project with `JengoWorkListId: "42"`, asserting it becomes reachable via `GetProject("42")` after construction) so this can't silently regress the way the DoR/DoD whitelist gap almost did.
