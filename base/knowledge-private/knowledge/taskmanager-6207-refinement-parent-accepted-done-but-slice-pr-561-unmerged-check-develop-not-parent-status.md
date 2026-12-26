# TaskManager 6207: a follow-up slice depends on a PR that is not on develop, although its parent is "done"

Date: 2026-10-22. Board 3 (Jengo Work), refinement handler pass under the TODO template. Task 6207 = slice 2 of 5799 (access cascades down the folder and Project tree).

## What happened
- The earlier schedule pass (comment 31678) said: refine once PR #561 (root folders, slice 1 of 5799) merges.
- the owner pulled the card to schedule ready on 22 Oct 20:37 UTC. At that time 5799 was `done` (accepted 15:24 UTC, `tested_accepted`), but:
  - the only merged PR for 5799 was #665, a 25-line sidebar test file (the nesting itself shipped earlier via 5972);
  - #561 was still a draft, `mergeable: CONFLICTING`, branch cfd75bd2, last remote test run listed 92 failures not red on the develop baseline;
  - `git grep -i rootfolder origin/develop` found only frontend variable names; no `Folder.ProjectId = 0` model, no docs/root-folders.md.
- So the premise "slice 1 is merged" was false even though the parent task status said done.

## How to check a "builds on slice 1" claim (3 cheap commands, no checkout)
1. `git fetch origin develop` then `git grep -n <the feature's noun> origin/develop -- '*.cs' '*.md'`.
2. `git merge-base --is-ancestor origin/<slice-branch> origin/develop && echo IN || echo NOT-IN`.
3. `gh pr view <N> --json state,isDraft,mergeable,mergedAt` (<ci-account> repos: token from `git credential fill`, inline GH_TOKEN).
Do not trust the parent task's lane: an acceptance can be signed off on a test PR while the real slice is still a draft.

## Decision taken in the pass
- Wrote the Definition of Ready against develop plus the #561 design (docs/root-folders.md read from the branch with `git show origin/<branch>:path`), and made the dependency explicit instead of stalling: filed a prerequisite task (6271, land #561) and linked it with add_task_blocker (task waits on blocker). Reserved needs-input for questions with no sensible default.
- Split the 21-effort ticket along the seams the ticket text already had: engine (stays 6207, effort 13), Access dialog (6272), name-only visibility on read paths (6273). Children are blocked by the engine.

## Design notes worth reusing (cascade of access down a placement tree)
- Keep BoardAccess as the effective row and BoardGrant as paths; add a stored ContainerGrants table as source of truth and derive inherited paths with NEW source types (folder_cascade, project_cascade). Do not add them to GrantSources.All: SharesController validates scopeType against it.
- Only HOME placements inherit; linked placements never do and never trigger a recompute.
- Restricted boards: skip inheritance (an admin-set folder grant must not open a board whose owner switched the admin override off). This reversed the earlier scoring pass's default; say so in the description.
- Moves: 409 `access_change_needs_confirmation` with the preview unless the same request carries `confirmed: true`; a move that changes nobody's access applies as before, so existing clients and MCP tools keep working.
- Placement-write sites on develop 48ffd8af: board create/update (BoardsController, ProjectPlacement.PlaceBoardAsync), ProjectStructureController PUT boards/{id} and POST folders/{id}/move, FoldersController PUT and DELETE (delete lifts boards, placements and nested Projects), ProjectsController PUT {id}/move, BoardSharing.ForgetBoardAsync, boot ProjectsMigration. Add an idempotent boot reconcile so a missed site cannot drift.

## Platform behaviour seen again
- `report_handler_outcome` with the prompt's `run-...` id: 404; the activity log had no `dispatched` event, so comment-only fallback.
- The card was moved refinement backlog -> plan backlog by the owner's account about a minute after the schedule move and before the description edit (same as 6217). Never request a lane move after that.
- A task created with `status: draft` does not stay in draft: draft -> draft ready -> prioritize backlog automatically and the Prioritize handler is dispatched. Do not write "sits in draft" in a comment; check `get_task_activity` of the new task first.
- `update_task` description replace returns the stored text; ASCII-only avoided the known mojibake.

Related: taskmanager-6217-schedule-rule-refined-split-6267-6268, jengowork-handler-outcome-use-sh-agent-id-from-activity-dispatched-event-when-prompt-dispatch-id-404s-6251.
