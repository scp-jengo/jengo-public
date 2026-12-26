# JengoWork 6009: "Start Jengo Now" on plan backlog fails - the guard is task 5848 working, plan backlog is a human lane by design

Date: 2026-10-20. Ticket 6009 (board 3, A8NAKO meeting 08:10 UTC, the owner). Triaged V3 / E3 / U3 / IC60 in the
prioritize lane, no code; comment 30319; `prioritize ready` hopped to `schedule backlog` with no hold at IC60.

## What the code says (origin/develop)

- The error text is `TaskChatController.DispatchThroughLaneAutomationAsync`, default branch (outcomes `NoAutomation`,
  `SkippedNoInstructions`): "Task N is in 'plan backlog', the backlog of its 'Plan' stage, which has no automation
  configured - starting a generic implement agent here would skip that stage (task 5848). Move the task through the
  workflow (or configure the lane's automation) first." It is a 409. Task 5848 (commit 01b4d0a7, 2026-10-18) added it
  on purpose: before it, Start Jengo now on a backlog lane ran the generic implement agent and skipped the stage.
- `GET /api/boards/3/swimlanes`: lane 1766 `plan backlog` is `executionMode: human`, `automated: false`, no
  instructions; its siblings plan input / approval / ready are human too. `WorkflowActionService` describes the Plan
  stage as "Commit the task to the next sprint. Planning is a human call." So the missing automation is intended, not
  an oversight; the owner's 08:09:10 summary ("with planning, it needs to be moved to a sprint") matches.
- Frontend: `TaskEditor.tsx` header button is `disabled={!item}` only, so it is clickable on any lane; `StartJengoModal`
  collects an optional instruction, then shows the server 409 text via `describeError`. The user types first, learns
  second.

## Triage call

Ticket offers two options. Option 2 (clearer message, name the next step, disable the button with a tooltip on a lane
without automation) is E3. Option 1 (a real Plan automation) is E8 or more and a product decision that is the same
question as plan backlog automation in task 6020 (schedule backlog does not advance). Scored for option 2; IC60
because the meeting wording leans towards automation while the ticket text allows either.

## How to apply

When a ticket complains that a button or action errors on a lane, read the lane's `executionMode` first: `human` lanes
are intentionally without handlers and the fix is in the UI/message, not an automation. Check whether the error text
quotes a task id in parentheses; that id is the task that added the guard.
