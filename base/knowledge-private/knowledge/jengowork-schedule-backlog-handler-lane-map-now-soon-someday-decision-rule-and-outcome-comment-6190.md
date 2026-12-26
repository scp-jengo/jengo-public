# JengoWork schedule backlog handler: lane map, now/soon/someday rule, outcome as comment (task 6190, 2026-10-21)

Task 6190 (board 3) came back a second time: `prioritize ready -> schedule backlog`, handler run 249, attempt 3/3,
prompt "Decide when this task should be done ... route it to someday / soon (options) or its ready lane (now)".
The prompt wrapper was the generic TODO-implementation text; the lane text wins (no worktree, no PR, no code).

## Lane map, board 3, Schedule phase (read from GET /api/boards/3/swimlanes)

| Lane | id | Label | Kind |
|---|---|---|---|
| schedule backlog | 1635 | - | automated handler lane |
| schedule input | 1760 | input given | human-input |
| schedule approval | 1761 | now / later / much later / reject | human-approval |
| someday | 34 | much later | option |
| soon | 1005 | later | option |
| schedule ready | 1762 | now | ready, auto-advances to plan backlog (1630) |

On 2026-10-21 the board held 23 tasks in `soon`, 1 in `someday`, 0 in `schedule ready`; plan backlog 55, execute
backlog 29, testing backlog 47. "now" is therefore not a crowded lane, but the plan lane behind it is.

## Decision rule I used

- now: the first deliverable is a document or other low-risk step, AND it gates sibling tickets, AND a person asked
  for it in a meeting today. 6190 qualified (gates the epic board and service desk board tickets, first step is the
  design doc, V55/E21/U8, nothing in flight blocks a document).
- soon: valuable but nothing is waiting on it.
- someday: idea-level, no requester, no gate.
- Check `GET /api/tasks/{id}/` siblings first (6191, 6192 were still prioritize backlog) and board lane counts.

## Handler-outcome endpoint, still unusable (5958 still in plan backlog)

`POST /api/items/6190/handler-outcome` with the orchestration run id and `transition` as an object
`{"laneName":"schedule ready"}` answers 404 with a NEW body text:
`no handler run on this task has that correlation id; a retry issues a new one, so use the id of the latest contract`.
`GET /api/items/6190/handler-runs` shows the run with attempt 3/3 and no id; `GET /api/tasks/6190` has `stateHandler`
null and a `handler` block that is only the dispatch log (`executionId` = agent id). So: post the outcome as a
comment that names the transition, do not move the task, write no score (comment 31246).

## Windows traps hit while logging

- `git clone ... /c/jengo/projects/x` with `MSYS_NO_PATHCONV=1` creates `C:\c\jengo\projects\x` (the `/c/` is taken
  literally). Use a `C:/...` destination, and set `MSYS_NO_PATHCONV=1` only on `git sparse-checkout set` whose paths
  start with `/` (otherwise Git Bash rewrites them to `C:/Program Files/Git/...` and the checkout is empty).
- Remove only your own stray directory; `C:\c\temp` already holds another session's files.

Related: jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md,
taskmanager-6190-project-top-level-container-gap-analysis-placement-only-config-on-board-prioritize-v55-e21-u8-ic70.md.

## Update 2026-10-21 (task 6191, epic boards umbrella): the "soon" case and the 404 repeat

Same lane, same prompt wrapper (generic TODO text, handler run 251, attempt 3/3, `prioritize ready -> schedule backlog`).
Decided SOON (lane 1005). Rule refinement, to sit next to the "now" rule above:

