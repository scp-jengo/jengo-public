# TaskManager root Projects (task 4821): what exists, what does not, and why a "private" board is not private

Refinement session 2026-10-03, JengoWork board 3 (TaskManager). Ticket asked for root-level Projects containing folders and boards, one board visible in several Projects, named-recipient sharing, a private board for the owner, and a colleague with their own Project holding the same client board.

## Core Claims (verified against origin/develop, local checkout was 217 commits behind)
- There is NO Project entity. "Project" in the UI (All Tasks filter, task move dropdown, i18n `taskFilterBar.projects`, `colProject`, MCP `list_boards` "boards (projects)") is only wording for a Board. A root Project therefore needs the existing "project" labels renamed, or the product has two meanings of one word.
- Board -> Folder is a single nullable `Board.FolderId`; `Folder` has only Id, Name, ParentFolderId, SortOrder (no ACL, no tenant). Folder writes only block customers; there is no admin check.
- Access is per board: `BoardAccess(BoardId, UserId, Level)` with levels none < read < create_comment < full (task 44, 1575). No owner, no admin level, no editor/viewer names. `GrantAccess` only requires visibility, not `full`.
- Precedence in `BoardAccessExtensions`: scoped API key (one board) -> customer (tenant boundary, task 460) -> **admin sees and edits every board** -> BoardAccess row. `IamAuthorization.IsAdmin` is true for the IAM `admin` role AND for any unscoped API key (agents, a human's personal key).
- Schema has no EF migrations: `EnsureCreated` plus a hand-written self-heal block in `Program.cs` (`CREATE TABLE IF NOT EXISTS`, `TryExec ALTER TABLE`). A new table must be registered there before any query (the "30-09 production-outage rule").
- Realtime is an in-memory PresenceService plus polling, no SignalR; presence endpoints skip the board check (known gap from task 44). MCP inherits REST access checks via the caller's key (task 4282). `ActivityLog` is task-level only; nothing audits grant/revoke/folder changes.

## Implication that is easy to miss
A private board cannot be made private from the other admins by any Project design: several admin user rows exist, and the admin override applies to every board. The ticket's isolation goal ("a colleague sees only permitted resources") is satisfiable for non-admins; "private from other admins" needs a per-board restricted flag or a separate tenant. Put to the owner as a decision proposal (A keep override / B restricted switch, recommended / C own tenant) on task 4821.
Also: a user row for a person who has not logged in yet appears only at first IAM login, or via PendingBoardAccess staged by email.

## Disposition chosen
Ticket is an epic with its own Phase 1/2/3 Delivery section. Refined 4821 to Phase 1 only (model, migration with tested rollback, sidebar CRUD, placement; project membership never grants board access; one placement per board until phase 2; relabel existing "project" screens to "board"). Created 4822 (phase 2: linking, sharing, revocation, isolation tests) and 4823 (phase 3: API/MCP parity, deduplicated All Tasks filter, private-board setup) in backlog with hard-predecessor links; original text preserved as comment 19053. Followed skill pitfall #183 (smallest ready increment, coherent remainder as new tasks) and #60 (create split tasks during refinement).

## Connections
- [[taskmanager-4773-create-into-done-gate-pr254-merged-testing]] (same board, gate precedent), task 44 access control, task 460 tenants, task 3653 folder filtering by board access.
- Memory index entry: taskmanager-projects-4821-refined-phase1-split-4822-4823-admin-override-decision.

## Actionable Takeaways
- Before specifying any "private"/"isolated" feature on TaskManager, check `IamAuthorization.IsAdmin` first: it is the widest door in the system and ignores BoardAccess.
- Description cap check: build with a python assert at the real cap (2485), not an invented tighter number; a self-imposed 2400 assert cost two wasted rebuilds here.
