---
name: taskmanager-users-subject-blank-unique-index-collision-3581
description: taskmanager Users.Subject had a plain UNIQUE index but every never-logged-in pre-provisioned row (task 1736 IAM sync, task 3581 workspace provisioning) shares Subject == "" — a second one violates the constraint; fixed with a filtered unique index (Subject <> '')
metadata:
  type: project
---

Confirmed 2026-09-17, task 3581 (PR #117, workspace-provisioning API). Verified directly
against real SQLite semantics (`CREATE UNIQUE INDEX ... ON t (subject)` then two inserts of
`''` — the second throws `UNIQUE constraint failed`), not just inferred from the C# model.

`TaskManager.Api/Data/AppDbContext.cs` had `e.HasIndex(u => u.Subject).IsUnique();` with no
filter. Every never-logged-in pre-provisioned `User` row (task 1736's `IamUserSyncService`,
and task 3581's own workspace-provisioning endpoint) is created with `Subject = ""` — "no
OIDC subject yet, links by email at first real login." A **second** such row in the same
database violates the unique constraint, since SQLite enforces uniqueness on `''` exactly
like any other value. `IamUserSyncApiTests.cs`'s own tests never caught this because every
test there only ever provisions ONE unlogged-in user at a time — the collision only fires
with 2+.

This is a real, load-bearing latent bug in a **shipped, already-in-production** feature
(task 1736), not something introduced by task 3581 — it was simply never exercised with
more than one pending IAM-provisioned user simultaneously (or a production DB has silently
been failing to sync every user after the first pending one — worth a live spot-check if
anyone owns that surface). Task 3581 hit it directly: its own workspace-provisioning
endpoint needs to pre-provision a fresh not-yet-logged-in user on every call, and a second
tenant/user provisioned before the first one's human logs in would otherwise crash.

**Fix** (both halves required — this repo has no EF migrations, self-heal-only convention):
- `AppDbContext.cs`: `e.HasIndex(u => u.Subject).IsUnique().HasFilter("Subject <> ''");` —
  so a fresh `EnsureCreated()`'d database (every test) gets the fix directly.
- `Program.cs` self-heal block: `DROP INDEX IF EXISTS IX_Users_Subject` followed by
  `CREATE UNIQUE INDEX IF NOT EXISTS IX_Users_Subject ON Users (Subject) WHERE Subject <> ''`
  — for an already-deployed database where `EnsureCreated()` is a no-op. Both statements are
  idempotent and safe to run on every startup.

**How to apply:** if a future taskmanager task pre-provisions User rows ahead of a real
login (staging, sync, onboarding), don't assume `Subject = ""` is safe for more than one row
at a time without checking this fix has landed — a fresh regression test (two
never-logged-in provisions in the same test, asserting both persist) is the cheap way to
verify. See `ProvisioningApiTests.ProvisionWorkspace_twoNeverLoggedInUsers_doNotCollideOnBlankSubject`
for the pattern.

**Related, pre-existing, separately documented**: while investigating whether this task's
new tenant-scoped agent-key could use the ClickUp-v2 compatibility layer, re-confirmed
[[taskmanager-boardaccess-helper-doc-comment-overstates-coverage-3580]] — `ClickUpV2Controller`
(and 4 other controllers) still call the old 2-3 arg `HasBoardAccessAsync`/`AccessibleBoardIds`
overload, so a tenant-scoped actor always 404s there, even on their own board. That gap is
DELIBERATE per `docs/multi-tenant-workspaces.md` (task 460 explicitly excluded the v2 layer
from customer scope), so task 3581 left it alone rather than fixing it inline — filed
JengoWork task 3606 as the decision point for whether Cloud Workspace's automation actually
needs v2-style access to a provisioned tenant.
