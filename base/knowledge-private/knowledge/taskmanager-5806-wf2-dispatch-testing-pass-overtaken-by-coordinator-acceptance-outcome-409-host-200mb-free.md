---
title: TaskManager 5806 (WF-2 handler dispatch) testing lane - PASS on the live sha, but the task was moved to acceptance mid-run so the outcome POST answered 409; host had 0.2 GB free
source: JengoWork task 5806 (board 3, TaskManager), TESTING dispatch 2026-10-19 (agent-543a77); change = <github-org>/taskmanager PR #522, merge 0363a0e
type: pattern
date_integrated: 2026-10-19
tags: [taskmanager, testing-lane, wf-2, phase-handler, scratch-instance, stub-webhook, outcome-409, disk-full, stale-bin, no-how-to-test]
relevance_to_jengo: a tester can be overtaken by a coordinator session that moves the task on; the outcome endpoint then refuses, and the evidence must go in a plain comment. Also: how to verify a webhook-dispatching change on a scratch copy of the live build when the host is almost out of disk.
---

# Result

Live = v723 sha 0195f81 and `git merge-base --is-ancestor 0363a0e 0195f81` = 0, so the deploy check was valid this time (contrast [[taskmanager-5812-wf9-testing-lane-pass-on-scratch-live-lacks-merge-deploy-check-passed-on-stale-merged-version-691-vs-707]]).
- Build at 0195f81: 0 errors. Regression filter (PhaseHandlerDispatch, ReadyLane, ConditionBasedAutoAdvance, Confidence*, StateHandlerExecutor, AutomaticStateExecutor, TransitionEventEngine, BoardWorkflow, PhaseLaneExposure, Phase3EndToEnd, DraftReadyLane, BoardType, WaitingLane): 267/269. The 2 reds are WaitingLaneApiTests = task 5846 (see [[taskmanager-5846-waiting-lane-resume-tests-red-condition-auto-advance-5453-carries-seeded-task-on-triaged-v3-e2-u5]]).
- Same filter at 514ec4e (develop after WF-3 #523): 5 reds. Three extra (BoardWorkflowTests x2, BoardTypeApiTests.DtapBoard_readyLanes_haveTypedPhaseName) assert the OLD vocabulary: WF-3 changed `BoardWorkflow.ToWire` so stored `deployment` now maps to `waiting` (was `option`). Stale tests, not a WF-2 defect, not live. Worth telling the WF-3 owner (task 5807).
- Scratch instance of the live build + stub AGI webhook: typed phases via `PUT /api/boards/{id}/workflow`; entering a refinement/execute backlog lane = exactly one StateHandlerRun + one webhook per entry; lane wired once with a `[phase-handler]` trigger (`ActionConfigJson {"allowedLanes":["spec input","spec done"]}` = the phase's own structural lanes), default refinement instructions seeded; custom phase backlog = no-op; bounce via another lane = first run `superseded`, second `dispatched`, still one trigger; ready lane -> next phase's backlog by SortOrder and its handler fires. Live board 3 has 2 phase rows, both `custom`, so the dispatcher is a no-op there.

# The generalisable findings

1. **Overtaken tester.** The dispatch prompt said "move to acceptance when it passes", but at 00:27Z (5 min after the dispatch) the sprint-coordinator session (posting as the owner) wrote its own testing comment, set test_confidence 80 and moved the task to acceptance. My `POST /api/items/5806/testing/outcome` then answered **409 `this task is not in an automatically tested lane, so there is no test round to record a result in`**. Re-GET the task status BEFORE the outcome POST and again after a long run. When it has moved on: change no status, do not overwrite the coordinator's score (an agent write that drops test_confidence under the 80 threshold on an acceptance task could trip a cascade), post ONE evidence comment that says so and gives your own score in prose.
2. **Probe artifacts that looked like product bugs (check before filing):**
   - Stub webhook body empty: the executor's HttpClient sends `Transfer-Encoding: chunked` with no Content-Length; a `BaseHTTPRequestHandler` that only reads Content-Length records "". Decode chunked.
   - "Re-entry queues no second run": my bounce went `spec intake -> spec input` (a human-input lane) and got **422 gate `input_summary`** (a human-input lane needs a newest comment starting `**What I need from you:**`). The move never happened. The unit test bounces through `draft` instead. Always assert on the move's status code.
3. **Host disk.** C: had **0.2 GB free** (fluctuating 20-100 MB) all session; `dotnet build` of a fresh worktree (~0.5 GB) was impossible. What worked: reuse a clean finished worktree (`taskmanager-5802`, detached) and run `dotnet build TaskManager.Api.Tests --no-incremental --no-restore` - in-place overwrite, net cost 5-70 MB. Its dll was STALE against the checked-out sources (sources 38 s newer than the dll): compare `LastWriteTime` of `*.cs` vs `TaskManager.Api.dll` before trusting `--no-build`. After the run `git checkout --detach` back to the commit I found. The Api at default log level prints every EF SQL statement (35 KB in 12 s): set `Logging__LogLevel__Default=Warning` and `Logging__LogLevel__Microsoft=Warning` for a scratch instance on a full disk. Related: task 5187 / follow-up (disk cleanup needs the owner's approval) - I deleted only my own scratch files.
4. **Safe scratch wiring for a webhook-dispatching change:** `TransitionEvents__JengoAgiWebhookUrl=http://<ip-address>:5907/hook` (stub) AND `JengoAgi__BaseUrl=http://<ip-address>:1` - appsettings.json defaults `JengoAgi:BaseUrl` to the real coordinator, so without the override a scratch run could dispatch a real agent. Seed an agent API key as in the 5812 note.

# No "How to test" section
Description had none. Lane prompt says comment and exit; the on-demand dispatch asked for a real run. Same resolution as 5812: derive steps from description + PR #522 tests + the coordinator/review comments, say so.

# Connections
[[taskmanager-5812-wf9-testing-lane-pass-on-scratch-live-lacks-merge-deploy-check-passed-on-stale-merged-version-691-vs-707]] (scratch recipe), [[taskmanager-5846-waiting-lane-resume-tests-red-condition-auto-advance-5453-carries-seeded-task-on-triaged-v3-e2-u5]] (the 2 Waiting reds), [[feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first]] (stale bin rule).
