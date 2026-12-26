---
name: taskmanager-4361-canonical-service-claim-grep-all-mutation-sites
description: An existing PR that claims to implement a "canonical" cross-cutting service (one entry point all callers go through) may only actually wire ONE or TWO call sites — verify by grepping every literal mutation of the field the AC references, not by trusting the task's own enumerated component list or an existing PR's self-description. Confirmed 3x in the same TaskManager workflow-engine series (tasks 4360, 4361, 4362); loop closed but a sibling test-coverage gap found on task 4368 (4th occurrence, this time at the test level).
metadata:
  type: project
---

**UPDATE 2026-09-30 (4th occurrence, one level deeper — task 4568):** task 4568 was filed
mid-4360 to flag that `VerifyGateService.CheckAllowedTransitions` (task 4359's gate) was only
enforced on `WorkItemsController.Move`, the same recurring gap this doc already predicted. By
the time this task was refined, task 4364 (PR #232, "execution lane guardrails") had already
wired it into all 3 controllers correctly — confirmed by direct `git show origin/develop:...`
reads of `TasksController.cs:207` and `ClickUpV2Controller.cs:426`, not by trusting the PR's
own commit message. The production-code half of this pattern is now genuinely fixed. But the
commit message also claimed "`ExecutionLaneGuardrailsApiTests`: 7 new integration tests
covering agent blocks, human bypasses, seeding verification" — reading the actual test bodies
showed every one of the 7 tests calls `POST /api/items/{id}/move` only; zero tests exercise
`TasksController.Transition` or `ClickUpV2Controller.UpdateTask`, the exact two routes this
whole pattern is about. **Generalization: even after the production-wiring half of this pattern
is fixed, a "N new integration tests covering X" commit-message claim needs the same treatment
as the "wired into all callers" claim above — read which HTTP endpoint each test method actually
POSTs to, don't infer coverage from the test class name or the commit message's own enumeration.**
Routed as a reconciliation (not a new spec) to `testing`, with the test gap noted as a minor
non-blocking follow-up rather than a new ticket. See task 4568's own comment thread.

**UPDATE 2026-09-29 (3rd confirmed occurrence, task 4362):** the identical gap shape recurred
on PR #223 (task 4362, Definition-of-Ready + execution-release gates) — two prior rounds wired
both gates into `WorkItemsController.Move` and `MoveToBoard` only, leaving the exact same two
paths (`ClickUpV2Controller.UpdateTask`, `TasksController.Transition`) silently ungated, a
direct violation of that task's own AC #5 ("Agent/API paths cannot bypass the gates"). A THIRD
sibling task in the same series, 4360 (workflow policy engine, PR #224), independently has an
existing knowledge doc
(`taskmanager-workflow-policy-engine-only-wired-into-one-of-three-routes-4360-pr224.md`)
documenting the same pattern. This is no longer a one-off: it is now the DEFAULT failure mode
for any "wire gate/service X into every move path" task in this specific repo's controller
layout, because `WorkItemsController.Move` is the one path every implementer reaches for first
(it's what the UI's drag/drop calls), and the other three real mutation sites
(`WorkItemsController.MoveToBoard`, `ClickUpV2Controller.UpdateTask`, `TasksController.Transition`)
are easy to forget precisely because they live in different files. Any FUTURE task in the
workflow-engine series (#4363-#4365) that adds a new cross-cutting check should be assumed
guilty of this same gap until `grep -rn "SwimlaneId ="` across all controllers is checked
against the new logic, not just assumed fixed because Move was covered.

Task 4361 (TaskManager, "Build transition event engine: one auditable automation trigger")
asked for a single canonical transition service that ALL lane-mutation paths (drag/drop, task
editor, batch operations, REST API, agent/MCP moves) go through, with an unconditional
TaskTransitioned audit record on every executed transition. An open PR (#225) already existed
with 6 passing tests and a plausible-sounding description ("fires one most-specific webhook per
lane move ... never throws"), but had only wired the mechanism into
`WorkItemsController.Move` — three other real mutation sites
(`WorkItemsController.MoveToBoard`, `ClickUpV2Controller.UpdateTask` — the REST path agent/MCP
tooling actually uses — and `TasksController.Transition`, batch review) set `SwimlaneId`
directly with zero audit trail and, for two of them, a completely missing sibling-task gate
(task 4359's `CheckAllowedTransitions`) that the wired-in path DID enforce.

**Why this was easy to miss:** the task's own short title ("one auditable automation trigger")
undersells its full body, which explicitly lists the AC ("All movement paths ... go through the
same transition service") and even names the exact controller/endpoint areas in its own
"Technical Considerations" section. A prior session (and a fresh concurrent session dispatched
minutes later) both plausibly could have read the title, built a working webhook-fire mechanism
against the one entry point they happened to be editing, run tests that only exercised that one
path, and called it done — the tests passed because they never touched the other three paths at
all, not because those paths were also verified.

**How to apply:** when a task's AC says "all X go through one canonical Y" (a single validation
gate, a single audit path, a single service boundary), do not trust the task description's own
enumerated list of relevant files, and do not trust an existing PR's self-description or its
passing test suite as proof of completeness — a green test suite only proves the paths it
exercises. Instead, grep the whole codebase for every literal mutation of the field/state the AC
is about (here: `grep -rn "SwimlaneId =" **/*Controller*.cs`) and cross-check each hit against
whether it flows through the claimed canonical entry point. This surfaced 3 of 4 real mutation
sites in under five minutes and was the actual source of the PR's remaining scope gap — not a
subtle logic bug, just an unswept second (and third, and fourth) call site.

Also relevant: this occurred as a live FRESH-CONCURRENT-DISPATCH (see
[[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]]) — a sibling session's own "AGENT
COMPLETED" comment for the PR's first commit landed on the ClickUp/JengoWork task mid-session,
confirming that a session reading only the entry point it had just built (not the full AC list)
is a real, repeatable failure mode here, not a one-off.
