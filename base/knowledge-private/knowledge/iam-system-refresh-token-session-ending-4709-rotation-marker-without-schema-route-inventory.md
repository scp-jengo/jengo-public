# IAM refresh-token session ending (task 4709, PR #152): rotation marker without a schema change

Repo: owner/iam-system, branch fix/4709-end-sessions-on-deactivation. Status at write time: review, implementation_confidence 82.

## What the code did before
- The refresh path never looked at the user's active flag, although the standard token endpoint already did.
- Only some deactivation routes revoked refresh tokens; the automated ones (provisioning deletes, directory sync, security-alert locks, admin password change) flipped the flag and left every token live.
- A replayed spent token just returned a generic "invalid or expired" error.

## Pattern worth reusing: one revoke helper that only stages
`RefreshTokenRevocation.RevokeRefreshTokensAsync(this IAMDbContext, userId | userIds)` in `IAM.Infrastructure/Data` stages `RevokedAt` on unrevoked tokens and does NOT save, so the caller's own `SaveChangesAsync` commits it atomically with the deactivation. It filters `RevokedAt == null` on purpose: an already-revoked token keeps its original time, which the rotation marker below depends on. Any new "deactivate/lock a user" route should call it (grep `IsActive = false` on users to find routes).

## Replay detection trap: not every revoked token is a theft signal
Treating "any revoked token presented" as replay is wrong: after a password reset (or logout) a stale browser still sends its old cookie, and revoking everything would sign the user out of the session they just opened. Only tokens spent by rotation qualify. The schema has no family / replaced-by column and this repo's migrations are hand-scoped (see iam-system-widespread-migration-drift memory), so rotation is recorded without a column: `RefreshTokenRevocation.Rotate` stamps the successor's `CreatedAt` with the exact `DateTime.UtcNow` used for the predecessor's `RevokedAt`; `IsRotatedAsync` looks for a token of the same user with `CreatedAt == revokedAt`. Contract locked by a fresh-context read-back test plus the password-reset stale-token regression test.

Verified the equality assumption against the real provider: a throwaway probe wrote one `DateTime.UtcNow` to two `timestamptz` columns, read one back and compared via a parameter, 500 times, 0 mismatches (Npgsql truncates both identically). The in-memory provider cannot show that.

## Probing real PostgreSQL on this host
- The local dev database is STALE (a newer column is missing, so an EF scenario against it throws 42703) and its role has no CREATEDB and is not superuser, so a scratch database is impossible (same limits as iam-system-dev-db-creds-and-no-superuser-migration-verification-2977).
- What works: a raw Npgsql probe on `CREATE TEMP TABLE` (session-scoped, persists nothing). Prove the probe really uses the connection string by also running it with a bad host and seeing it fail (the test returned early when the env var was unset).

## Decisions left visible in the PR (cheap to override)
- Replay revokes every active token of the user, not one family (no family column). No grace window for a double refresh from two tabs.
- Access tokens already issued live to expiry (5 min default); nothing checks them against refresh-token state.
- Inactive-user refresh writes nothing, so a reactivated user can reuse the same token.

## Mutation checking recipe
12 one-line mutations (each fix disabled in turn, run only the new test class, restore from an in-memory copy of the source) each failed at least one test. Script pattern: read file, replace once, write, `dotnet test --filter`, finally write original back; commit first so a crash is recoverable with `git checkout`.

## Found, filed, not fixed here
Two sibling gaps of the same class (a self-service password change that revokes nothing, and a disable job that ignores its tenant parameter) were filed as separate tasks.

Related: [[iam-system-auth-entry-point-check-matrix-isactive-lockout-2fa-4706]], [[iam-system-delete-user-stateless-jwt-survives-plus-bundled-pr-missing-frontend-4479]], [[iam-system-dev-db-creds-and-no-superuser-migration-verification-2977]].
