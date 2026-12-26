---
title: TaskManager (JengoWork) boards have zero per-board access control — any IAM login sees everything
source: JengoWork task 44 (backlog refinement, 2026-08-09, board 3)
type: pattern
date_integrated: 2026-08-09
tags: [clickup-refinement, taskmanager, jengowork, iam, access-control, self-heal-migration]
relevance_to_jengo: TaskManager/JengoWork is Jengo's own task-management substrate — the orchestrator's own automation reads/writes every board through it, so any future access-control feature must be built without locking that automation out
---

# TaskManager (JengoWork) boards have zero per-board access control

## Core Claims
1. `BoardsController.List()` (`C:\projects\taskmanager\TaskManager.Api\Controllers\BoardsController.cs:35-38`) returns every `Board` row to any `[Authorize]`d caller — no per-board membership check exists anywhere in the controller or the EF model.
2. `Models/Entities.cs` has no board-membership/access entity at all. The only access-adjacent concept in the schema is `Role` (viewing role → which swimlanes are visible), which is orthogonal — it controls lane visibility once a board is already open, not whether a user can open the board in the first place.
3. Practical effect: since TaskManager's only gate is IAM SSO authentication (`[Authorize]`, no `[Authorize(Roles=...)]` anywhere), every person who can log into the internal IAM and reach TaskManager sees and can edit every board on the instance — client boards, internal boards, everything, with zero segmentation.
4. IAM itself (`C:\projects\iam-system\src\IAM.API\Controllers\UsersController.cs`) exposes a `GET /api/users` list-all-users endpoint, but it's `[Authorize(Roles = "SuperAdmin")]` — not usable as a lightweight "pick a user" source for another app's admin UI without provisioning that app a SuperAdmin-scoped service credential it wouldn't otherwise need. The practical user-picker source for a per-app feature is that app's own already-provisioned user table (populated automatically on first IAM login), not a live call back into IAM.

## Key Concepts
- **Flat internal access model**: TaskManager currently treats "authenticated via internal IAM" as sufficient authorization for everything. This is a stronger, more literal version of the gap already documented in `ai-programmeerteam-client-board-internal-taskmanager-sso-gap.md` (that doc worried about external/client identity reuse) — the same flatness exists purely internally, before any external-customer question even arises.
- **Self-heal backfill for access-control additions**: TaskManager has no EF migrations (`Program.cs` self-heals schema with guarded `CREATE TABLE`/`ALTER TABLE`, per its own README). Adding a new access-gating table to a system with no per-row seed data is a special case of that pattern — the seed step isn't optional polish, it's what prevents the migration from instantly locking out every current user (including the Jengo automation's own API-key user) the moment it deploys.

## Key Relations
- TaskManager's own automated agent identity (the "Jengo" user seen provisioning ClickUp-v2-compatible API keys) is itself a board consumer — any access-control feature that filters `GET /api/boards` by caller must keep that identity authorized on every board it currently touches, or the orchestrator's own polling breaks silently across every project it manages, not just one.
- Same shape as the passwordmanager precedent (`passwordmanager-project-credential-access-model.md`, task 869eed821): a single binary per-project access flag (there `ProjectUser.IsProjectAdmin`), all-or-nothing, no roles/levels — a reasonable MVP shape for this class of "who can see project X" feature.

## Implications for Jengo
- When refining or implementing task 44 ("Add per-board access control..."), the Done-when/Technical-notes must require backfilling the new access table for every existing board × existing user before the filtering goes live — written into the refined description already.
- Any future TaskManager/JengoWork feature ticket that assumes "everyone who's logged in can see board X" should be re-read once 44 ships — that assumption will no longer hold.

## Connections to Existing Knowledge
- `ai-programmeerteam-client-board-internal-taskmanager-sso-gap.md` — sharpens that doc's internal-vs-external identity concern: internal access itself was never segmented either.
- `passwordmanager-project-credential-access-model.md` — same all-or-nothing per-project access shape, prior art for the implementer to reuse rather than re-derive.

## Actionable Takeaways
- Implementer of task 44: seed the new access table from *all current boards × all current users* (including the Jengo agent user) on first deploy, not an empty table — confirmed via this session's Technical notes.
- Future refinement sessions on any multi-tenant internal tool: check whether "authenticated" is being silently treated as "authorized" before accepting a ticket's framing that access control is purely additive/optional polish.

## Resolution (2026-08-09, same day)
Task 44 shipped: `BoardAccess` join table, backfilled for every existing board × user
(commit `bb8e6a6`, pushed straight to `main` — no PR history in this repo). Enforced across
`GET /api/boards`, swimlanes, items, cross-board task list, attachments, and the ClickUp v2
compatibility layer. The Jengo agent user's own existing board access was preserved by the
backfill (verified directly — it already existed as a `User` row before this shipped).
Every future TaskManager ticket assuming "logged in = sees everything" is now stale; see
[[taskmanager-two-user-testing-via-agent-api-keys]] for how to verify board-access changes
with two independent identities without a second real login.

## Confirmed API shape (2026-08-28, task 894 refinement)
`GET /api/boards/{id}/access` is a real read endpoint (returns
`[{"userId":N,"name":"...","email":"...","grantedUtc":"..."}]`) and `GET /api/users` lists
every provisioned TaskManager user (`[{"userId":N,"name":"...","email":"..."}]`) — both
confirmed live with the standard agent API key, no elevated role needed to read. Useful for
any future "does user X have access to board Y" refinement check without guessing from source.
No write endpoint was probed (out of scope for a refinement-only session) — assume one exists
but confirm its shape before relying on it in a TODO-implementation task.

**New-team-member pattern:** a TaskManager `User` row only exists after that person's FIRST
successful IAM login — there is no way to pre-provision
`BoardAccess` for someone who has never logged in yet, and IAM account creation itself is
`SuperAdmin`-only (human-gated, needs the person's real email). Any "give &lt;new person&gt;
access to board X" refinement ticket is therefore structurally a `needs input` case (missing
email + a human provisioning decision), not a `refined`-and-build one — this is the same
shape as the PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE, just triggered by IAM account creation
specifically. See `knowledge/jengowork-new-user-access-request-needs-input-pattern-894.md`.