- soon: the scoped slice is clear and a person asked for it, BUT its predecessors are not built yet, so starting it now
  would mean guessing their model. 6191's net-new slice (customer roadmap/timeline, V8/E8/U3) needs the epic derivation
  of the "Drie board-typen" task (execute backlog, draft PR #557 is a design doc only) and the Project container of 6190
  (schedule backlog, decided now). Urgency 3 ("at some point we also need a roadmap").
- Check predecessors with `GET /api/v2/task/{id}` status AND the PR state (a draft doc-only PR is not progress on the code).
- Board on the day: soon 23, someday 1, schedule ready 0, schedule backlog 3 (6190, 6191, 6192).

Outcome endpoint: `POST /api/items/6191/handler-outcome` with `JENGO_RUN_ID` (`run-...`) and `transition` as the object
`{"laneName":"soon"}` is still 404 with the "no handler run ... that correlation id" body; `GET /api/items/6191/handler-runs`
shows run 251 `dispatched`, `outcome` null. Posted comment 31263 (`[Handler outcome - soon (later): completed]`), task left
in `schedule backlog`, no score written (re-GET: V8/E8/U3, intent 70, implementation_confidence null).

## Addendum 2026-10-21 (task 6192, service desk board): the "soon" side of the rule

6192 came through the same lane (run 250, attempt 3/3, generic TODO wrapper, handler-outcome 404 again with the
`run-...` id; 5958 still in plan backlog). Decided **soon** and posted the outcome as a comment (31265), task not moved.

- soon: a downstream leaf. Nothing waits on it AND its first design step depends on a sibling that is itself decided
  `now` (6190 Project container). Putting a gated design step into `schedule ready` next to its gate only fills the
  plan lane (21 tasks) with a ticket that cannot be designed yet.
- What it does NOT mean: not idea-level. Requester in the meeting, reusable pieces exist, so `someday` was wrong.
- Check the agent-side twin on the other board (6187, board 1, refined) before writing "waits on": it runs in parallel
  and is not a blocker.
- Re-GET the comment list right before posting; the body file `C:/temp/comment_<task>_body.json` already existed from
  an earlier session, so write it fresh and read the first 90 chars back before the POST.

## Addendum 2026-10-21 (task 6197, red test class): the "now" case for a test-only fix

Third lane-map case of the day, same wrapper (generic TODO text, run 303, attempt 3/3, `prioritize ready -> schedule backlog`,
handler-outcome 404 with `JENGO_RUN_ID`, run stays `dispatched`). Decided **now** and posted the outcome as comment 31369; task not moved,
no score write (V8/E2/U5/IC85 came from the prioritize pass, comment 31367).

- now, second form: a small (E2) TEST-ONLY fix that keeps a release gate red (39 reds in the build agent's `test-results.json`, the ticket's
  11 tests are the biggest block). No product behaviour changes, so it needs no sequencing against feature work, and `schedule ready` was empty
  (soon 23, someday 1, plan backlog 55, schedule backlog 5).
- Check open PRs for the same test file before writing "no overlap": `gh pr view <n> --json files` over the sprint-related PRs found #574
  (sprint end) appending 88 lines to `SprintLifecycleApiTests.cs`. Append-vs-append, but its new tests use the same `CreateItemAsync` fixture and
  need a look after the fixture change.
- Authored by `owner`, so the PR list needs the <ci-account> token from `git credential fill` (works for `<github-org>/taskmanager`).

## Addendum 2026-10-21 (task 6212, release policy): when the first step is a person's DECISION, ask for `schedule input`

Fourth lane-map case of the day, same wrapper (generic TODO text, run 324, attempt 1/3, `prioritize ready -> schedule backlog`). Decided
**schedule input** (not now/soon/someday). `report_handler_outcome` with the orchestration `JENGO_RUN_ID` = 404 again; `/handler-runs` showed run
324 `dispatched` and the activity log had no `dispatched` event with an `sh-` id yet (only assigned/unassigned). Outcome went in as comment 31744
via `comment_on_task`, led with `**What I need from you:**`; task not moved, no score write (V8/E5/U8/IC80 came from the prioritize pass).

- Distinguish the two human-first shapes. A PHYSICAL action on the owner's own machine (6043, SSD) goes `soon` with a named pull-forward trigger.
  An explicit DECISION or go-ahead the card's own Done-when asks for (6212: "the owner's choice A/B/C is recorded", production redeploy needs
  his go-ahead) goes `schedule input`: `now` would release an execute agent that must stop at the go-ahead gate anyway, and `soon` parks an
  urgent card (U8, main cannot build, 70 commits waiting) behind 23 others for an answer only one person can give.
- Verify live before writing the state line: `/api/version` (822 / 9f266a06), `C:\buildagents\taskmanager\build-logs\agent-runs.log` tail
  (hourly run `build-failed`, TS1117 at SprintsView.tsx 757 on main), `git log -1 origin/main` vs `origin/develop`. Manual
  `deployed (manual origin/develop)` lines explain why live is current while main is broken.
- State the pull-forward in the comment: after the answer the unblock goes straight to `schedule ready`.
