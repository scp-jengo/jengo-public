---
title: IAM 4712 - delegation is an authority TRANSFER: check what the delegator holds, four-eyes approve, wildcard cover rule, expired roles
source: JengoWork task 4712 (IAM board 44), TODO session 2026-10-02, PR owner/iam-system#153
type: pattern
date_integrated: 2026-10-02
tags: [iam-system, authz, delegation, sod, segregation-of-duties, tenant-admin, mutation-testing, board-44]
relevance_to_jengo: the same "caller-supplied identity + no authority check" class as 4697/4701/4702/4714/4717; this one adds the transfer-of-authority variant
---

# What the bug class looks like for delegations

The delegation-create action took the delegator id from the body, never compared it to the caller, never checked the delegator actually held the permissions, and let the caller choose whether approval was required. Approve and revoke had no authority check; segregation-of-duties constraint writes had no role gate. A delegation is not just "a record about someone": it is the delegator's authority being handed on, so the three questions are **who is acting**, **what does the delegator really hold in this tenant**, **who may confirm it**.

## Shape that worked (PR #153)
- `DelegationActor(UserId, IsGlobalAdmin, TenantId)` + `DelegationAccessDeniedException` in `IAM.Core` (same pattern as `GroupActor` / `IdentityProviderActor`). ALL checks live in `DelegationService` (create/approve/revoke/reads); the controller only builds the actor (`TryGetActor`, refuses service-account tokens) and maps the exception to 403. The SoD gate is the repo convention `[Authorize(Roles = "SuperAdmin,SystemAdmin")]` on the three mutating actions (list/get/check/violations stay open - those are task 4741).
- Create: delegator must be the caller or the caller a global admin (a TenantAdmin is NOT enough to act in someone's name); every requested permission must be covered by `GetEffectivePermissionsAsync(delegator, tenant)`; tenant-scoped token must match. Approve: admin of the tenant, and never delegator/delegate (even a SuperAdmin who is the delegator); approve also re-checks the delegator STILL holds the permissions (covers old forged pending rows and lost roles). Revoke: delegator, delegate, admin.
- `requiresApproval` may only be raised by the caller. There was no approval policy in the repo, so "where approval is required" = any wildcard grant (assumption, flagged in the PR; one method `DelegationPermissions.IsWildcard`).

## Traps found
1. **`GetEffectivePermissionsAsync` ignored `UserRole.ExpiresAt`.** An expired time-limited role still counted as held (and was reported by `/effective-permissions`). A hold-check built on it inherits the bug - fixed in the same PR with an `ExpiresAt` filter. When a ticket says "use X for the check", read X first.
2. **Wildcard cover semantics** (`DelegationPermissions.Covers`): held `*` covers everything; held `Room.*` covers `Room.View` and `Room.*` but NOT `Room*` or `*`. Rule: a held wildcard covers a requested string iff the requested string starts with the held prefix, so a requested wildcard is only covered by an equal or broader one.
3. **Active vs pending delegations**: `GetEffectivePermissionsAsync` only counts `Status == Active`, so re-delegating something you only hold through a PENDING delegation is refused, through an active one allowed (the ticket asked for exactly this check; chain re-delegation stays possible).
4. **Test body trap**: `CreateDelegationDto.RequiresApproval` is a non-nullable `bool`; an anonymous-object body with `requiresApproval = null` gets a 400 from model binding, which looks like a validation failure in the code under test. Build the body as a dictionary and omit unset fields (as the admin UI does).
5. **A guard can be masked by a second guard.** The service-account refusal looked tested (create -> 403) but the held-permission check also yields 403 there; only a scripted mutation run showed `failed=0` for it. Add the assertion on an endpoint where only that guard decides (the list returned 200/empty without it).
6. Process: Python `open(p,'w')` on Windows silently writes CRLF into LF files (whole-file diffstat) - read/write with `newline=''` (see debate-thermometer CRLF doc). And the JengoWork lane path `todo -> busy -> comment -> review` was rediscovered by trial (HTTP 403 on todo->review, 422 gate "comment"): read `jengowork-rejected-status-put-still-persists-implementation-confidence-board44-4738.md` at session start and PUT `busy` first.

## Verification recipe (reusable)
Tests go through the real controller with the in-memory `IAMTestWebApplicationFactory` (tokens with/without `tenant_id`, role claims vs UserRoles rows). Then a small script that applies ONE source mutation at a time (replace an `if (...)` with `if (false)` / drop the `[Authorize]` line), runs the test class, prints failed-count, and restores the file: 13 mutations -> every check fails >= 1 test (after fixing trap 5). 85 new tests, 41 fail on develop's source.

## Open
Deploy is the owner's call; existing delegation rows were not inspected (look for rows whose delegator no longer holds the permissions). A follow-up task covers the remaining violation and constraint read paths.
