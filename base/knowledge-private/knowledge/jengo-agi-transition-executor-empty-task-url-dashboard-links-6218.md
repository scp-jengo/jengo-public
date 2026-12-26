# Jengo AGI dashboard runs have no JengoWork task link: the event-engine dispatch passes Url = "" (task 6218)

Date: 2026-10-21. Board 1 (Jengo AGI). Source: meeting 0XWLF7 ("almost no run has a link to its task, only one did; this used to work").

## Symptom

`C:\deployed\jengo-agi\task-outcomes.json`: 549 run records, 1 with a `taskUrl` (task 6033, 2026-10-20 12:26, a non-event-engine run). Every record has a `taskId`, so the task is known and only the link is missing. The dashboard (`wwwroot/index.html`, running card + runs table) renders the link only `v-if="a.taskUrl"`, so a blank URL means a silently missing icon, not an error.

## Root cause (code read on origin/develop)

`Services/TransitionExecutorService.cs` builds the `WorkItem` for a TaskManager transition contract with `Url = string.Empty, // no URL provided in the contract` (since the 4366 workflow executor adapter). The contract does carry numeric `BoardId` and `TaskId`. `AgentCoordinator` copies `work.Url` into `AgentInstance.TaskUrl`, `RecordDispatch` writes it to the in-flight row, `RecordOutcome` finalizes the same row from `agent.TaskUrl`. A blank at the start stays blank everywhere. Since the 2026-09-29 workflow redesign most JengoWork runs arrive this way. The poll path (`JengoWorkMonitor.PollForNewTasksAsync`) and on-demand dispatch (`Program.cs`) take `url` from the API response and are fine.

Two smaller defects on the same chain:
- `TaskOutcomeHistoryService.RecordOutcome` sets `record.TaskUrl = null` when the finalize call passes an empty url, so it would also wipe a link set at dispatch.
- The watchdog work item gets `{JengoWorkBaseUrl}/task/{taskId}` (OrchestrationService). TaskManager's `frontend/src/route.ts` documents only `/board/{ref}/task/{ref}`, so that link does not open the task.

## Fix shape

Build the link from the contract: `{base}/board/{BoardId}/task/{TaskId}`. TaskManager keeps a legacy numeric fallback (`matchesRef` in `App.tsx`: "an old /board/3/task/464-style link still resolves"), so no contract change and no TaskManager change are needed. Put the format in one helper and reuse it for the watchdog URL. Backfill old records with `GET /api/v2/task/{id}` (returns the hash URL in `url`). Runs with no JengoWork task (watchdog, WhatsApp, SEO scan, GitHub) should show a reason instead of a blank.

## Traps met while diagnosing (do not repeat)

- The base clone `<jengo-root>-agi` was 24 commits behind origin/develop. Read with `git show origin/develop:path` / `git grep ... origin/develop`, never the working tree.
- Agent logs under `C:\deployed\jengo-agi\logs\agent-*.log` do NOT contain the dispatch prompt, so grepping them for "TRANSITION CONTEXT" to split event-engine vs poll runs is a dead end (all 445 hits came back "no"). The per-path split of the 548 blank records was therefore not measured; the evidence is the code plus the blank `Task URL:` in the refinement prompt of this very session (a transition-contract dispatch).
- `loop-detection.json` keeps `Url` per task, but it is pruned, so it is not a complete cross-check for the outcome records.

## Reuse

Any "field is blank on runs from path X" report on the AGI dashboard: list every `new WorkItem` site first (`git grep "new WorkItem" origin/develop`), then compare which ones set `Url`. A hard-coded empty string with a comment is the tell.
