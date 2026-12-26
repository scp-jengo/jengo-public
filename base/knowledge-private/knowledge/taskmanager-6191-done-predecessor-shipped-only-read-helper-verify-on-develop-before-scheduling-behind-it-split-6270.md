# TaskManager 6191: a DONE predecessor can have shipped only a fragment - verify on develop before scheduling "behind" it

**Date:** 2026-10-22. **Task:** JengoWork 6191 (epic boards: auto-move + roadmap), refinement handler. **Outcome:** 6191 refined as the roadmap slice only; the never-built part split into 6270.

## What happened
The schedule pass on 6191 (2026-10-21) said "the epic auto-move is owned by 5674, the roadmap cannot start before it lands". By the time refinement ran, 5674 was `done` (accepted by a human 2026-10-22 15:14 UTC), so the premise looked satisfied. It was not:
- PR #683 (the only merged code for 5674, 10 files, +170 lines) added the `human` board type, `EpicService.DerivedStatusAsync` and a `derivedEpicStatus` field on the task-detail DTO. `git grep derivedEpicStatus origin/develop -- frontend/src` finds nothing: no UI reads it.
- The epics board template (`DefaultBoardFactory.EpicsLanes`: draft / epic backlog / refining / in progress / done / archive) is unchanged and cards are moved by hand; no sync hook, no sweep, no done-cascade (`git grep -i "EpicLifecycle|epic_lifecycle"` = 0 hits).
- The design for all of it sits in draft PR #557 (one doc file). The review of #683 had listed these gaps (comment 31757) and the task still went to done a day later.
- `DerivedStatusAsync` has a bug: children "done + acceptance" (or "obsolete + acceptance") match none of the all-terminal / all-acceptance rules and fall through to backlog/in_progress.

## Rule
When a ticket's scheduling or scope rests on "predecessor X delivers Y", a `done` status is not evidence that Y exists. Check the merged diff (`git diff <merge>^1 <merge> --stat`), grep the named symbols/fields on `origin/develop` (use `git grep origin/develop`, the base checkout is stale), and look for open draft PRs that hold the real design. If Y is missing, make it its own ticket (create_task, English, full DoR, no scores so the prioritize pass scores it) and correct the earlier comment openly in the refinement comment.

## Handler mechanics seen again
- `report_handler_outcome` with the `run-...` id from the prompt contract answered 404; `get_task_activity` had no `dispatched` event, so there was no `sh-` id to try: outcome went out as a task comment (comment 32400).
- The task was moved refinement backlog -> plan backlog by the connector account (shown as the owner) 4 minutes BEFORE my description PUT, so the PUT response already read `plan backlog`. Read `.status` off the first PUT response before choosing whether to ask for a lane.
- Meeting-sourced task: the transcript (`C:\meeting\transcripts\meeting-6SS8RT-2026-10-21.md`, lines 408-438) was the source of the scope; the screenshots at 08:04-08:05 showed an unrelated Claude-login screen, not a mock-up.

Related: [[taskmanager-base-checkout-stale-on-main-grep-false-negative-use-git-grep-origin-develop-6269]], [[taskmanager-6259-refinement-fast-pass-reuse-is-name-keyed-phase-typed-board-3-never-fast-passes-prioritize-scored-v13-e13-u8-ic75]].
