---
title: TaskManager 5953 - Needs Human Attention v2 triaged V21/E21/U8/IC75; the human view classifies 3 columns today, the v2 spec needs 5 new groups, and five spec-vs-shipped forks need a default
source: JengoWork task 5953 (board 3, TaskManager), TODO-labelled dispatch at `prioritize backlog`, session agent-e46b3f, 2026-10-19
type: discovery
date_integrated: 2026-10-19
tags: [taskmanager, jengowork, needs-human-attention, workflow-v2, score-first-triage, human-view, prioritization-lane, gap-map]
relevance_to_jengo: whoever refines or builds 5953 (start from the gap map and the slices below); any session doing a score-first pass on board 3
---

# 5953 - Needs Human Attention v2 (draft + future-work lanes, red/green/gray columns, plan sprint dropdown)

## What happened
- TODO-labelled dispatch, live status `prioritize backlog`, transition "(created) -> prioritize backlog". Same dispatch-label trap as 5534 / 5811 / 5903 / 5944: the live status and the Transition Context decide, so this was a score-first pass (no worktree, no PR, no code).
- Creator had seeded V34 / E21 / U13 / IC90 (off-bucket values). Own judgement: V21 (>$1,000 bucket), E21 (days, kept), U8 (within days), IC75. All four in ONE PUT; the echo and a re-GET 6 s later showed no hold and no auto-advance (IC 75 < 80 did NOT park it this time, unlike 5811). Rationale comment, then `PUT status=prioritize ready`; the echo already read `schedule backlog` (lane pipeline hop, as in 5944).

## Gap map: v2 spec (jengo-knowledge-private/diagrams/jengowork-board3-workflow-v2.md, "Needs Human Attention screen") vs origin/develop eda0dbe3
- `HumanViewController` (1003 lines) derives exactly three human columns (`Column.Input/Approval/Acceptance`) plus release bundles (green rocket, Ship) plus the Jengo strip. `ColumnOf` returns null for draft, backlog-typed, ready, archive lanes ("explicitly not a human step"), and a blocked-typed lane maps to an INPUT card of kind `blocked`; dependency-blocked tasks go to a separate collapsed "Waiting on other tasks" list. So draft / future (someday+soon) / gray backlog / blue ready / red blocked / archival all need new server groups, with paging (the gray set across boards is large).
- `HumanAttentionView.tsx` (1156 lines) + `HumanAttention.css` + en/nl i18n + `HumanAttentionView.test.tsx` (~1430 lines). Collapsing exists per column (`collapsed` state); the layout has no "bottom collapsed" group.
- Reusable: `QuickTriage` (V/E/U selects + someday/soon/next/now via `api.quickTriage`, 5545/5726), the comment-first reject dialog (`commentPrompt`), A/B/C choice buttons (5543), sprint API (`api.sprints(boardId)`, `POST sprints/items/{id}/assign`). Not present: any create-item input inside the view, any generic Approve/Reject for plain approval lanes (only hold / quote / obsolete / acceptance have inline actions).

## The five forks (recommended defaults are in the task comment)
1. Green today = Release/Ship bundles; spec says green = archival only. Default: keep Ship, add done/obsolete as a separate collapsed archive group.
2. Blue column has no content in the spec. Default: tasks sitting in `... ready` lanes (non-empty = stuck hop).
3. Purple "Approve/Reject only" drops Change / Re-quote / Decide; the scheduling-hub card (someday/soon/next) is purple today, the spec puts it under pink. Default: follow the spec.
4. Plan dropdown semantics: pick = assign + advance; hide on kanban boards (task 5406 flow mode); per-board sprint lists at the HOME scope.
5. Ready / Approve / Reject move by lane name, but 5955 says the new lanes still have EMPTY default_transitions, and the draft-ready hop (5510 / 5802) was not live yet. Sequence 5953 after those.

## Overlap / sequencing
- Open PR #529 (5726, prioritize list under the Jengo strip) edits the same view -> merge conflict; #540 (canonical swimlane names) changes the lane vocabulary the name-derived classifier keys on. Check that board 3's new lanes carry `LaneType` before trusting the classifier (typed lanes are authoritative, untyped ones fall back to names like "prioritized" that no longer exist on board 3).
- Suggested slices: (1) server groups + collapsed bottom layout, (2) draft add + Ready + future-work lane, (3) gray manual actions + plan sprint dropdown, (4) purple / red / green.

## Reusable
- A creator-seeded score is not sacred: keep the field you agree with (effort 21), re-bucket the rest. Value/Urgency snap to the bucket numbers 1/8/21/55/144 in the UI (34 and 13 render as "legacy" options).
- Priority score = V x U / E^2 punishes big tasks (21*8/441 = 0.38 vs 5944's 7.1): slicing at refinement is what lifts it, so say so in the rationale.
