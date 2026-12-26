---
title: IAM offline_access 500 is caused by SuperAdminClaimsTransformation, not by a duplicated role (task 5002)
source: JengoWork task 5002 (IAM board 44), refinement session 2026-10-05, in-process repro on develop 74f8578
type: discovery
date_integrated: 2026-10-05
tags: [iam, openiddict, claims-transformation, refresh-token, offline_access, destinations, superadmin, refinement]
relevance_to_jengo: A ticket's own root-cause guess ("the same role is added twice with different destinations") was wrong; one cheap in-process repro found the real cause and turned a vague fix into a pinned one.
---

# IAM: offline_access returns 500 "Conflicting destinations for the claim 'role'"

## Core Claims
1. The 500 happens only for users who hold the **SuperAdmin** role. Several ordinary roles, or the same role at two tenants, redeem `openid roles offline_access` fine (all verified).
2. Cause: `SuperAdminClaimsTransformation` (an `IClaimsTransformation`, registered in `Program.cs`) adds 7 implied `role` claims (SystemAdmin, SecurityAdmin, ComplianceOfficer, TenantAdmin, BuildingOwner, BuildingManager, EmergencyAccess) to any authenticated principal that is in SuperAdmin. ASP.NET runs it on the result of EVERY `AuthenticateAsync`, including `HttpContext.AuthenticateAsync(OpenIddictServerAspNetCoreDefaults.AuthenticationScheme)` in `AuthorizationController.Exchange`.
3. Those added claims have no destinations; the roles loaded from the database have `[access_token, id_token]`. OpenIddict's `GetDestinations` keys destinations by claim TYPE and throws when two `role` claims disagree. It is only called when a refresh token is built, so the access/id-token path (no offline_access) never notices.
4. The access token is unaffected because claims without destinations are dropped, which is exactly why implied roles must NOT be given destinations (they would leak into every access token).

## Mechanism / evidence
- The existing `AccessTokenFormatTests` pattern (WebApplicationFactory + in-memory RSA keys via `PostConfigure<OpenIddictServerOptions>`) drives the real login -> /connect/authorize -> /connect/token flow in-process on this host. A throwaway test with per-scenario roles reproduced the 500 and a temporary dump of the restored principal's role claims showed the 7 destination-less extras.
- Matrix (scope `openid roles offline_access`): 3 plain roles 200; SuperAdmin only 500; SuperAdmin + app role 500; TenantAdmin (an implied name, but not SuperAdmin) 200; same role at two tenants 200; same role global + tenant 200.
- Candidate fix verified: for the authorization_code grant, rebuild role claims from `user.UserRoles` (distinct) and call `SetDestinations(GetDestinations)`, as the task 4096 refresh branch already does. Result: SuperAdmin + offline_access 200, refresh grant 200, access token roles = stored roles only.

## Implications for Jengo
- Do not trust a ticket's mechanism guess when it names a specific cause ("added twice"): build the matrix (single / plain-multi / duplicate / privileged) first. Here the discriminating variable was an unrelated cross-cutting component.
- `IClaimsTransformation` is global: any claim it adds also lands on principals from the OpenIddict server/validation schemes. Treat it as a token-pipeline participant, not just an API-authorization helper.
- When the failing path is a library `InvalidOperationException` with no app frame, dump the principal (claims + destinations) right before `SignIn`; the odd claims are visible immediately.

## Connections
- Task 4096 refresh-token role re-check and task 4099 audience mapping live in the same `Exchange` method.
- Related harness knowledge: `iam-system-openiddict-cng-keyset-blocks-token-signing-tests-1741.md` (why ephemeral RSA keys are needed on this host).
- Same-day neighbours on the IAM board: `iam-5000-deploy-develop-model-vs-live-schema-diff-found-missing-column-event-log-latent-500.md` (where 5002 was first seen as a pre-existing 500).

## Actionable takeaways
- Fix belongs in `Exchange` (rebuild roles for the code grant) or in the transformation (skip OpenIddict-scheme principals); keep a regression test with a SuperAdmin user plus offline_access plus refresh.
- A later bump to OpenIddict 7.x (open PRs #122/#123) may change destination handling; rerun the SuperAdmin test after it.
- Gotcha during this session: the Bash tool halves backslashes inside a quoted heredoc, which silently turned `"\n"` in a C# string literal into a real newline and broke compilation; write such files with the Write/Edit tools.
