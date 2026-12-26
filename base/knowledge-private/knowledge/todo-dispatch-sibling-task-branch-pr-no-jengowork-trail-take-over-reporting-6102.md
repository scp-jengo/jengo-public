# TODO dispatch races a sibling `task/<id>` PR that never touched the JengoWork task: close yours, but take over the reporting (task 6102)

**Date:** 2026-10-21 · **Repo:** <github-org>/taskmanager · **Task:** 6102 (4 stale PlanBlockedLaneApiTests, one-line test fix)

## What happened
- Dispatch at 11:16Z. At 11:20Z `gh pr list --search 6102` (right account, via `git credential fill`) returned `[]`, so I opened draft PR #644 and posted "Started: #644".
- At 11:24Z a ready, non-draft PR #645 appeared on branch `task/6102` (commit authored 11:13Z, PR body "Resolves JengoWork task #6102 (Sprint #27)", Claude co-author, pushed under the owner account). It carried the same two literal changes (implementation/review confidence 90 -> 50) plus a slightly different doc comment and an AGENT_PROGRESS entry.
- The PRE-FINALIZE re-check (a second `gh pr list --search`) found it. The activity log (`GET /api/items/{id}/activity`, newest first) and the comment list showed that session had posted nothing and moved nothing, so JengoWork knew only about my #644.

## The gap in the standing rule
The FRESH-CONCURRENT-DISPATCH / PRE-FINALIZE rules say: if the sibling is equivalent, close yours and leave the sibling's ClickUp comment and status untouched, because the sibling session's trail already covers the task. That assumes the sibling reported to the task. A UI-side "resolve with Claude" session that opens a `task/<id>` PR may never write a comment or a status move. Following the rule literally would have left the task at `execute backlog` forever, with a "Started: #644" comment pointing at a closed PR.

## What to do instead
1. Diff the sibling against yours (`git fetch origin task/<id>`, `git diff HEAD origin/task/<id>` on the code files). If only comments differ, the evidence you gathered transfers; state that limit in the score rationale.
2. Close YOUR OWN PR (`gh pr close N --delete-branch --comment ...`). Never close or push to the human-owned `task/<id>` PR.
3. Check `/api/items/{id}/activity` and the comment list. If the sibling left no trail: post ONE comment that names the surviving PR, says yours was closed and the earlier "Started" comment is superseded, gives the result, and gives the score rationale.
4. Do the finish move yourself (board 3: PUT `implementation_confidence`, then PUT status `execute ready`; it auto-advanced to `review backlog`) and verify with a fresh GET.
5. If the sibling DID comment or move the task: skip step 3 and 4, exactly as the standing rule says.

## Tells
- Branch name is exactly `task/<id>` (no slug), PR title `task #<id>: ...`, PR body starts "Resolves JengoWork task #<id> (Sprint #N)".
- `origin` gains new `task/<id>` branches during `git fetch` while you work.
- `implementation_confidence` may already be non-null on the task without any matching activity entry; do not read it as proof the sibling finished.

Related: `taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready-review-status-missing-orphan-worktree-adopted.md` (the board 3 finish move), `taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment.md`, and the PRE-FINALIZE DUPLICATE-DISPATCH RE-CHECK in the TODO dispatch prompt (task 869efnhaz).
