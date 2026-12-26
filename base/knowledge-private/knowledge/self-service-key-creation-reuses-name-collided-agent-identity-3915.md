---
name: self-service-key-creation-reuses-name-collided-agent-identity-3915
description: opening admin-only API-key creation to self-service exposes a pre-existing name-collision identity-reuse block as a live access-control bypass (taskmanager PR #150)
---

# Self-service key creation reuses a name-collided agent identity — read-path bypass (task 3915 / PR #150)

## The pattern (a new review check, distinct from existing STATE-ENABLING CHECK examples)

When a diff relaxes an admin-only gate to self-service (any authenticated user), re-audit
every piece of PRE-EXISTING, UNTOUCHED code the newly-widened actor set can now reach for an
identity/actor-resolution shortcut that was only ever safe under the old "trusted admin only"
assumption. This is the STATE-ENABLING CHECK pattern (see the review checklist's eleventh
branch) but with a specific, recurring shape worth naming: **actor identity resolved by a
caller-controlled display name, via a lookup-or-create against a shared identity table.**

## Concrete case: taskmanager ApiKeysController.Create

`TaskManager.Api/Controllers/ApiKeysController.cs`'s agent-provisioning block (pre-existing,
untouched by PR #150's diff):

```csharp
var subject = "agent:" + name.ToLowerInvariant().Replace(" ", "-");
var agent = await _db.Users.FirstOrDefaultAsync(u => u.Subject == subject);
if (agent == null) { /* create new */ }
actAsUserId = agent.Id;
```

Before task 3915, only admins could call `Create`, so this reuse-by-name convenience (two
admin-created keys named the same thing share one agent identity, for cleaner activity-log
attribution) was never attacker-reachable. Task 3915 relaxed `Create`'s admin gate to any
authenticated user (the task's own explicit goal) — but left this block untouched, so a
non-admin can now trivially alias any existing agent identity (or another user's
previously-self-created one) just by typing the same `name`.

The reason this is exploitable, not just an audit-trail quirk: **read-path** access checks in
~9 controllers (`BoardsController.Get`, `WorkItemsController`, `TasksController`,
`ClickUpV2Controller`, `GitHubController`, `RepoWatchesController`,
`SwimlaneTemplatesController`, `FoldersController`, `AnalyticsController`) gate on
`HasBoardAccessAsync(UserId, boardId, IsAdmin, ...)` / `AccessibleBoardIds(...)` — a raw
`BoardAccesses` lookup keyed on the acting `UserId`, with **zero awareness of `IsScopedKey`**.
Only the **write** paths route through the scope-aware `HasBoardLevelAsync` (which correctly
caps a scoped key at exactly its own `(boardId, level)`, ignoring `BoardAccesses` rows
entirely for a scoped key). So a scoped key that aliases a broadly-granted identity inherits
that identity's full READ reach on every board it holds, regardless of the new key's own
declared scope — completely defeating the task's own stated invariant ("a self-service key can
never exceed the creating user's own access").

## Why a diff-only or even a careful code read can miss this

The vulnerable block is not in the diff at all — `git diff`/`gh pr diff` shows zero lines
changed in the identity-provisioning code. The PR's own new tests
(`SelfServiceApiKeysTests.cs`) all use FRESH, non-colliding names per test, so they never
exercise the collision path. A reviewer checking "does Create's own authorization logic look
correct" (it does — `HasBoardLevelAsync` correctly caps the requested scope) can still miss
that the identity the key ends up ACTING AS is a separate question from what scope was
requested.

## How this was caught

Not by reading code alone — by writing a throwaway xUnit test against the real
`WebApplicationFactory<Program>` pipeline (same harness the PR's own tests use):
1. Admin-created agent "jengo-agi" with Full access to a secret board.
2. Unrelated non-admin, granted Read on only their own board, self-services a scoped key
   NAMED "jengo-agi" (their own board, Read level).
3. `GET /api/boards/{secretBoardId}` with the new key's token → 200 (expected 404).

The test was deleted after confirming the failure — per the review protocol's convention of
verifying live-then-removing throwaway probes rather than committing them.

## Generalized check to add to the review vocabulary

Whenever a diff relaxes an admin/trusted-actor-only gate to self-service, and the touched
endpoint resolves or provisions an ACTOR/IDENTITY (not just a resource) via a caller-supplied
NAME with a lookup-or-create-by-derived-key pattern: check whether the resulting identity's
OWN pre-existing access grants (in ANY other table keyed on that identity's id, not just the
one the diff's own authorization check reasons about) become reachable through a DIFFERENT,
untouched code path that doesn't know about the new self-service caller's actual intended
scope. The dangerous combination is (a) identity resolution by collidable display name, plus
(b) at least one other access-control code path that trusts the resolved identity's raw grants
without re-deriving them from the specific request/key that authenticated.

## Fix direction

For the non-admin path specifically: never reuse an existing agent User row via name collision
unless the caller already owns an `ApiKey` pointing at that exact agent
(`CreatedByUserId == UserId`); otherwise always provision a fresh, disambiguated identity
(e.g. suffix the subject with the caller's own UserId or a GUID) so a self-service key can
never alias any other identity's grants.

## Fix applied (2026-09-23, PR #150 commit 848df52)

Implemented exactly the suggested direction, with a slightly simpler deterministic variant:
the non-admin path's subject is now `"agent:" + name + ":self:" + UserId` instead of the
plain `"agent:" + name`. Since the suffix is derived purely from the caller's own UserId (no
extra `ApiKey.CreatedByUserId` join needed), the lookup naturally only ever matches an
identity this exact caller previously created with this exact name — a fresh distinct-caller
or distinct-name combination always falls through to create a new disambiguated identity, and
nothing else in the codebase produces a subject of that shape, so no accidental collision with
an admin-created (`"agent:" + name`, unsuffixed) identity is possible either. Admin path is
byte-for-byte unchanged (verified via the pre-existing `Admin_stillHasFullReach` regression
test, still passing).

Added `NonAdmin_keyNamedSameAsExistingAgent_neverAliasesThatAgentsBoardAccess` to
`SelfServiceApiKeysTests.cs`, reproducing the exact live repro from the finding above as a
permanent regression test (fails on the pre-fix code, passes post-fix) rather than leaving it
as a throwaway probe. Full suite: 358/358 backend, 211/211 frontend, both clean.
