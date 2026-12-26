---
name: jengo-agi-tasks-dispatch-requires-existing-jengowork-task-3152
description: jengo-agi's POST /api/tasks/dispatch only starts an agent on an EXISTING JengoWork/ClickUp task (fetched by taskId, 404s otherwise) - it cannot originate a session/goal that has no task on the board. Any external system dispatching ad-hoc work must call POST /api/intake/task first to create the task, then dispatch with the returned taskId.
metadata:
  type: project
---

Task 3152 (Sinema: dispatch bridge sending agent-production sessions to Jengo AGI) and its
design doc (`sinema/docs/agent-sessions.md`, PR <github-org>/sinema#43) both describe the bridge
as "Sinema creates a session record, then calls `POST /api/tasks/dispatch` on Jengo AGI" - as
if that one call is the whole integration. Reading jengo-agi's actual implementation
(`Program.cs`, the `/api/tasks/dispatch` handler) shows it is not:

```
var task = await jengoWork.GetTaskDetailsAsync(taskId);
if (task == null)
    return Results.NotFound(new { error = $"task {taskId} not found on {source}" });
```

`/api/tasks/dispatch` takes a `taskId` and fetches the REAL task from JengoWork by that id -
"a caller-supplied title/description is never trusted" (its own code comment). A Sinema
session has no JengoWork task backing it, so calling this endpoint alone with a goal/title
payload 404s. The endpoint was built for one purpose: start an agent on a task the board
already knows about, right now, instead of waiting for the scheduled poller (task 888, the
"Start Jengo now" button).

**The piece that actually originates a task from an external caller is a different, older
endpoint:** `POST /api/intake/task` (event-driven task intake) creates a real ClickUp/JengoWork
task on the configured intake list and returns its id - but does NOT dispatch an agent, it
just leaves the new task for "the existing poller [to] pick it up unchanged," which is async
and not what an on-demand session bridge wants.

**The correct integration is both calls, in sequence, no jengo-agi changes needed:**
1. `POST /api/intake/task` - creates a real JengoWork task for the session's goal, gets back
   a `taskId`.
2. `POST /api/tasks/dispatch {"taskId": "<id from step 1>"}` - starts the agent immediately via
   the same `AgentCoordinator.SpawnAgentAsync()` chokepoint every polled task goes through.

Both already authenticate the same way (`Authorization: Bearer <TaskIntake:ApiKey>` or
`X-Api-Key`, constant-time compare, fail closed with no key configured) - one bearer token
covers the whole sequence.

## Why this matters beyond this one task

Any future task that describes "call POST /api/tasks/dispatch" as the entire integration with
an EXTERNAL system (not an existing JengoWork task) is describing an incomplete contract -
`/api/tasks/dispatch` cannot originate work, only start work that already has a task. Check for
this gap before treating a design doc's one-line dispatch description as implementation-ready;
grep `Program.cs` for the handler body (not just the route name) rather than trusting a route
name implies a full create+start capability.

## Secondary finding, same refinement pass: a stated cross-task dependency can be retracted by the OTHER task's own later text

3152's own description said it "depends on the sandbox (task 3110)." Task 3110's own body -
refined separately, and more recently updated - explicitly states the opposite: "deliberately
deferred, not a current blocker for 3109/3111-3116/3152-3155, because every session's task text
is written by us today." Reading only 3152's side of a stated dependency would have produced a
wrong HARD PREDECESSORS line. General rule: when a task under refinement names another task as
a dependency, always fetch and read the CITED task's own current text too - a sibling's later
refinement pass can retract or narrow a dependency the citing task never had a chance to update.

## Connections

- [[sinema-3109-stale-ticket-open-question-vs-resolved-design-doc]] - same board, same design
  doc, same "read the doc/sibling task's own current text before trusting a ticket's stale
  prose" family; this note adds the specific API-contract gap and the cross-task-dependency
  variant of that same principle.
- [[jengo-agi-on-demand-dispatch-endpoint-bypasses-poller-guards-1182]] - same endpoint
  (`/api/tasks/dispatch`), different angle (guard coverage vs. input-shape contract).

## Update 2026-09-16 (task 3152 implementation session) — the sequence is CORRECT but does NOT
## actually work live: intake and dispatch target two different backing systems

This doc's own claim above — "the correct integration is both calls, in sequence, no jengo-agi
changes needed" — was derived by reading `Program.cs`, never by running it. It is WRONG in
practice: `POST /api/intake/task` creates the task on **real ClickUp.com**
(`https://api.clickup.com`, confirmed via the response's `https://app.clickup.com/t/<id>` url),
while `POST /api/tasks/dispatch` only ever looks the task up via `JengoWorkMonitor`, which reads
from the **self-hosted JengoWork shim** (`<internal-url>`) — two different
systems with no bridge between them. Live reproduction: intake returned a real taskId+url;
dispatch with that same taskId immediately 404'd with `"task <id> not found on jengowork"`. Full
analysis, root cause, and why a naive one-line fix isn't safe (VersionTrackingService also calls
the same `CreateTaskAsync` method against genuinely real-ClickUp-hosted boards):
[[jengo-agi-intake-dispatch-real-clickup-vs-jengowork-mismatch-3152]]. Filed as JengoWork task
3555. **Do not cite this doc's original "no jengo-agi changes needed" claim as verified — treat
it as retracted until 3555 ships.**
