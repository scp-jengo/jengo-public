---
title: jengo-agi dual-TaskSource services must wire BOTH ClickUpMonitor and JengoWorkMonitor status checks, not just one
source: PR #159 review (task 2182, <github-org>/jengo-agi, 2026-09-07)
type: pattern
date_integrated: 2026-09-07
tags: [jengo-agi, code-review, dual-task-source, dedup, silent-bug, twin-path]
relevance_to_jengo: jengo-agi is the orchestrator's own codebase and supports two parallel task backends (ClickUp legacy, JengoWork current) via MonitoredProject.TaskSource/UsesJengoWork/UsesClickUp. Any new scheduler/dedupe service that needs a live task-status read is a candidate for this exact gap, and today's live config (100% TaskSource=jengowork/both) means the gap is invisible to any manual smoke test or isolated harness run against the real fleet.
---

# jengo-agi dual-TaskSource services must wire BOTH ClickUpMonitor and JengoWorkMonitor status checks

## Core Claims

1. jengo-agi's `MonitoredProject.TaskSource` supports `"clickup"`, `"jengowork"`, and `"both"`, exposed via `UsesJengoWork`/`UsesClickUp` computed properties (`Services/ProjectConfiguration.cs`).
2. `ClickUpMonitor.GetTaskStatusAsync` and `JengoWorkMonitor.GetTaskStatusAsync` are deliberately parallel, fail-open-null-on-failure methods (each documented as "mirror of" the other).
3. The established pattern for reading a task's live status when the project could be either backend is a ternary keyed on the project/work-item's source — already used twice in `OrchestrationService.EnforcePostSessionStatusRulesAsync` (lines ~953-954 and ~1190-1191): `jengoWork ? await _jengoWorkMonitor.GetTaskStatusAsync(id) : await _clickUpMonitor.GetTaskStatusAsync(id)`.
4. PR #159 (`BranchReconciliationService`) added the FIRST "reopen a dedup task after it reaches a closed lane" lifecycle in this codebase (VersionGapTaskId/SecurityScan's sibling gap-task patterns never reopen at all — they create once, forever). It only injected `JengoWorkMonitor`, and its status check was `project.UsesJengoWork ? await _jengoWork.GetTaskStatusAsync(...) : null` — meaning for any `TaskSource=clickup` project, status is unconditionally `null`, so `isClosed` is unconditionally `false`, so the class's own documented "closed → reopen" behavior can never fire for that backend.
5. This was invisible to `dotnet build` (clean), the full test suite (129/129 — no dedicated unit test exists for this class, matching the convention for sibling scheduler services SecurityScanService/AutoDeploySchedulerService, which also have none), and the PR's own "isolated harness against <github-org>/jengo-agi" manual verification (<github-org>/jengo-agi is itself `TaskSource=jengowork`, so the harness never touched the untested branch).
6. Checked live: as of 2026-09-07, `C:\deployed\jengo-agi\project-configuration.json` has ZERO enabled projects with a `GitHubRepoUrl` and `TaskSource=clickup` (41 are `jengowork`, 9 are `both`, none plain `clickup`) — so the bug has zero CURRENT production impact, but `TaskSource=clickup` remains a live, exposed, supported config value any future/re-added project could use.

## Key Concepts

- **Twin-path dedup gap**: a service designed to support two backends implements the full lifecycle for one and silently degrades for the other, because 100% of live/tested data currently exercises only the wired path. This is the jengo-agi-specific instance of the broader "PARALLEL-LOGIN-CONTROLLER-DUPLICATES-COOKIE-LITERAL" / "SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG" / "TWIN-ENTITY-EDITOR-ASYMMETRIC-FIX" pattern family already documented across many a client-platform reviews, applied to jengo-agi's own architecture.
- **Fail-safe-on-null masks itself as fail-safe-on-transient-failure**: the code's own comment ("Fail SAFE on an unreadable status... The ClickUp legacy path has no cheap status probe here and gets the same conservative treatment") reads as an intentional, reasonable design choice — but it's actually describing a structural incapacity (no ClickUp call is ever attempted), not a transient-failure fallback. The prose framing made the gap easy to overlook on a first read.

## Implications for Jengo

- When reviewing (or writing) any jengo-agi service that reads/branches on a project's task-tracker status, always grep for the `UsesJengoWork`/`UsesClickUp ? ... : ...` ternary pattern and confirm BOTH `_jengoWorkMonitor` and `_clickUpMonitor` are actually injected and called — not just one, with the other branch silently returning null/no-op.
- Zero current production impact does NOT downgrade this from a real, in-scope CHANGES REQUESTED finding when the gap sits inside the PR's OWN new, explicitly-documented feature (here: the class's own XML doc comment promises "re-open after close" as a first-class behavior). This differs from the ORTHOGONAL-DEFERRED-DECISION / DOD-ASSERTS-PRE-EXISTING-PROTECTION proportionality carve-outs in the review checklist, which apply to gaps that are either pre-existing or outside the diff's own stated scope — here the gap IS the diff's own stated scope, just for the untested backend.

## Connections to Existing Knowledge

- Sibling pattern family (a client-platform instances): `knowledge/review-parallel-login-endpoints-hardcode-cookie-lifetime-task45.md`, `knowledge/review-sibling-save-path-shares-unfixed-bug-869eed1d8.md`, `knowledge/review-twin-entity-editor-asymmetric-fix-869ehd33g.md`.
- `Services/OrchestrationService.cs` `EnforcePostSessionStatusRulesAsync` is the canonical example of the CORRECT dual-backend ternary in this exact codebase — cite it directly when flagging a future instance of this gap.

## Actionable Takeaways

- Fix applied via review: task 2182 sent back to `todo` with the exact fix (inject `ClickUpMonitor`, branch on `project.UsesJengoWork`, mirroring `OrchestrationService` lines 953-954).
- Future jengo-agi PRs adding a NEW cross-backend status-dependent lifecycle (not just a one-shot gap-task create) should be reviewed with this specific grep in mind: does the new class inject both monitors, or just one?
