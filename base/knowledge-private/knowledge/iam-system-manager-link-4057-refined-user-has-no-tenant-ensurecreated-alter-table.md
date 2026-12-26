---
name: iam-system-manager-link-4057-refined-user-has-no-tenant-ensurecreated-alter-table
description: Refining "manager link + principal kind on IAM users/service accounts" (task 4057, T2 of 3834): User has no tenant field, live DB never applies migrations, PR #127 collides on the model snapshot, InMemory tests cannot prove a Postgres lock
metadata:
  type: project
  date_integrated: 2026-09-24
  tags: [iam-system, refinement, tenant, ef-migrations, ensurecreated, hierarchy, 3834]
---

# IAM manager link (task 4057): what the codebase says that the ticket does not

**Source:** JengoWork task 4057 (IAM board 44), backlog refinement 2026-09-24. Refined to value 13 / effort 8 /
intent_confidence 78, status `refined`. Parent plan: [[iam-hierarchy-approver-routing-gap-vault-approval-machinery-3834]].

## Four facts the ticket text did not carry (all verified on iam-system `develop`)

1. **`User` has no tenant field.** A user's tenants are only derivable from `UserRole.TenantId` (many rows, `null` =
   global). `ServiceAccount` and `ApiKey` do have `TenantId`. So the ticket's "manager from another tenant is rejected"
   has no definition until you pick one. Chosen: shared tenant via role assignments; two untenanted principals count as
   the same; only `SuperAdmin` crosses tenants. Same lesson as [[passwordmanager-approver-grant-list-needs-grantee-tenant-check-3596]].
2. **The live DB never receives EF migrations.** `Workers/DatabaseSeeder.cs:41` calls `EnsureCreatedAsync` and nothing
   calls `Migrate()`. An "additive migration" therefore only helps fresh DBs; the PR must carry the exact `ALTER TABLE`
   statements (precedent: RememberMe column, see [[iam-system-dev-db-creds-and-no-superuser-migration-verification-2977]]).
3. **Open PR #127 (task 3911) also edits `IAMDbContextModelSnapshot.cs`.** Whoever merges second must merge develop and
   re-scaffold or hand-merge the snapshot. Named in the ticket's Technical notes so the implementer sees it first.
4. **Tests run on EF InMemory** (`IAMTestWebApplicationFactory`). A Postgres advisory lock (the race-safe way to make
   cycle/depth check + write atomic) is Npgsql-only, so it needs a provider guard and cannot be proven by the xUnit suite;
   the ticket's "How to review" points the reviewer at reading it instead.

## Spec decisions worth reusing for any hierarchy field

- Use a dedicated endpoint where PUT replaces both fields; the existing `AdminUpdateUserRequest` style (null = leave
  unchanged) cannot express "clear the manager".
- Depth rule must count the subtree below the person being moved, not only the chain above the new manager.
- A service account can never be a manager (FK points at Users), so cycle checks only walk the user chain.
- Existing gates: `UsersController.UpdateUser` is SuperAdmin-only, `ServiceAccountsController` is `SuperAdmin,SystemAdmin`;
  service-account JWTs carry no role claims, so a role attribute already blocks them (403) - assert it in a test.
- `ServiceAccountType` (Api/Service/Worker) already exists and is a different axis from the new `PrincipalKind`.

## Process notes

- `skills/clickup-refinement.md` is ~878 lines / 46k tokens: `Read` fails without offset+limit (25k token cap per call).
  Phases 1-5 are lines 32-316 (read 1-70, 95-170, 179-316); the pitfall list starts at 318.
- A PUT with description+value+effort+intent_confidence left the status at `backlog` again (3rd data point after
  [[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]]); the explicit status PUT was needed.
- 2481 of 2485 chars used: the 2485 cap forces choices; decisions that would not fit went into the confidence comment
  as "assumptions, unconfirmed" so the human can correct them in one reply.
