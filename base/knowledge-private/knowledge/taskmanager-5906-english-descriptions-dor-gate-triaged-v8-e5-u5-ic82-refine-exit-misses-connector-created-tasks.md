---
title: TaskManager 5906 (enforce English task descriptions in the Definition of Ready) - the DoR mechanism takes a new check type cheaply; the real design points are the gate lane, tasks that skip refinement, and two overlapping tickets
source: JengoWork task 5906 (board 3, TaskManager), TODO-labelled dispatch at `prioritization backlog`, session agent-6650a9, 2026-10-19
type: discovery
date_integrated: 2026-10-19
tags: [taskmanager, jengowork, definition-of-ready, language, english-only, triage, prioritization-lane, confidence-hold, board-language]
relevance_to_jengo: gives the refinement session of 5906 a verified starting point so it does not rebuild the gate engine, picks the right lane, and sequences against the two tickets that touch the same files
---

# 5906 - enforce English descriptions at the Definition of Ready

## What happened
- Created 07:59:37 straight into `prioritization backlog` (ChatGPT connector key, from meeting IERLFV), assigned to Jengo 11 s later, TODO-labelled dispatch. Live status decides, not the label: score-first pass, no code, no worktree, no PR (same trap as 5534, 5433, 5811).
- Scored V 8 / E 5 / U 5 / intent 82 in one PUT with no status field. 82 >= 80, so no hold: the server wrote `[CONFIDENCE] ... auto-advanced to 'prioritized'` and the ready-lane hop carried it on to `schedule backlog` within the same second. The rationale comment was written AFTER the echo and says exactly that.

## Verified on origin/develop (local clone is 542 commits behind - always read origin/develop)
- The DoR is a per-board checklist (`DefinitionOfReadyItems`, `IChecklistGateItem`). Check types live in `DorCheckTypes` (Entities.cs) and are evaluated by the pure `VerifyGateService.DorCheckPasses(checkType, WorkItem)`; unknown types pass. A new type is a constant + the `All` set + one switch arm + the frontend vocabulary (`frontend/src/api.ts`, en/nl labels). `has_subtasks` and `commercial_readiness` show the pattern for checks needing more than the WorkItem.
- Seeding: `DefaultBoardFactory.SeedChecklistGatesAsync` is idempotent per checklist - a board that already has ANY DoR row is left alone. So "default for almost all projects" needs a one-time backfill for existing boards; a plain re-seed will not reach them.
- No language-detection code exists in TaskManager. The only language logic is the AI-chat reply language (5716).
- The gate runs inside the move transaction, so detection must be synchronous and local: a stopword ratio, not an LLM. Server-side auto-translation is a different, bigger job (effort 13) and is not required: the refinement agent translates once the 422 `definition_of_ready` body names the failing row.

## Measured, not guessed (first list page of board 3, 100 tasks)
- A naive 30-word Dutch/English stopword ratio on descriptions of 25+ words: 82 English, 16 Dutch, 1 mixed, no tuning. Five of the Dutch ones were in `busy` at the time (5810, 5817, 5727, 5847, 5808), so the problem is live on the board that owns the rule.
- 5433 has an English TITLE over a Dutch DESCRIPTION: a title-only check misses it. The gate must read the description (and may add the title).
- Short quotes in the original language are allowed by the writing-style rule, so the detector must be a ratio with a margin, not "any Dutch word fails". Short or code-heavy text passes.

## Design points for refinement (defaults chosen in the triage comment, each cheap to flip)
1. Gate the refine EXIT (entry to `refined`), not entry to `next`: the refinement agent does the translating, so blocking before it runs deadlocks it. The task text says "refined / next"; this is the reading that works.
2. A refine-exit gate never sees tasks created straight into a later lane (connectors, agents: 5808 was created and claimed outside refinement). Add an advisory row at execution release; a one-off sweep of existing Dutch tasks is out of scope.
3. Per-board exception = delete the row today. The per-board language setting ticket (5444, `soon`, effort 2) is the clean home once built: the check then compares against the board language, default `en`. 5444 only covers what Jengo WRITES; this ticket is the enforcement leg for what humans and connectors create.
4. Sequencing: the WF-4 gates-on-phase_type ticket (5808, `busy`, branch `task/5808-gates-phase-type`) re-keys these gates and the seeds. Refine against its merge, or the VerifyGateService / DefaultBoardFactory edits will conflict.

## Reusable
1. Before sizing a "new gate", read how the existing gate engine adds a check type: it is usually one switch arm, and the real effort is the backfill and the false-positive tuning.
2. Sample the live data for the defect before scoring Value: 16/99 Dutch descriptions turned a plausible-sounding value into a measured one in one script.
3. When scores land with intent >= 80 the task moves on in the same second; read the activity trail (`GET /api/items/{id}/activity`) before writing the comment so it reports the real lane. At >= 80 there is no hold at all. (The 5808 triage comment reports that a score+status PUT at intent 72 also skipped the hold; not verified here - and never a reason to send a low score and a status together to get past the human approval.)

## Links
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
- taskmanager-5433-dor-dod-contract-engine-exists-gaps-are-verdict-overlays-versioning-triage-effort-13.md
- taskmanager-5904-related-tasks-section-triaged-v8-e8-u5-inverse-blocks-already-in-api-related-has-no-storage-yet.md
