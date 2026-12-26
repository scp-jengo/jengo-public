---
title: jengo-agi's /api/intake/task has no per-call target-list — "usable as-is" claims need config verification
source: task 364 (JengoWork board 6, jengo-live-meeting mode/task-system integration audit), 2026-08-12
type: discovery
date_integrated: 2026-08-12
tags: [jengo-agi, task-intake, clickup, jengowork, config-verification, audit-pattern]
relevance_to_jengo: jengo-agi's own task-intake endpoint is the mechanism several projects (jengo-live-meeting task 363, and likely future ones) are told to use "as-is" to file ClickUp tasks from outside the orchestration loop — this finding shows that claim is conditional on a config value most audits would never think to check.
---

# jengo-agi's `/api/intake/task` has no per-call target-list

## Core Claims
1. `POST /api/intake/task` (`Program.cs:1401-1442`, `Services/TaskIntakeService.cs`)
   creates a ClickUp task from an external caller's instruction, but the public HTTP
   request body (`IntakeRequest`, `TaskIntakeService.cs:291-320`) has no `listId`/
   `targetListId` field at all — only `title`, `description`, `source`, `requestedBy`,
   `priority`, `dedupeKey`.
2. The endpoint handler calls `intake.ProcessAsync(request, ct)` (`Program.cs:1433`),
   which calls `CreateTaskAsync(request, ct: ct)` (`TaskIntakeService.cs:264`) with
   `targetListId` left as its default `null`.
3. `CreateTaskAsync` then resolves the target list via `IntakeListId`
   (`TaskIntakeService.cs:86-97`): prefers `TaskIntake:ClickUpListId` from config, and
   if that's empty, falls back to the **first** entry in `ClickUp:ListIds`.
4. In the live `appsettings.json` (checked 2026-08-12), `TaskIntake:ClickUpListId` is
   `""` — empty. Any caller of the public endpoint today lands on whatever list happens
   to be first in `ClickUp:ListIds`, not necessarily their own project's board.
5. `CreateTaskAsync` DOES support a specific target list — via its internal
   `targetListId` parameter — but that parameter is only reachable by trusted,
   in-process C# callers (the doc comment names `VersionTrackingService` opening a gap
   task on a project's own board, `TaskIntakeService.cs:169-181`), not by anything going
   through the public HTTP endpoint.
6. `TaskIntake:DefaultStatus` is likewise a single global config value (currently
   `"todo"`) applied to every task the endpoint creates, regardless of caller — a
   caller expecting tasks to land at `backlog` (to go through a refinement pipeline
   first) gets `todo` instead unless that config is changed.

## Key Concepts
- **"Usable as-is" claim vs. verified fact.** A task's technical notes can accurately
  describe an endpoint's existence, auth, and shape while still being wrong about
  whether it's *usable as-is* for the specific purpose named — "usable as-is" is a
  claim about current config state, which drifts independently of the code.
- **Shared single-instance config vs. per-caller intent.** `/api/intake/task` is one
  endpoint serving every possible external caller, but its list-routing decision is a
  single process-wide config value, not a per-request parameter — a design shape where
  "the endpoint works" and "the endpoint routes to the caller's intended target" are
  two different, separately-verifiable claims.

## Architecture / Mechanism
See Core Claims 1-3 above for the exact call chain
(`Program.cs:1401` → `Program.cs:1433` → `TaskIntakeService.cs:264` →
`TaskIntakeService.cs:86-97`).

## Implications for Jengo
- Any future task whose technical notes cite `/api/intake/task` as "usable as-is" for a
  specific project's ClickUp board must not take that at face value — check
  `appsettings.json`'s live `TaskIntake:ClickUpListId` (or the deployed equivalent)
  against the project's actual `ListId` in `project-configuration.json` before treating
  the integration as ready. If they don't match, the endpoint is real and working, but
  will misroute silently — no error, no warning, just a task created on the wrong board.
- Same caution applies to `DefaultStatus`: don't assume a caller's tasks land at
  `backlog` (needed to go through refinement) just because the endpoint exists — check
  the configured value.
- If a project genuinely needs its own dedicated target list through this endpoint, the
  real fix is extending the public `IntakeRequest` contract with an optional target-list
  field (mirroring the internal `targetListId` parameter `CreateTaskAsync` already
  supports) — not reconfiguring the single global `TaskIntake:ClickUpListId` every time
  a new project wants to use it, which would just break the previous project's routing.
- For the JengoWork side specifically: there is no equivalent intake endpoint at all —
  a caller must POST directly to `tasks.a client project.com/api/v2/list/{listId}/task`
  with the `JengoWork:ApiKey` vault credential, and that path also has no server-side
  dedupe (dedupe lives entirely in `TaskIntakeService`, which is ClickUp-path-only) — a
  caller needing duplicate-trigger protection on JengoWork must implement it themselves.

## Connections to Existing Knowledge
- Same family as the "review-merged-code-... config not what the comment claims"
  pattern elsewhere in the knowledge base: a merged/working PR is not proof the runtime
  config matches what a task's prose asserts — always re-check the live config value,
  not just that the code path exists.

## Actionable Takeaways
- When auditing or planning around `/api/intake/task` for a NEW project, always diff
  `TaskIntake:ClickUpListId` (and `DefaultStatus`) against that project's actual
  `ListId`/desired status in `project-configuration.json` before calling it "ready to
  use" — this is a config-verification step, not a code-review step, so `git show`
  alone will not catch it.
