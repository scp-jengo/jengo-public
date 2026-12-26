---
title: iam-system Delete User (4479) — stateless JWT access tokens survive deletion + bundled PR shipped backend only
source: JengoWork task 4479, PR owner/iam-system#142, review session 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [iam-system, jwt, review, bundled-pr, bullet-tag-partial-implementation]
relevance_to_jengo: iam-system is the identity provider for multiple Jengo-managed projects; any future "revoke access immediately" task here needs this caveat, and multi-task bundled PRs on this repo keep shipping backend-only.
---

# iam-system Delete User (4479) — JWT statelessness + bundled-PR partial scope

## Core Claims
1. `owner/iam-system`'s JWT bearer scheme (`Program.cs`, `AddJwtBearer`) validates purely by signature + `ValidateLifetime` — there is no `OnTokenValidated` event and no per-request DB check of the user's existence/active status anywhere in the pipeline (confirmed via full grep for `OnTokenValidated`/`OnMessageReceived`/any auth middleware).
2. Consequently, deleting (or deactivating) a user revokes `RefreshTokens`/`UserSessions` immediately, but a still-unexpired short-lived access token (default `Jwt:AccessTokenExpirationMinutes = 5`) keeps authenticating every `[Authorize]` endpoint until it naturally expires. This is a pre-existing limitation of `Deactivate` too, not introduced by the Delete feature.
3. PR #142 bundled three unrelated tasks (4521/4523/4479 — TOTP 2FA enforcement, lockout, delete-user) in one commit. The task-4479 slice was backend-complete (`UsersController.cs` DeleteUser: SuperAdmin-gated, self-delete blocked, 404, explicit cleanup of UserSessions/MagicLinkTokens/OtpCodes) but shipped **zero** frontend work and **zero** tests, despite both being explicit "Done when"/"How to test" bullets in the task.
4. The task's own technical notes were factually wrong about the codebase: it claimed "UserSessions has no explicit OnDelete configured" — `IAMDbContext.cs:707-710` already has `OnDelete(DeleteBehavior.Cascade)` for the `User`→`UserSession` relationship. Task technical notes are a claim to verify against the live model, same as any other pre-existing-protection assertion.

## Key Concepts
- **Stateless JWT access token**: signed, self-contained, no DB round-trip on validation → cannot be "revoked" mid-lifetime without an extra mechanism (a deny-list, a `SecurityStamp`/`TokenVersion` claim checked in `OnTokenValidated`, or just keeping the lifetime short).
- **Bundled multi-task PR**: a PR whose title tags several ClickUp/JengoWork task IDs but only fully implements a subset — see the existing "BULLET-TAG-VS-FULL-SPEC CHECK" review pattern; this is a fresh instance of it, specific to iam-system.

## Implications for Jengo
- Any future iam-system task whose AC says "revoked/deleted user can no longer use any *existing* token" should be read as **best-effort within the access-token lifetime window**, not instantaneous — unless a task explicitly asks for a token-versioning/deny-list mechanism. Don't block a PR for this unless the configured lifetime is long (the default is 5 minutes, which is an acceptable residual window; flag it as a note, not a blocker).
- When reviewing ANY iam-system PR, check `Jwt:AccessTokenExpirationMinutes` in the target environment's config before deciding whether an "instant revocation" AC gap is blocking or a note-worthy non-issue.
- Bundled PRs on iam-system (and generally) need per-task file-list verification — `gh pr view --json files` cross-referenced against each tagged task's own Done-when list — before trusting a PR title's task tags as proof of full-scope completion.

## Connections to Existing Knowledge
- Generalizes the existing "BULLET-TAG-VS-FULL-SPEC CHECK" and "DOD-ASSERTS-PRE-EXISTING-PROTECTION CHECK" review patterns (both already documented in the reviewer prompt/skill set) to this specific repo.
- Sibling of `iam-system-openiddict-cng-keyset-blocks-token-signing-tests-1741.md` (same repo, different auth-surface gotcha).

## Actionable Takeaways
- Sent PR #142 back to `todo` (task 4479) with two concrete asks: add the `UsersPage.tsx` Delete button + confirm prompt, add a `DeleteUser` test class mirroring `UsersControllerCreateUserTests.cs`. Backend logic itself does not need rework.
- Noted the JWT-lifetime residual-validity point in the review comment as non-blocking context, not a fix demand.

## Update 2026-09-30 — the "backend does not need rework" claim (point 32) was wrong

The follow-up TODO session wrote the requested `UsersControllerDeleteUserTests` class and two of
its seven tests failed immediately: `UserRoles`/`RefreshTokens`/`RecoveryCodes` were still present
after the delete, and the `AuditLog` row's `UserId` was not cleared. The backend's cascade
config (Cascade/SetNull in `IAMDbContext.OnModelCreating`) is correctly written, but EF Core's
InMemory provider — which is what this repo's integration tests use — never cascades to rows
that aren't already tracked by the request's own `DbContext` instance, regardless of how the
model is configured. Reading the Fluent API config and calling it "solid" without ever running a
delete-then-assert test was not sufficient review evidence here. Full mechanism + fleet-wide
implication written up separately: `efcore-inmemory-cascade-never-fires-for-untracked-rows-4479.md`.
Fixed by making `DeleteUser` remove/clear those rows explicitly, same pattern the method already
used for `UserSessions`/`MagicLinkTokens`/`OtpCodes`. Lesson for future reviews on this repo (and
any EF Core repo in the fleet): "the model config says Cascade" is a claim to verify by running a
test, not a substitute for one.
