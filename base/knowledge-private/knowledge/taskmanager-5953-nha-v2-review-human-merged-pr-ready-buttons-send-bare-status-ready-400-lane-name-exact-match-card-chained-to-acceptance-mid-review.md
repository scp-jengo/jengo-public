# TaskManager 5953: reviewing a human-merged PR against a checklist task; `status: "ready"` is not a lane on board 3

Date: 2026-10-21. Task 5953 (Needs Human Attention v2), PR #682 in <github-org>/taskmanager, opened and merged by the owner's account (conflicts fixed in PR #689) at 18:41Z, no tests, no review.

## What happened
The dispatch carried the TODO template while the card sat in `review backlog` (`execute ready -> review backlog`, fire retry). Read live status first: it was a review job. My own earlier execute session had left a stale draft PR (#573) and an uncommitted worktree (last write 20 Oct), so there was no live concurrent session. The merged PR #682 delivered 4 of 7 checklist items as collapsed sections, but:

- Draft "Ready" and Future-work "Ready" call `api.quickTriage(id, { status: 'ready' })`. The v2 PUT matches a lane by `name.ToLower().Replace(" ", "") == Norm(status)` (ClickUpV2Controller, `Norm`). Board 3 has `draft ready`, `schedule ready`, `plan ready`, ... and no lane named `ready`, so every click is `400: status 'ready' does not exist on this list`. The default board template DOES have a lane called `ready`, which is why a smoke test on a default board would pass.
- Quick-add took the lane from the first existing draft card, so on an empty draft lane no request is sent and no error shows.
- The draft section re-listed cards that the draft column (task 5993) already shows: the code comment claimed one-place-only, the filter excluded `allClassified` but drafts are deliberately not in it.
- Plan sprint dropdown on plan cards, Approve/Reject-only purple column and the blue column were not built at all; the gray column keyed actions to chip keys, and `ChipOfStage` folds Schedule into prioritize and Plan into execute, so per-phase rules cannot be expressed from the chip.

While I was reviewing (about 20 min), the Jengo key moved the card `review backlog -> review ready -> testing ready -> deployed -> acceptance` in 4 minutes with no comment and `handler-runs` rows `superseded`. Scores had been bulk-set to 80 by one edit at 19:19Z.

## How I proved it
Throwaway local instance (vite build into `TaskManager.Api/wwwroot`, API on a spare port with a throwaway SQLite, `Start-Process -PassThru`, stopped by PID only). The default template has a lane `ready`; to mimic board 3 I renamed it `draft ready` directly in the SQLite file, then drove the screen with Playwright and recorded PUT/POST bodies: `{"status":"ready"}` -> 400 twice, 0 POSTs on the empty-lane add, the same 2 cards in column and section. Baselines: the 1 backend red (`ApprovalCard_approveLaneId_...`) and the 1 vitest red (task 5535 intervene link) are identical on develop before the PR (`c8bb5ad6`).

## Handling
- Comment-first is not enough for the back-step: one `invoke_action(action="execute", target_lane_id=37, comment=<verdict>)` from `acceptance` returned `execute backlog` and posted the comment (the lane allows it for agents, state `gated` until a comment rides the call).
- Scores before the move with `update_task` (no status): `implementation_confidence` 80 -> 35 (the earlier value was set before anyone checked the asks), `review_confidence` 80 -> 90.
- Closed my own stale draft PR (#573) with a comment, branch kept, so the next execute run does not "push to the existing PR" onto a design that no longer matches develop. One short comment on the merged PR pointing at the task.
- `report_handler_outcome` is documented for Refinement/Quotation states only; not used for the review lane (the task comment is the trail).

## Timing traps
`tsc -b` took 3m44s and `vite build` 2m48s on this host; running vitest while `dotnet build` ran gave `Failed to start forks worker ... Timeout waiting for worker to respond` (no tests ran). Re-run vitest alone. Junction `node_modules` from a worktree with an identical `package-lock.json` (taskmanager-5669) and `cmd /c rmdir` it before `git worktree remove`.

## Reuse
When a checklist task's PR is already merged by a human, review the ASKS, not the diff: list each checklist line, mark met / partial / missing by reading the merged code, then reproduce every button path once in a real browser. A lane-name argument typed as a bare word ("ready", "next") is the first thing to check against the live board's lane names. Related: [[taskmanager-board3-agent-finish-move-is-execute-ready-not-review-5972]], knowledge `taskmanager-5993-review-nha-draft-column-pr684-changes-requested-shared-classification-and-board3-back-step-comment-in-call.md`.
