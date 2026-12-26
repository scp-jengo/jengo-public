---
title: TaskManager 4966 / PR #280 (responsibility roles) - approved and merged; the old-schema self-heal check for a new-tables-only PR, and five scratch-instance traps
source: JengoWork task 4966 (board 3, TaskManager), REVIEW dispatch 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [taskmanager, review, self-heal, sqlite, wal, playwright, scratch-instance, responsibility-roles, jengowork]
relevance_to_jengo: any review of a TaskManager PR that adds tables through the Program.cs self-heal block, and any review that needs a seeded scratch instance in a real browser
---

# 4966 / PR #280 - responsibility roles: approved, squash-merged as 5de7ad2, task -> testing

Review_confidence 82, test_confidence 72 (local scratch instance only, non-admin dev user, not the deployed
environment). Implementation notes are in
[[taskmanager-scratch-instance-dev-human-is-non-admin-seed-agent-key-and-users-via-sqlite-4966]].
No defects found. Non-blocking notes left on the PR: "scope owner" = active operational owner only (technical owner
cannot manage), `IamAuthorization.IsAdmin` counts every unscoped API key as admin (same as Projects), deleted boards
leave their assignment rows (consumers must join against live boards). Sibling 4968 was blocked on this task and was
moved back to todo with a comment (its own thread asked for exactly that on merge to develop).

## Recipe: prove a new-tables-only self-heal on a REAL old-schema database (no old-commit checkout needed)
The usual check (see [[headless-verify-handwritten-schema-selfheal-via-old-branch-worktree-646]],
[[taskmanager-selfheal-ordering-incident-1434]]) boots an old commit. When the PR only ADDS tables (no ALTER on an
existing entity) the cheaper equivalent is:
1. `git worktree add --detach <path> origin/develop`, `dotnet build TaskManager.Api.Tests` (builds the API DLL too).
2. Boot that develop DLL once against `ConnectionStrings__Default=Data Source=C:/temp/x/old.db`. The schema is created
   BEFORE Kestrel binds, so even a boot that then dies with "address already in use" leaves a valid old-schema file.
   Confirm with sqlite: no `Responsib%` objects (63 tables).
3. Copy the file to a NEW name, boot the PR DLL over the copy: tables + indexes appear (65 tables), endpoint answers.
   The PR's own schema test (drop tables, reboot, compare pragma output) is the in-repo version of the same idea; the
   live boot adds "the real develop-created file, not one primed by the test".

## Scratch-instance traps hit this session (each cost a re-run)
- **Copying a fresh `.db` over a path that was already used leaves the old `-wal` behind.** SQLite replays that WAL on
  the new main file, so the previous run's seed data came back (UNIQUE failures on Users.Subject, human already owner).
  Use a NEW filename per run, never overwrite in place.
- **The dev-login human row is not created by `GET /api/auth/login` (302).** It appears on the first authenticated
  request (`/api/auth/me`). Seed people only after that call, otherwise your first seeded row takes id 1 and any
  BoardAccess you grant "to user 1" goes to the wrong person (the strip then never renders for the human).
- **A fixed scratch port can belong to another concurrent session.** An HTTP probe "succeeds" against their server
  (false "booted: True") while your own process died with AddressInUse. Read the process's stderr and check
  `Get-NetTCPConnection -LocalPort N` owner; use an unusual port (5791 was free) and only ever stop the PID you launched.
- **"Read-only" assertions are vacuous if made before the dialog's async load finishes** (no rows yet = no Add button
  either). Wait for the first row, assert the row count, then assert the absence of controls.
- **Where the Project strip lives:** `ProjectsTree` only renders when more than one Project is visible, and it sits in the
  board SWITCHER popover (click the space name in the sidebar header), not the main sidebar column. A test that looks
  for it in the sidebar finds nothing and looks like a missing feature.
- PowerShell tool: `Remove-Item` with a wildcard is blocked ("system path"), and `python -c "...\"..."` quoting breaks;
  write a small .py file with the Write tool instead.

## Connections
[[taskmanager-pinned-comment-4913-pr279-review-approved-merged-scratch-instance-recipe-and-nested-li-trap]]
(the base scratch-instance recipe this extends),
[[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]],
[[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].
