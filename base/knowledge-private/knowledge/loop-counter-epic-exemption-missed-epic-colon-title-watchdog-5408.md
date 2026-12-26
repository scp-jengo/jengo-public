---
title: Loop counter exempts "[EPIC]" titles only - "EPIC: ..." epics trip LoopThreshold on healthy churn (watchdog 5408)
source: watchdog-5408 session, 2026-10-14 (TaskManager task 5408 "EPIC: Board Views", jengo-agi PR #271)
type: discovery
date_integrated: 2026-10-14
tags: [watchdog, loop-counter, epic, orchestration-service, false-positive, jengowork, score-gate]
relevance_to_jengo: Explains a whole class of "processed N times" watchdog fires on spec-only epics and gives the fast diagnostic path plus the fix.
---

# Loop counter exempts "[EPIC]" titles only - "EPIC: ..." epics trip LoopThreshold on healthy churn

## Core Claims
1. `OrchestrationService.RecordTaskProcessed` skipped loop accumulation only for titles starting with `[EPIC]`. JengoWork epics are titled `EPIC: ...` (5408 "EPIC: Board Views", 5405 "EPIC: Board Settings / Configuration"), so they were never exempt.
2. A spec-only epic reaches LoopThreshold (3) on perfectly ordinary churn: todo (create/sync) -> todo (re-dispatch after the human approves a confidence hold) -> review -> confidence-monitor bounce back to todo (task 5275) -> todo -> review. Nothing is stuck; the counter just counts dispatches.
3. When the threshold is hit on a dispatch attempt, the watchdog is dispatched INSTEAD of the review session. Evidence: `loop-detection.json` had LastSeen 00:45:13 with LastStatus `review`, WatchdogDispatched true, yet no review agent or log existed for the task (the only agent for 5408 was the watchdog at 00:55). So a "task keeps looping in review" reading is wrong: review never ran.
4. AutoBlockThreshold is 10, so un-exempted epics are about 7 dispatches from `[AUTO-BLOCKED]` once the watchdog fires.

## Diagnostic path (fast)
- `C:\deployed\jengo-agi\loop-detection.json` entry for the task: ProcessCount, SeenStatuses, LastStatus, LastSeen.
- Compare LastSeen with `GET http://localhost:8199/api/agents` and `C:\deployed\jengo-agi\logs\agent-*_<date>_*.log` headers (first 3 lines name Task and Type). No review log = the review was displaced by the watchdog.
- Title check: `grep -n "IsEpicTrackingTitle\|\[EPIC\]" Services/OrchestrationService.cs`.

## Fix
- jengo-agi PR #271: `OrchestrationService.IsEpicTrackingTitle` (internal static, trimmed, case-insensitive, null-safe) covers `[EPIC]` and `EPIC:`; watchdog prompt STEP 1.5 C names both. 13 new test cases, 1683/1683 pass. Merging self-deploys jengo-agi, so it waits for the owner's go-ahead (hard rule 6).
- Until it is deployed, an `EPIC:` ticket can still trip the counter: route it by hand.

## Task-side handling used
The epic's deliverable (rewriting four child tasks from a picture) was done and read back clean; no code, no PR. Review of a no-PR spec epic has no useful verdict, so the watchdog moved it to `feedback` with one comment and the real open decision (sprint membership of the blocker task) for the owner.

## Gate trap noticed
`PUT status=feedback` from `review` returned HTTP 422 `{"gate":"comment","missing":["comment"]}` even though 9 comments existed: the gate wants a comment posted AFTER the most recent status change (the last comment, 00:34:59, predated the move to review at 00:35:04). It is not a score gate, so the SCORE-GATE repair (PUT the missing fields) does not apply. Post the comment first, then the status PUT. The same rule is already documented for busy -> review on lane-rule boards; it applies to every agent status move.

## Connections
- Prompt STEP 1.5 C (epic coherence tracker) in `AgentCoordinator.BuildWatchdogPrompt`.
- `loop-threshold-counts-linear-pipeline-as-loop.md` (SeenStatuses-gated counting).
- Confidence monitor bounce: task 5275; sibling effect on 5142 (task 5522).

## Actionable Takeaways
- A watchdog on an `EPIC:`-titled task is a false positive until proven otherwise: check the title against the exemption before any log diving.
- Never trust a "last status: review" in the watchdog prompt as proof a review ran; check for a review log.
