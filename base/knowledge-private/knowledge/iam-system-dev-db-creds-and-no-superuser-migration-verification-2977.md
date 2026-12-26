---
name: iam-system-no-superuser-migration-verification-2977
description: "When a migration's DoD requires testing against 'a copy of the current dev database' but the app's database role lacks CREATEDB and no superuser credential is available, verify additive migrations via a rolled-back transaction against the real schema instead"
metadata:
  type: project
---

While implementing task 2977 (carry the remember-me floor through refresh-token rotation),
this project's Definition of Done required confirming a new EF Core migration "applies
cleanly against a copy of the current dev database" before moving the task to review.

**Credentials:** the repo's own `appsettings*.json` files hold placeholder/dev-template values
that do NOT work against the actual running Postgres instance on the dev server. The real,
working credentials live only in the host's deployed configuration (never in the repo). No
Postgres superuser credential is available to the session (not in the vault, not in any
currently-accurate script), so the application role cannot be elevated.

**Why this matters for migration verification:** the application role has no `CREATEDB`
privilege (`SELECT rolcreatedb FROM pg_roles WHERE rolname = ...` returns `f`), so it cannot
run `CREATE DATABASE ... TEMPLATE <db>` itself, and nobody accessible can grant it that
privilege or run the copy on its behalf. A literal "spin up a copy database and run
`dotnet ef database update` against it" is not achievable with the known credentials.

**How to apply:** for an additive-only migration (the only kind this project's own DoD
allows — see [[iam-system-widespread-migration-drift-38-tables]]), verify it by running the
migration's own DDL inside an explicit transaction directly against the real database, then
rolling back. This proves the DDL is valid against the actual current live schema (arguably
stronger than a copy, which could itself be stale) with zero persisted risk:
```sql
BEGIN;
ALTER TABLE "RefreshTokens" ADD COLUMN "RememberMe" boolean NOT NULL DEFAULT FALSE;
\d "RefreshTokens"
SELECT count(*), count(*) FILTER (WHERE "RememberMe" = false) FROM "RefreshTokens";
ROLLBACK;
```
State this workaround explicitly in the AGENT_PROGRESS.md / PR body rather than silently
substituting it for the literal "copy of the current dev database" wording — a reviewer
should be able to see why a real copy wasn't used and judge whether the substitute is
sufficient. If a task genuinely needs a persisted throwaway database (e.g. to run
`dotnet ef database update` end-to-end, not just verify one DDL statement), that requires
either obtaining the superuser credential through the proper channel (escalate to the owner —
do not attempt to reset a live-service account password yourself) or requesting that the
application role be granted `CREATEDB`.
