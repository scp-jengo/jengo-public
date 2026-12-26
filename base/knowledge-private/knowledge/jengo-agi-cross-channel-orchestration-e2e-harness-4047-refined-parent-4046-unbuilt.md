---
name: jengo-agi-cross-channel-orchestration-e2e-harness-4047-refined-parent-4046-unbuilt
description: JengoWork 4047 (cross-channel orchestration E2E acceptance harness) refined 2026-09-24 as a hermetic xUnit suite; its target capability (4046) has no code yet, so 4046 is a HARD PREDECESSOR and the harness needs an audit/decision-record contract 4046 never specified. Records what jengo-agi and the four channels actually have today.
metadata:
  type: project
---

Task 4047 ("Add an automated end-to-end acceptance suite for the cross-channel Jengo orchestrator", board 1) is the
executable form of task 4046's five acceptance items ("Unified autonomous intake & orchestration across all Jengo
channels", also backlog/unrefined). Refined to `refined`, value 13 / effort 13 / intent_confidence 70.

## What exists vs. what the harness assumes (jengo-agi origin/develop 0a76c17, 2026-09-24)

None of 4046's vocabulary exists in code: a grep for OpenLoop / WorldModel / IntakeSignal / the ACT-DELEGATE-ASK-WAIT-
SCHEDULE-ESCALATE-IGNORE set returns nothing outside unrelated C# `delegate` hits. The closest existing pieces:
- **Dedup:** `TaskIntakeService` keeps an in-memory `dedupeKey` cache (10 min TTL) and JengoWork itself 409s a same-title
  create across ALL tasks on the board ([[jengo-agi-intake-creates-on-jengowork-todo-lane-422-backlog-default-3555]]);
  `AgentCoordinator` skips a task already being processed. Nothing correlates by meaning or across channels.
- **Decision:** only `JevPreflightService` (optional, 4 choices: dispatch-now / skip-already-done / blocked-on-dependency /
  needs-human-review, null on any failure = proceed).
- **Audit:** `TaskOutcomeHistoryService` records succeeded/failed per agent RUN (JSON, capped 20k). Not a per-signal
  decision record, so it cannot answer "what did Jengo decide about this event and why".

Channel state on 2026-09-24: JengoWork intake = `POST /api/intake/task` + `/api/tasks/dispatch` (3555 merged, deploy
pending). Meeting Agent = 4014 "Process with Jengo" in review (key-protected jengo-agi endpoint not yet on develop).
JengoMail = `create_jengowork_task` proposal / one-key flow (1470 done), pushes straight into JengoWork, no event stream.
DataDrivenAI = 366/370/373 done (pull API with cursor, approval gate), 368 participants and 369 push delivery still
planned, so the pull/cursor shape is the only ingestion contract that is real
([[datadrivenai-eventbus-board-repo-and-subsystem-map]] is stale on statuses, re-GET before trusting).

## Pattern: refining a test-harness ticket for an unbuilt capability

1. The capability is a HARD PREDECESSOR (first Done-when checkbox), not a `needs input`: nameable sequencing, no the owner call.
2. Derive the ASSERTION SURFACE the harness needs and check the parent's spec names it. 4046 lists requirements but no
   audit trail or per-signal decision record, so the harness cannot assert stage-by-stage. Put the needed record shape in
   the harness's Technical notes as a contract and post one comment asking the parent to absorb it (do not edit a sibling
   ticket's description).
3. Hermetic by default: real orchestration core + each channel's adapter fed recorded real-format payloads + fakes only for
   outbound tools. Runnable after every change is the whole point; a live run is a separate later ticket.
4. Put the suite in `tools/JengoAGI.Tests`. `SelfDeployService.RunUnitTestsAsync` globs every `*.Tests.csproj` and runs
   `dotnet test` before each self-deploy ([[jengo-agi-config-save-verbatim-overwrite-1094]]), so anything placed there
   becomes a deploy gate and MUST be hermetic and fast. Never put a live-service mode in that project.
5. Require a sabotage check in How-to-test (break one stage, confirm its scenario fails): a suite that cannot fail proves nothing.

Safe lane for any later live smoke: `draft` on board 1 has `laneKind: none` (never polled, ungated); agents cannot delete
tasks (405), so live runs leave leftovers to rename. Verification technique for jengo-agi code without booting the live
orchestrator: [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]]. Background on the intake ingress:
[[event-driven-task-intake-pattern]].
