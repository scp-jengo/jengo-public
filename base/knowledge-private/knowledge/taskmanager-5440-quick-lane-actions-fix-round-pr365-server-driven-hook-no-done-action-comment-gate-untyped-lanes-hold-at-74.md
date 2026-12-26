---
title: TaskManager 5440 quick lane actions (PR #365) - a button row must be driven by GET /actions, not guessed keys; no `done` action exists, backward moves need a comment, untyped lanes are the norm; honest 74 parks the fix round at feedback
source: JengoWork task 5440 (board 3), TODO dispatch after CHANGES REQUESTED, PR <github-org>/taskmanager#365, 2026-10-14
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, frontend, task-detail, workflow-actions, comment-gate, backward-map, untyped-lanes, crlf-merge, advance-hold, scratch-instance, playwright, adopted-wip]
relevance_to_jengo: Every remaining child of epic 5413 (task detail templates, 5441 plan-lane template, the 5428/5429 menus) puts buttons on the detail panel that call the workflow action endpoint. The first version of 5440 shipped four buttons that were all dead because the author guessed server behaviour; the five facts below are what the server really does.
---

# What the first version got wrong (reviewed in a real browser, every click ended in an error banner)

1. **There is no `done` workflow action.** `WorkflowActionCatalog` has no `done` key; `POST /api/items/{id}/actions/done` is 404 "unknown workflow action". `accept` is the only route to done and it has two destinations (acceptance, done). The #5429 "..." quick-mark called `done` too, so it was dead since it merged. A human lane may only PROPOSE done: send to acceptance (`targetSwimlaneId`), a human signs it off there.
2. **Any backward or explanation-lane move needs the actor's own comment** (422 gate "you need to add a comment explaining your move"). `override: true` does not open it, and a comment posted before the task entered the lane does not count. So the button needs a reason box; sent as `comment` in the action body.
3. **The backward map is narrow.** From `quotation approval` the only valid back-step is Refine; `prioritize` is 403 `backward_transition` even for an admin with `override`. A "Re-prioritize" button on an approval lane is therefore disabled by the server, not by the UI.
4. **`refine` lands in `refined`**, the refinement backlog, not draft. "Back to draft" has no catalog action: it is a plain lane move to the board's draft lane (`stage` "draft" or name "draft"), reached through the panel's own `onChangeLane`.
5. **Board 3 lanes are UNTYPED** (`laneType` null). A row gated on `laneType === 'human-input'` never appears there. The server reads untyped lanes by execution mode (`waiting` = parked on an answer) or by the canonical sign-off names (`quotation approval`, `quotation`, `prioritized`, `accept obsolete`): `HumanViewController.ColumnOf`, `VerifyGateService.IsHumanInputLane`. A typed lane answers by its type, and any other type is explicitly not a human step.

# The pattern that works (frontend only)

- `useQuickLaneActions` hook (loads `api.workflowActions(itemId)` when the lane is a human step, re-reads on `refreshKey`), `quickLaneActionRules.ts` (pure rules: which lane kind, which server action each button stands for, narrowing a target list, lock reason), `LaneQuickActionsRow` (the compact row). The "..." menu uses the SAME hook, so Done means the same wherever it is clicked.
- A move the server locks stays visible, disabled, with the server's first non-advisory failure as tooltip (explain, never hide: an unscored task cannot leave an input lane toward acceptance).
- Reversible moves with nothing left to ask (Re-prioritize when the server needs nothing) go at once; everything that needs words, and the terminal Done/Obsolete, open the existing `WorkflowActionDialog`, which gained an optional `invoke` prop so a non-catalog move (back to draft) can reuse the dialog as reason box + confirmation.
- Back-to-draft posts the reason via `api.addComment` first, then `onChangeLane`; a `postedReason` ref stops a retry after a refusal from posting the same comment twice.

# Verification recipe (20/20 in real Chromium, ~25 min)

- Scratch instance from the worktree: `npm run build` (into TaskManager.Api/wwwroot), `dotnet build --no-incremental`, then `ASPNETCORE_ENVIRONMENT=Development ASPNETCORE_URLS=http://<ip-address>:5440 ConnectionStrings__Default="Data Source=C:/temp/<id>.db" dotnet bin/Debug/net10.0/TaskManager.Api.dll --contentRoot <worktree>/TaskManager.Api` (the TFM is **net10.0**, not net9.0). `Auth:DevUser` signs in; seed through the API on a board made from the default template (untyped lanes like board 3). Kill the listener by its PID from `netstat -ano`, never by image name.
- `scripts/verify-5440-quick-lane-actions.py` asserts the RESULT (lane after the click via `GET /api/tasks/{id}`, comment list), the confirmation-before-request order, and that every button's enabled state equals what `/actions` says is takeable.
- Screenshots go to the task via `POST /api/items/{id}/attachments` (multipart `file`, API key header): 200 with a version record.

# Merge trap (adopted dead-session WIP)

The previous session died uncommitted 35 minutes earlier; its worktree (`taskmanager-5440`, branch `work/5440-fix-round`) held the whole fix, untracked new files included (stable `git status` hash across checks + file mtimes 35 min old = dead). Develop had meanwhile changed `TaskDetailPanel.test.tsx` from LF to **CRLF** wholesale (#366, +1884/-1751), so the merge conflicted over the entire file. What worked: take `git show base/ours/theirs` into temp files, convert theirs to LF, `git merge-file -p ours base theirs` (conflict only where both sides appended at EOF - keep both), then convert the result back to CRLF so the PR diff stays +213/-2. `git merge-file` follows `merge.conflictstyle=diff3` here: strip the `|||||||` line too. Also: my conflict filter that dropped lines containing `quickMarkBusy` deleted the `useState` line #366 still used (`setQuickMarkBusy`, capital Q, did not match my own grep); `tsc -b` caught nothing only because I restored it before running it - grep case-insensitively before deleting state.

# Finishing on board 3 (second sighting of the hold)

todo -> review is 403 (not an allowed transition); `busy` works and stores the score; busy -> review then answers 403 "held for human approval (implementation_confidence 74 < threshold 80)". An earlier session had set 88 on the first, broken version; the honest re-score of the fixed one was lower because of a real open product question (Re-prioritize from an approval lane is blocked by the backend map) and no non-admin / live-board run. Did NOT raise the score; posted the one-line ask + the decision, parked at `feedback` (allowed from busy), PR left ready and mergeable. See [[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]] and [[taskmanager-5374-editor-lane-fixed-at-open-empty-lane-pane-pr321-and-advance-hold-blocks-busy-to-review]].

# Reuse

Before wiring any detail-panel button to a workflow action: GET `/api/items/{id}/actions` on the target board, read which keys, targets, comment/score gates and backward edges exist, and derive visibility from that payload and from the lane the way the server does. Related: [[taskmanager-5428-move-menu-valid-destinations-pr350-dead-session-wip-adopted-across-5417-restructure-and-confidence-hold-at-68]] (same "valid destinations only" rule for the move menu), [[taskmanager-5415-fix-round-v23-template-typed-ready-lane-phasename-fallback-applier-fills-null-typing-three-sessions-one-pr]] (typed vs untyped template lanes).
