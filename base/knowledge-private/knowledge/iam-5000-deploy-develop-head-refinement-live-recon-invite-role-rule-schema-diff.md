---
title: IAM 5000 - deploying develop HEAD to a live host: what the refinement checked (schema diff, live recon, invite-role rule)
source: JengoWork task 5000 (IAM System, board 44), backlog refinement session 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [iam-system, deploy, ensurecreated, manual-migrations, service-accounts, tenant-role-grant-rules, refinement, read-only-recon]
relevance_to_jengo: Any deploy ticket for a service that only runs EnsureCreated needs the same three checks before it is called refined; the consumer check is only meaningful when the live service accounts are named.
---

# IAM 5000 - deploy develop HEAD: refinement findings

## Core claims (all verified 2026-10-05)

1. **The ticket's "~28 commits ahead" was 24** (`git rev-list --count a005238..origin/develop`). The "only one migration" claim held: diffing `src/IAM.Core/Entities` + `src/IAM.Infrastructure/Data` between a005238 and develop shows ApprovalVote (new entity + DbSet + DbContext config + migration) as the only schema change; the other entity edits (`IdentityProvider.AutoCreateUsers` default, `SiemIntegration.AuthConfig [JsonIgnore]`) are code-only.
2. **`docs/manual-migrations/` does not exist on develop yet.** It arrives with PR #172 (still OPEN, MERGEABLE at refinement time), which also fixes the ApprovalStep `Navigation("Votes")` snapshot entry that stops EF loading the snapshot. So #172 is a hard predecessor for the SQL file AND for any `dotnet ef migrations script` cross-check of it.
3. **Live had no in-flight data for the new feature:** ApprovalSteps 0, AccessRequests 0, ScimTokens 0, DirectorySyncConfigs 0, WebhookSubscriptions 0, SiemIntegrations 0. Nothing to backfill, SCIM consumer check is "none exist", and a local clone has no outbound-worker rows that could call real endpoints (still disable Email in the scratch config).
4. **The consumer check has a concrete failure mode:** live has two provisioning service accounts that invite users through the invitations API. Since PR #156 (task 4700) `TenantRoleGrantRules.Check` refuses roles whose NAME is platform-wide (SuperAdmin, SystemAdmin, SecurityAdmin, ComplianceOfficer, EmergencyAccess, Admin) and, for a service account treated as tenant Owner, roles owned by another tenant. A role id configured years ago in TaskManager (`Iam:InviteRoleId`) that happens to be a platform role would silently start returning 403 after the swap.
5. The application database role has no CREATEDB and no SUPERUSER, so the scratch copy has to be a schema inside the existing database with `Search Path=` in the connection string.

## Recon recipe (read-only, no secret printed)

Read the connection string from the service's production config inside a Python process, pass the password only via an environment variable in the child process of `psql`, print results only. Useful queries: `to_regclass('public."ApprovalVotes"')`, `select "Name","TenantId","Permissions","LastAuthenticatedAt" from "ServiceAccounts"`, row counts of the tables a change touches. Do not echo the config or the connection string.

## Also noted

- `20260926120000_AddAllowedRedirectUrisToIdentityProvider` and `20261002120000_AddApprovalVotes` have no `.Designer.cs`; harmless here (IAM never calls Migrate(), the attributes sit in the main file) but worth knowing if anyone ever switches to `Migrate()`.
- The Jengo dashboard Deploy path (IamDeployService) was fixed in jengo-agi PR #214 to keep the pfx files, see [[iam-deploy-robocopy-mir-purges-pfx-certs-no-rollback-4024]]; the ticket still specifies a manual zip-swap, which is fine.

## Connections

- [[iam-access-token-audience-design-4099-scope-mapped-resources-recommendation]] - why "token carries aud" is a Done-when item
- [[iam-system-openiddict-cng-keyset-blocks-token-signing-tests-1741]] - dev signing certs fail on this host, reuse the pfx files for the local run
