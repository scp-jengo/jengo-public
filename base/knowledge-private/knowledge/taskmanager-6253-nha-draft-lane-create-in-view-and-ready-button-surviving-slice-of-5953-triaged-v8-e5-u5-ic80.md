---
title: TaskManager 6253 - NHA draft lane: create-in-view + Ready button are the surviving slice of 5953, triaged V8/E5/U5/IC80
source: JengoWork task 6253 (board 3, live meeting V14X8E 2026-10-22), prioritize pass dispatched under the TODO template
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, human-attention-view, draft-lane, ready-button, board-3, prioritize-pass, lane-name-exact-match]
relevance_to_jengo: the next refinement/execute run starts from a verified code map instead of re-deriving why the draft Ready button and quick-add do nothing on board 3
---

# TaskManager 6253 - draft lane create + Ready button in the Needs Human Attention view

## What happened
Task 6253 arrived as `draft ready -> prioritize backlog` (scores null, 0 comments, `CorrelationId auto-6253-...`) under the TODO implementation template. Live status said `prioritize backlog`, so it was a score-first triage: no worktree, no PR, no code. `update_task` V8/E5/U5/IC80 stored as sent (all on the 1,2,3,5,8,13 scale), one TL;DR comment (32303), then `status: "prioritize ready"` -> 200, task came back in `schedule backlog` (auto-advance, same as 5989/6251).

## Verified on develop 48ffd8af (frontend/src/HumanAttentionView.tsx, TaskManager.Api/Controllers/HumanViewController.cs)
1. **Draft column cards (task 5993) have no Ready.** `case 'draft'` in the card actions renders Open only ("handing a draft on happens in the task").
2. **Quick-add does nothing on an empty draft lane.** The collapsed Draft section (task 5953, PR #682) has an add row, but `createDraftTask` takes the lane from `data.draftItems[0].laneId` and returns silently when there is none. With cards present the id is that card's lane, which can be `draft ready`, because `draftItems` is built from `Stage == Draft` without `IsDraftLane` (both lanes share the Draft phase).
3. **Section Ready is dead on board 3.** `moveDraftToReady` calls `api.quickTriage(id, { status: 'ready' })`; the v2 PUT matches lane names exactly, board 3's lane is `draft ready` -> 400. A default-template board has a literal `ready` lane, so a smoke test there passes.
4. **Two draft surfaces** (column first, collapsed section at the bottom) show the same cards.

## Lineage and overlap
- 6253 is the second half of the "remaining work for the execute run" list in my 5953 review comment (Ready buttons resolve the real draft-ready lane by lane type; quick-add in the board's draft lane incl. empty; one draft surface). 5953 itself went back to `acceptance` on 2026-10-22 ~15:14Z with that list still unbuilt on develop.
- 6254 (buttons must match the kind of input) says "Draft lane: Ready (covered by separate task)" = 6253. Keep it out of 6254.
- No open PR covers it (search "6253", "draft", "Ready button", "human attention"; <ci-account> token from `git credential fill`, the ambient gh account was <ambient-account>).

## Implications for the executor
- Server: expose the board's draft lane id and its draft-ready lane (resolve with `IsDraftLane` + lane type ready in the Draft phase) so an EMPTY draft lane still has a create target; for the home (cross-board) scope put the ready target on each card, since there is no single board. A frontend-only variant (read board swimlanes by `laneType`/`stage`) works for board scope only.
- Frontend: add row on the draft column header, Ready on `case 'draft'` cards, show server refusals, retire the duplicate section. Update the "Open only" and 4-column assertions in `HumanAttentionView.test.tsx`; PR #682 shipped no tests.
- Confirm with whoever refines: column-only vs column + section (inferred: column only), and that the home scope may lack the add row.

## Connections
- [[taskmanager-5953-nha-v2-review-human-merged-pr-ready-buttons-send-bare-status-ready-400-lane-name-exact-match-card-chained-to-acceptance-mid-review]]
- [[taskmanager-score-pass-rationale-comment-must-use-scale-values-server-snaps-4-to-3-6-to-5-5989]]

## Process datapoint
`get_task_activity` for this task showed `created`, `moved draft -> draft ready` (human), `assigned`, then my own events - no `dispatched` event carrying an `sh-` agent id, so there was no handler run to report to; `report_handler_outcome` was skipped (it would have posted a second comment). Check the activity log for a `dispatched` event before concluding a handler id is dead.
