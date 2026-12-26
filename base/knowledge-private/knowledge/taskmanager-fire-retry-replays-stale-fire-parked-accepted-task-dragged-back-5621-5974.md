# TaskManager: the automatic fire retry replays a stale fire and drags a parked, accepted task back (task 5621 -> bug 5974)

Date: 2026-10-20. Board 3 (Jengo Work / Task Manager).

## What happened
Task 5621 (task blockers) was fully shipped: PR #485 merged 2026-10-17, the owner set human_acceptance = tested_accepted the same day.
Its original 'todo' fire had failed 5 times (file_conflict: another session on the same repo touched docs/mcp-parity.md).
Days later the automatic fire retry (task 5524) replayed that fire anyway and moved the task acceptance -> execute backlog (session of 2026-10-19), and after an agent parked it in 'execute input' it moved it again 'execute input' -> 'execute backlog' (2026-10-20 07:19Z) and dispatched a new TODO session.

## Why it is a trap
- The retry never checks that the task is still in the lane the fire was queued for, nor that it is parked or accepted.
- Parking in a human-input lane does NOT stop it. The park survives only until the next retry.
- 'execute backlog' -> 'acceptance' is a 403 ("not in the allowed transitions configured for this lane"), so a TODO session cannot undo the damage; walking forward lane by lane would re-run review/testing/deploy on merged work.
- The dispatched session sees: status todo-ish, PR MERGED, human_acceptance tested_accepted, no human failure comment after mergedAt. Correct handling is the terminal-status misfire branch: no new PR, no re-implementation.

## What to do when you see it
1. Confirm via GET task: human_acceptance, PR state (gh pr view), merge commit is an ancestor of origin/develop (fetch with an explicit refspec, `git fetch origin +refs/heads/develop:refs/remotes/origin/develop`), deliverables still present.
2. Try the PUT to 'acceptance' once; expect the 403. Do not walk the lanes.
3. Post a `**What I need from you:**` comment and park in 'execute input'. Do not re-diagnose from scratch each time.
4. The root-cause fix is task 5974 (retry must skip superseded fires). Do not file a second bug; reference 5974.

## Tooling gotchas hit in this session
- Git Bash rewrites a leading `/api/...` argument into `C:/Program Files/Git/api/...`: set MSYS_NO_PATHCONV=1 when passing API paths to a Python helper from bash.
- `python -I` drops PYTHONPATH, so a helper module next to the script is not importable; use `python -X utf8` with PYTHONPATH instead.
- A task-id-stamped body file (comment_<id>_body.json) can already exist from an earlier session: always overwrite with Write and read back the first line before the POST.

Related: [[taskmanager-approved-hold-returns-task-to-todo-hop-todo-busy-review-lands-4969]]
