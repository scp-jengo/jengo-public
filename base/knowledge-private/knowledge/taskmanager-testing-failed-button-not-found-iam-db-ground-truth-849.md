---
title: "\"testing failed: i dont see the button\" on an IAM-gated feature — check IAM's own DB (it runs locally) before guessing role-assignment vs UI-discoverability"
source: JengoWork task 849 (board 3, "a board should be able to be deleted, by an admin"), <github-org>/taskmanager
type: pattern
date_integrated: 2026-08-31
tags: [taskmanager, iam-system, postgres, admin-gating, ux-discoverability, ground-truth-verification]
relevance_to_jengo: a reusable, cheap way to resolve the exact ambiguity that otherwise forces a needs-input escalation on any "admin doesn't see admin-only feature X" report for an IAM-federated TaskManager (or other IAM-client) admin gate.
---

# "i dont see the button" on an IAM-admin-gated feature: check IAM's DB, don't guess

## Core Claims

1. A "testing failed: i dont see the button where is it supposed to be?" report on a
   feature gated by `IamAuthorization.IsAdmin` (TaskManager) has (at least) two
   structurally different root causes that look identical from the report text alone:
   (a) the human's IAM account genuinely lacks the required `taskmanager:admin` role
   grant, or (b) the role grant is correct and the button/action is simply not where the
   human looked for it (a discoverability bug). Only (a) needs a human/IAM-side fix;
   (b) is a normal, agent-fixable UI bug. Guessing wrong wastes a round-trip either way —
   either a code fix that can't work (role missing) or an unnecessary escalation to
   `needs input` for something the agent could have verified and fixed itself.
2. **The IAM system this app's OIDC login federates against is not a remote black box —
   it runs locally on this very orchestration host** (see
   `dev-server-is-localhost.md`), as a Windows service backed by a local Postgres
   instance. This means role-assignment ground truth is a
   direct, read-only `psql` query away — no need to guess, no need to escalate to a
   human just to ask "does this user have this role".
3. IAM's federated per-client roles (registered via each app's own
   `/api/app-roles/register` startup call, e.g. TaskManager's `admin`,
   `product-owner`, `planner`, `refiner`, `developer`, `tester`) land as ordinary rows in
   IAM's generic `Roles` table, named `"<clientId>:<roleName>"` (e.g.
   `taskmanager:admin`), NOT in any client-specific schema — despite `iam-system`'s huge
   general-purpose codebase (physical security, IoT, SCIM, etc.) having no
   `AppRolesController`/`ClientRolesController` visible in a source grep, the feature IS
   live and working against this generic table. Grants live in `UserRoles` (a plain
   `UserId`/`RoleId` join), and `IAM.Infrastructure/Services/AuthService.cs` emits every
   one of a user's role names as a `ClaimTypes.Role` claim at token-issuance time —
   confirmed this exact path is wired correctly end-to-end for taskmanager (no bug there).
4. **Even with the DB grant and claim-emission both confirmed correct, a human's *existing
   browser session* can still show stale (missing) roles**, because
   `TaskManager.Api/Program.cs`'s ASP.NET Core cookie-auth session bakes in the claims
   present at the moment of `SignInAsync` (login) — the app's own IamRoles self-heal
   middleware only re-syncs against *whatever claims the current cookie already carries*,
   it does not re-fetch fresh claims from IAM on each request. A role granted in IAM
   *after* a user's last login will not appear in their app session until they log out
   and back in. This is a real, non-code-fixable explanation worth naming in a
   diagnosis, distinct from both (a) and (b) above.

## Architecture / Mechanism

```bash
# Ground-truth check for "does <user> have <app>:<role> assigned in IAM", read-only.
# Fetch the DB credential from the vault, never print it.
psql -h localhost -U <read-only-user> -d <iam-db> -c "
  SELECT ur.\"UserId\", u.\"Email\", r.\"Name\"
  FROM \"UserRoles\" ur
  JOIN \"Users\" u ON u.\"Id\" = ur.\"UserId\"
  JOIN \"Roles\" r ON r.\"Id\" = ur.\"RoleId\"
  WHERE r.\"Name\" = '<clientId>:<roleName>';
"
```

This is READ-ONLY investigation — never write to IAM's production DB from this kind of
diagnostic pass; a role-assignment change there is a live, cross-application identity
change and belongs to a human decision, not an autonomous agent action, even when the
agent technically has DB credentials to make it.

## Implications for Jengo

- Before escalating an "admin doesn't see an IAM-gated feature" report to `needs input`
  (per the general "route to a human when the human must PROVIDE INPUT" rule), check
  whether the relevant IAM instance is one of ours and reachable locally first — most of
  our IAM-federated apps (TaskManager, jengo-agi, others) go
  through this same central IAM on the dev server. If it is, a 2-query `psql` check
  resolves the role-assignment-vs-UI-bug ambiguity definitively and cheaply, often turning
  what looks like a `needs input` into a normal agent-fixable code task.
- When the DB confirms the grant is correct, look for the *reused convention* the new
  gated action should have followed but didn't — in this case, TaskManager's `Sidebar.tsx`
  already has an established "per-item ⋯ actions menu" pattern (board: Move to
  folder/Access/Mark inactive; folder: an inline delete) that a new admin action bolted
  onto a *different* screen (the open board's own toolbar) skipped. "Where would a user
  who already knows this app's other management actions naturally look?" is a fast,
  concrete discoverability check — compare the new feature's placement against a sibling
  feature's placement in the same file, don't just re-verify the gating boolean is wired
  correctly (which was never the actual bug here).
- Mention session staleness (claim #4) as a courtesy line in the human-facing comment
  when it's plausible, but don't treat it as the primary fix — it's not something code
  can resolve, and re-login is a one-second human action once told about it.

## Connections to Existing Knowledge

- `dev-server-is-localhost.md` — the fact this doc's local-IAM-DB technique
  depends on.
- `iam-system-widespread-migration-drift-38-tables.md` / `iam-system-no-main-branch-...` —
  general iam-system context; this doc adds the concrete "the federated app-role feature
  IS live, here's the actual table shape" detail that a source-only grep of the
  `iam-system` git checkout would miss (the registration endpoint's controller wasn't
  found by a plain `grep -rl "AppRoles"`, yet the feature demonstrably works against the
  DB — the deployed service and the local checkout may not be byte-identical).
- `taskmanager-local-dev-bypass-auth-playwright-verification.md`'s 2026-08-09 addendum
  ("Board deletion is IAM-admin-gated... no clean agent-side way to bypass locally") — this
  doc's temporary-uncommitted-role-claim verification technique (add a `ClaimTypes.Role`
  claim to the dev-bypass login handler for one manual Playwright pass, then `git
  checkout --` the file before committing) is the concrete way to still get a *real
  browser-rendered* admin-view check locally despite that limitation, without ever
  shipping the temporary claim.

## Actionable Takeaways

1. Added `Sidebar.test.tsx` (new file, this task) as the first component-level
   (`@testing-library/react`) test in this repo's frontend — prior UI verification here
   was Playwright-only. Reusable pattern for any future admin-gated conditional-rendering
   change: cheap, deterministic, and doesn't need the dev-bypass/IAM dance at all for the
   pure "does this prop toggle this JSX" question.
2. `window.matchMedia` is not implemented by jsdom and needs a local mock
   (`window.matchMedia = vi.fn().mockReturnValue({ matches: false })`) in any test that
   renders `Sidebar` (or anything importing `InstallAppButton`, which reads it on mount).
