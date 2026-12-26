---
title: TaskManager 5996 - "approval states must show Approve and Reject" triaged V8/E5/U8/IC72; the task-detail banner shows Approve/Reject only on human-approval lanes (input lanes get a comment box), and its handlers guess a transition and silently do nothing when the list is empty
source: JengoWork task 5996 (board 3, TaskManager), TODO-labelled dispatch at `prioritize backlog`, session agent-2d5ddb, 2026-10-20 (live meeting A8NAKO)
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, prioritization-lane, score-first-triage, lane-aware-header, human-input-lane, approve-reject, workflow-actions, intermittent-ui, board-3, dispatch-label]
relevance_to_jengo: whoever refines or implements 5996 (start with a live repro of the flicker, then decide what Approve/Reject mean on an input lane); any score-first pass on a "button missing" bug; anyone who trusts `detail.transitions[0]` as "the forward move"
---

# 5996 - tasks needing approval must show explicit Approve and Reject buttons (V8 / E5 / U8 / IC72)

## What happened
- Created from live meeting A8NAKO (2026-10-20) at `prioritize backlog` by the automatic fire retry; the prompt said "implement", the transition context held the lane text. Same dispatch-label trap as 5534 / 5811 / 5903 / 5944 / 5987: the live status decides, so this was a score-first pass (no worktree, no PR, no code).
- One PUT `{"value":8,"effort":5,"urgency":8,"intent_confidence":72}` echoed 200, status unchanged, `advance_hold_stage` null; a re-GET 6 s later was identical. No confidence hold fired at 72 (< 80), same as 5985 (IC72) and 5987 (IC75) earlier the same day. The later `PUT status="prioritize ready"` echoed `schedule backlog` (the lane pipeline hops on), re-GET confirmed.

## What the code says (origin/develop 73fd6199, read only, nothing run)
1. **The banner is keyed on `laneType`.** `frontend/src/LaneAwareTaskHeader.tsx` (task 5419, PR #469) returns null for agents and for lanes with no type. `human-approval` lanes (`... approval`) get Approve/Reject (`lane-header-approve` / `lane-header-reject`); review lanes get OK/Not OK; **`human-input` lanes get only a textarea + Submit**. the owner's example was `execute input` -> `execute backlog` by typing "approve", i.e. an input lane. That is the reported gap.
2. **Board 3 is fully typed.** `GET /api/boards/3/swimlanes` shows every lane with a `laneType` (backlog / human-input / human-approval / ready / blocked / option / final). The comment in `quickLaneActionRules.ts` ("untyped lane ... board 3 today") is stale, and `humanLaneKindOf` and the header use two different derivations of "this is a human step".
3. **Approve/Reject guess the move.** `TaskDetailPanel.tsx` (~line 1680): `onApprove` = advance-hold resolve, else `detail.transitions[0]`; `onReject` = `detail.transitions.at(-1)`. Both are `if (t) void changeLane(...)`: with an empty `transitions` they silently do nothing. A likely cause of "now the approve button isn't working... oh, now it is". Same class of defect as the 5412 review finding (inline Approve guesses the first forward action).
4. **The approvals inbox does it properly but gates on loading.** `ApprovalInbox.tsx` takes forward/backward keys from `api.workflowActions(id)` (`/api/items/{id}/actions`), but `approveReady = !actionsLoading && !!approveKey`, so Approve is disabled until the actions resolve. Second candidate for the flicker.
5. "Decide" in the owner's sentence is the Human-attention card button (`humanView.actionDecide`), which opens the detail slide-over; there the banner above applies.
- Not found: no open PR for this (searched `approve reject`, lane header, human; #466 is the older open lane-aware layout PR and overlaps the area), no branch, worktree or commit mentioning 5996.

## Scoring decision
- V8 (daily friction on the one human in the loop), E5 (buttons on input lanes, move to server actions, disabled/error states, tests + browser run), U8 (hit live in a meeting), IC72.
- Intent below 80 because: (1) every input lane or only decision-type questions, (2) what Reject does on an input lane (which lane, comment required), (3) the flicker is inferred from code, not reproduced live. Unknown to me: what actually moves the task when a human types "approve" on an input lane (probably the agent side reading the comment, not a server rule; grep of the TaskManager server found no approve-keyword handling).

## Reusable
1. For a "button missing / sometimes missing" bug: read the component's render guard first (`isAgent || !laneType` here), then the handler (`transitions[0]` guess + silent `if (t)`), then the sibling surface that does it right (`ApprovalInbox`). Three cheap reads gave the whole suspect list.
2. Check lane typing with `GET /api/boards/{id}/swimlanes` before believing a code comment about "untyped lanes".
3. Do not announce a lane in the rationale comment before the status echo: "moving to prioritize ready" was fine (the move landed) but the task ended in `schedule backlog`.

## Links
- taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944.md
- taskmanager-5987-sprint-add-tasks-any-status-picker-already-fixed-by-5847-card-detail-shortcuts-gate-on-stage-plan-inverted-on-board3-triaged-v5-e3-u5-ic75.md
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
- taskmanager-5903-subtasks-loading-blocks-triaged-v5-e3-u5-ic85-panel-has-no-loop-score-write-auto-advances-past-prioritized.md
