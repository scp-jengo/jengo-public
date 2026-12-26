# TaskManager 6071: review dispatch after the execute run already closed the redundant PR

Date: 2026-10-21. Board 3 (Jengo Work), PR #583 `feature/5429-quick-mark-obsolete-done-merged` (<github-org>/taskmanager).

## What happened
- Task 6071 was a "merge PR review" ticket for a stale re-merge of the quick-mark done/obsolete menu (PR #583, endpoint design from closed PR #347).
- Run 1 (execute lane): the owner answered the A/B ask with "if its already live this branch is obsolete and can be removed", the agent closed #583 (comment on the PR, branch deleted) and finished with `execute ready` -> landed in `review backlog` (10:51Z move to execute backlog, 12:23Z finish).
- Run 2 (this one): the generic TODO template arrived for the review dispatch (`execute ready -> review backlog`, "Automatic fire retry"). `handler-runs` was empty, no open PR, nothing to merge.

## What the review did
1. Read-back instead of trust: `gh pr view 583` = CLOSED, mergedAt null; `gh api .../git/ref/heads/<branch>` = 404 (<ci-account> token via `git credential fill`; the keyring account was <ambient-account>).
2. Liveness proof stronger than "it is on develop": `git merge-base --is-ancestor <PR #354 merge 758d56d> <sha from /api/version>` (live v762 sha 4a60e94) = true, so the feature is deployed, not just merged.
3. Duplicate check: `git grep -i "QuickMarkMenu\|quick-mark"` on origin/develop found no endpoint and no second menu; the only quick-mark code is #354's TaskCard overflow + TaskDetailPanel header (`invokeWorkflowAction(..., {override:true})`, `useQuickLaneActions`).
4. Finish: comment first, then one `PUT {"review_confidence":82,"status":"accept obsolete"}` -> 200, no err/gate, task landed in `accept obsolete` (activity: `moved review backlog -> accept obsolete`). Same finish as tasks 6068/6074/6070 (see [[taskmanager-board3-agent-finish-move-is-execute-ready-not-review-5972]]); `review ready` would have woken a tester for shipped work.

## The structural catch
"Board cards" is ambiguous in this frontend. `TaskCard.tsx` is used only by `TaskEditor.tsx` (the lane card list beside the detail) and `BatchReview.tsx`. The lane-column cards on the board itself are a different component, `Card` inside `BoardView.tsx`, which has only edit / copy-link quick buttons. So "the menu is live via #354 on TaskCard" is true, but "board cards carry the menu" is only true for the editor list. The review comment flagged this as a heads-up (a small follow-up on #354's override pattern, not the #583 design) instead of re-opening the owner's decision.

## Reuse
- Before calling a PR redundant because a sibling "already shipped the UI", find which component each PR touches (`git grep -n "<TaskCard"` vs the board's own `Card`) and name the surface exactly in the close-out.
- For "is it live", prefer `merge-base --is-ancestor <merge sha> <live sha from /api/version>` over reading develop.
- A review dispatch can arrive after the execute run already did the whole job: read `activity` + `handler-runs` first, verify by read-back, write one comment, one PUT, no worktree needed.
