# IAM social-login audit (task 4774): check the live row counts before building the reset script

**Date:** 2026-10-03 | **Project:** Identity and Access Management System (board 44)

## What happened
Task 4774 asked for a read-only audit of accounts that social login auto-created before the verified-email fix (PR #163, task 4707), because the later guard (PR #165, task 4765) cannot see accounts whose e-mail flag was never proven. The refinement drafted bucket SQL, a backup-table reset script and a reset-or-leave decision.

The live database made all of it moot: **0 rows in the external-logins table**, 0 orphan links, 0 placeholder e-mails, no social/provider actions in the audit log, and a single identity-provider row that was inactive. The social login path refuses inactive providers, and `ExternalLogins.Provider` is derived from the provider row, so no social account was ever created here. Buckets 1/2/3 all returned 0.

## Reusable method
- Live PostgreSQL is reachable from the dev server with the credentials in the service's production config. Extract them with a script into a task-stamped env file, never print the password, and delete the file straight after (`rm`) - confirmed gone.
- Force the session read-only even though the DB user can write: `PGOPTIONS='-c default_transaction_read_only=on'`, then assert `current_setting('transaction_read_only')` = `on` as the first query.
- Cross-check the bucket SQL with queries that do not share its logic (raw row counts, orphan join, placeholder e-mails, audit-log actions, provider table). Post counts only.
- Before writing a backup-and-reset script, look at the row counts of the table the audit hangs off. A zero there ends the reset question.

## Traps
- "Merged" is not "deployed": PR #163/#165 merged 2026-10-02, but the live binary was still from the week before. Merge to develop never deploys IAM; a redeploy needs the owner's explicit OK (hard rule 6), so a Done-when item "deployed, deploy time recorded" routes the task to `needs input`, not to an agent-side deploy.
- Blind spot: an account whose social link was later unlinked (`SocialAuthService` removes the `ExternalLogin` row) leaves no trace; with one inactive Google provider ever, that risk is very low but not provable.

## Links
Memory: `iam-4774-social-login-audit-live-db-zero-external-logins-needs-input-deploy`. Related: `published-secret-audit-list-completeness-and-offline-rotation-check-4094.md` (another read-only live IAM audit).
