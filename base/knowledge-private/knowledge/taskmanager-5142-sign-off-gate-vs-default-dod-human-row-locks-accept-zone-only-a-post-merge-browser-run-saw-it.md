---
title: TaskManager 5142 - a new gate that overlaps an existing checklist row locks its own dialog; only a post-merge browser run saw it
source: JengoWork task 5142 (PR #287), session 2026-10-14
type: discovery
date_integrated: 2026-10-14
tags: [taskmanager, workflow-gates, definition-of-done, human-acceptance, browser-verification, confidence-monitor]
relevance_to_jengo: any new gate that asks the person for input in a dialog must not be hidden behind an older gate that asks for the same fact
---

# What happened

PR #287 makes DONE need a recorded human sign-off. The Accept dialog collects the verdict, and the zone state
(`GET /api/items/{id}/actions`) decides whether the dialog can be opened at all (blocked = not clickable).

Then develop gained a default Definition of Done (tasks 5256/5268) whose rows include `human_acceptance_given` - "a human
accepted the result" - the same fact as the new sign-off gate. In the zone preview the DoD was judged with the verdict
still pending, so on every new board the Accept zone was `blocked` by the DoD and the person could not open the one
dialog that records the verdict.

# Why nothing caught it before

* The 5142 API suite builds its boards with the seeded DoD demoted to advisory ("so the 5142 gates answer first"), and
  one test with the default DoD walked a task to done through a plain native move - never through the zone preview.
* The previous session's last merge (15 conflicts) was verified with API + vitest + tsc only; the browser run was not
  repeated. The browser run on the merged build, on a board with the default DoD, showed `data-state="blocked"` on the
  Accept zone within a minute.

# The fix and the rule

`WorkflowActionService.EvaluateGatesAsync`: while a sign-off is pending (gate would fire, actor is not an agent) the DoD is
evaluated as if an accepting verdict were recorded - the same thing the Accept endpoint already does with the verdict it
receives. All other DoD rows keep blocking; Move re-checks everything with the real recorded verdict. Regression test
`OnABoardWithItsDefaultDod_theAcceptZoneStaysOpenForTheSignOff_butEveryOtherDodRowStillBlocksIt` fails without the fix
(`blocked` instead of `gated`).

Rule: when a gate collects its input in a dialog, the preview that decides whether the dialog opens has to treat every
OTHER gate that checks the same fact as "pending input", not as a hard failure. And a test fixture that switches the
overlapping gate off will never show the overlap - keep at least one test, and the browser run, on the default config.

Browser + real agent-key script: `scripts/verify-5142-testing-acceptance.py` (20 checks, repo taskmanager).

# Second finding: approving a hold does not stop the confidence monitor

The advance hold was approved by the owner (comment 23277); 37 seconds later the cross-stage confidence monitor (task 5275)
sent the task from review back to todo because implementation_confidence (74) was still under the threshold (80): approval
only clears `AdvanceHoldStage`, nothing remembers the accepted score. Filed as JengoWork task 5522. Same behaviour seen on
task 5374 (see `taskmanager-5374-review-pr321-stale-unsaved-flag-when-editor-stays-mounted-and-hold-rearms-at-review-edge.md`).
Until 5522 ships, a score under 80 on a task that reaches review will bounce even after a human approval - score honestly
anyway, and expect the loop.

# Handy facts from the verification run

* Scratch instance: `ASPNETCORE_ENVIRONMENT=Development ASPNETCORE_URLS=http://<ip-address>:5242
  ConnectionStrings__Default="Data Source=C:/temp/<x>.db" JengoAgi__BaseUrl=http://<ip-address>:1 dotnet run --no-launch-profile`
  after `npm run build` (frontend lands in TaskManager.Api/wwwroot, git-ignored). The running scratch exe locks the test
  build output - stop it by its listening PID (`netstat -ano | grep :5242`) before `dotnet test`.
* A real agent principal for live checks: insert a Users row (IsAgent=1, Language NOT NULL) and an ApiKeys row whose
  TokenHash is the upper-case hex SHA-256 of a `tm_...` token straight into the scratch SQLite.
* After Accept the open task panel moves on to the next task of the lane; reopen the accepted task by
  `/board/{publicId}/task/{taskPublicId}` to read its panel.
* In the Bash tool a quoted heredoc halves backslashes: a `'\n'` meant for a Python file arrived as a real newline.
  Use the Write tool for scripts.
