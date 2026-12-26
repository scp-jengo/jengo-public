# Task 6053 (board 3): sprint start dispatched an execute run on a task that was already parked in "accept obsolete"

**Date:** 2026-10-22 | **Repo:** <github-org>/taskmanager | **Role:** TODO template, "plan backlog -> execute backlog"

## What happened
The dispatch said the owner moved the task plan backlog -> execute backlog at 03:48:14. `get_task` already showed
status `accept obsolete`, and `get_task_activity` explained it in two rows 0.01 s apart:
`plan backlog -> execute backlog "sprint 35 started"` followed by `execute backlog -> accept obsolete
"sprint 35 started - resumed in accept obsolete"`. The sprint start bounced the task through execute backlog (which
fires the dispatcher) and then restored the lane it had been in before sprint 28 ended. The dispatch therefore
describes a state that no longer exists.

## Why there was nothing to build
- the owner himself had proposed the task obsolete the day before (activity row "obsolescence proposed by the owner
  (human); waiting for a human to approve", 14:15 on 21 Oct) after commenting that "ideas" appears nowhere in JengoWork.
- PR #655 had already merged (13:13Z, author owner, 5 lines in `frontend/src/Sidebar.tsx`). That file is dead
  code: `App.tsx` mounts `AppSidebar`, and the only importer of `Sidebar.tsx` is `Sidebar.test.tsx`. So the PR added a
  "Tasks + ideas" button that is never rendered; the live sidebar and bundle are unchanged. This is exactly the
  "would only make the task look done" outcome the 12:02 comment had warned about, and the PR landed an hour before.
- `get_task_github_refs` shows the merged PR with no merged_in_version; `get_task` stayed `review_confidence: null`.

## Correct handling (what I did)
Comment only: say the dispatch was a sprint-start artefact, name PR #655 and why it has no visible effect, list what
remains for the human (approve obsolete, or name the real launcher tile). No status change, no scores, no PR,
no `approve_obsolete` (a human-only lane move; proposing and approving are two different people on purpose).

## Reuse
- First call on any "plan backlog -> execute backlog" dispatch: `get_task` status, then `get_task_activity`. A
  "sprint N started - resumed in <lane>" row means the real lane is the resumed one; route by that lane, not by the
  dispatch header. Sibling case where the task was delivered: [[taskmanager-5670-sprint-start-moves-delivered-task-into-execute-backlog-verify-redo-mutation-check-execute-ready]].
- `get_available_actions` still lists `execute` as available on an `accept obsolete` task; that is the sprint
  mechanism's doing, not a release for implementation.
- A merged PR on a ticket whose own comments say "wrong file" needs one check: is the touched file imported by the app
  entry point? `git grep -n "from './<File>'"` on origin/develop answers it in one call.
- Related: [[sprint-handling-agents-done-counter-not-lane-state-6220]].
