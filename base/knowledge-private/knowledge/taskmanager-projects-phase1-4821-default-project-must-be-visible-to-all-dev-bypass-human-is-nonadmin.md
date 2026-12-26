---
title: TaskManager Projects phase 1 (task 4821) - a default Project must be visible to every internal user; dev-bypass human is non-admin
source: JengoWork task 4821, TODO session 2026-10-04 (PR #277)
type: discovery
date_integrated: 2026-10-04
tags: [taskmanager, projects, sidebar, testing, membership, migration]
relevance_to_jengo: phases 2/3 (tasks 4822, 4823) and any later sidebar/visibility change build on these facts
---

# Projects phase 1: what the implementation taught

## Core Claims
1. **A membership-gated default Project breaks "day one looks unchanged" for every user created after the migration.** The startup migration adds the then-existing internal users as members of the default "a client project" Project; a user whose row is created later (first login, IAM sync) is not a member, so their sidebar showed all their boards under "Other boards". All 12 API tests passed with that bug; only a live Playwright run on a fresh scratch DB showed it. Fix: the default Project is visible to every internal (non-customer, non-scoped) caller (`ProjectAccess.VisibleProjectIds`), and placing into it needs no membership. Phase 2 must keep this in mind when it adds sharing: "visible" and "member" are different sets for the default Project.
2. **In the TaskManager test factory the dev-bypass human (`/api/auth/login`) is a NON-admin, while any API-key client is admin** (`IamAuthorization.IsAdmin` treats every unscoped key as admin). So a single factory gives you both roles: human = unrelated/member, key client = admin. A second non-admin human is not available; model "unrelated" vs "member" as the same human before/after a membership row.
3. **Keep `Board.FolderId` as the source of truth for the folder tree and mirror every placement into it.** The ClickUp-v2 layer, old clients and the rollback all read it; a separate placement table (`ProjectBoards`) then only adds "which Project", and rollback is just deleting those rows. Folders carry a plain-int `ProjectId` (no FK) for the same reason.
4. **The startup migration must be a no-op after an explicit rollback** or the next restart silently undoes it. Marker used: the newest `migration_applied`/`migration_rolled_back` row in the append-only `ProjectAuditLogs`; an admin `POST /api/projects/admin/migrate` re-applies.

## Verification pitfalls seen
- `frontend/src/AppSidebar.test.tsx` has 33 failing tests on clean `origin/develop`: the board tree only renders while the inline board switcher is open (task 4104), and the older tests never open it. New tests must click the switcher trigger first (`renderOpen` helper). Compare failure counts against a clean `origin/develop` worktree (junction `node_modules` into it) instead of assuming a red test is yours.
- Backend: the same 4 tests fail on clean develop (`MoveBoardApiTests.MoveBoard_blockedByDoR...`, 3 in `WorkflowPolicyEngineApiTests`).
- Seeding a legacy-shaped DB in a test: save a parent row before creating children that reference its id, and give `Board.TenantId` a real `Tenants` row, or SQLite raises FOREIGN KEY failures.
- A bash heredoc containing a C# string with an odd number of single quotes breaks the Bash tool; write source files with the Write tool and apply small Python patch scripts from a file.
- `python vault-api.py credential <id>` needs `<project_id> <id>`; to get the <ci-account> PAT (vault) for `gh`, call `_fetch_credential(<project>, <id>)` from the module and write the value to a temp file (never print it). The default `gh` token is <ambient-account> and the keyring <ci-account> token is dead.

## Cross-connections
- `taskmanager-worklog-four-eyes-4687-refined-after-decision-only-admins-see-others-entries-split-loses-confirmer.md` (same board-access/admin facts)
- `taskmanager-projects-root-entity-4821-no-project-entity-admin-override-defeats-private-board.md` (the refinement this implemented)
