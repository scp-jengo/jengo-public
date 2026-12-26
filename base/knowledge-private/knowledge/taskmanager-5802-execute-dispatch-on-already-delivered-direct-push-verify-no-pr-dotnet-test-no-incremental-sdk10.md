# TaskManager 5802: execute dispatch on a ticket whose fix was already direct-pushed to develop

Date: 2026-10-21. Board 3 (Jengo Work), repo <github-org>/taskmanager.

## What happened
Task 5802 (ready lanes must always drain: advance on create-in-lane plus periodic sweep) reached
`execute backlog` after a quote approval. The ticket text still said "implement in a worktree,
open a PR". But an interactive session had already pushed the whole fix straight to develop days
earlier (commit 7dc923d, no PR, "Geimplementeerd en gepusht" comment from the owner's account), and a
later release had carried it into main and the live build.

## Pattern
When an execute dispatch finds an existing "implemented and pushed to develop" comment:
1. Do NOT invent a diff or an empty PR. Confirm the commit is an ancestor of origin/develop,
   origin/main AND the live sha (`GET /api/version` returns `{version, sha}`; `git merge-base
   --is-ancestor <commit> <live sha>`).
2. Verify independently in a throwaway worktree from origin/develop: clean build, run the
   feature's test classes (here 56/56), and check the live board for the symptom (scan ALL pages of
   `/api/v2/list/3/task?page=N`, 100 per page; here: zero tasks in a ready-type lane).
3. Check the incident's own victims directly (`GET /task/<id>`, `/api/items/<id>/activity`) - the
   stuck tasks had been moved by hand BEFORE the sweep existed, so the sweep has no live proof yet;
   say that in the comment instead of claiming it was observed.
4. Re-score implementation_confidence from this session's own verification (90 -> 88) and finish
   with `PUT {"implementation_confidence":N,"status":"execute ready"}`: on board 3 this auto-advances
   to `review backlog` (response shows `review backlog`). Remove the worktree and local branch.

## Tooling gotchas seen
- `dotnet test --no-incremental` fails on SDK 10.0.300 with MSB1001 "Unknown switch". Use
  `dotnet build <test csproj> --no-incremental` then `dotnet test <csproj> --no-build --filter ...`.
- Git Bash: `python C:\path\tool.py` loses its backslashes (empty key). Run the vault tool from
  PowerShell, or use forward-slash paths.
- PowerShell: `curl.exe -d '{\"a\":1}'` is mangled ("invalid JSON body"); write the body with the
  Write tool and use `--data-binary @file`.
- The build agent (`C:\buildagents\taskmanager\build-status.json`) showed main red on an unrelated
  SprintsView.tsx TS1117 (duplicate object-literal key) at the time; it did not block this task
  because the live sha already contained the fix.

Related: [[taskmanager-board3-agent-finish-move-is-execute-ready-not-review-5972]],
[[feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first]].
