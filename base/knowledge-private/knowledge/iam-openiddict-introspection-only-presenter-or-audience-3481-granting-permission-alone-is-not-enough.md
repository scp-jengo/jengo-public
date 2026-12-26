---
title: OpenIddict 6.0 only lets an access token's own client or a listed audience introspect it - granting a resource server the introspection permission alone does not work
source: task 3481, IAM System (owner/iam-system), refinement 2026-09-24
type: discovery
date_integrated: 2026-09-24
tags: [openiddict, oauth, introspection, resource-server, iam-system, audience, client-credentials, decision-proposal]
relevance_to_jengo: The ticket's own "low blast radius default" (grant jengo-agi-svc the introspection permission, TaskManager then introspects per request) is incomplete as written; the same trap will hit any future "let service X validate IAM tokens via introspection" plan.
---

# Introspection needs presenter-or-audience, not just the endpoint permission

## Core Claims

1. In OpenIddict 6.0.0 (the pinned version in `IAM.API.csproj`), the introspection
   endpoint has two independent gates. Gate 1: the calling client needs
   `Permissions.Endpoints.Introspection` (this is the `unauthorized_client - This client
   application is not allowed to use the introspection endpoint` error seen on
   jengo-agi-svc). Gate 2: for an ACCESS token, the caller must be the client the token
   was issued to (presenter) or be listed as an audience. Otherwise the request is
   rejected ("...access token was issued to a different client or for another resource
   server", reported to the caller as `active: false`). A caller that is an audience but
   not the presenter, or a public client, gets a reduced claim set ("sensitive application
   claims were excluded").
2. Consequence: task 3481's proposed default (give `jengo-agi-svc` the introspection
   permission, TaskManager then calls `/connect/introspect` per request) only works if
   TaskManager authenticates AS jengo-agi-svc, i.e. holds the agent's own client secret.
   That lets the resource server mint tokens as the agent. A correct option A needs
   (a) a dedicated introspection-only client per resource server and (b) an `aud`
   attached to issued tokens (`SetAudiences`/`SetResources` in the token endpoint code).
3. Today's client_credentials tokens have no audience and no role: the branch at
   `AuthorizationController.cs` L212-226 builds an identity with `sub = client_id` and
   scopes only. This also answers task 3231's open question ("does the token carry a
   taskmanager:admin role claim?"): no. Under any option TaskManager must authorize on
   `sub`/client id (allow-list) or IAM must start emitting role claims. And a stock
   JwtBearer with `ValidateAudience=true` would reject these tokens (no `aud`).
4. IAM has THREE token paths, only one of which is OpenIddict: the OpenIddict JWE
   (`/connect/token`), `POST /api/service-accounts/token` (HS256 over `Jwt:SecretKey`,
   `ServiceAccountService.cs`) and the RFC 8693 exchange (`/api/service-accounts/exchange`,
   also HS256, audience = target service). The HS256 ones are symmetric, so an external
   resource server cannot verify them without being given the secret. Not a way out.
5. The DatabaseSeeder is create-only for every client (`FindByClientIdAsync(...) == null`
   guards all 18 blocks). Adding a permission to the seeder does nothing for a client row
   that already exists live; it needs a one-time live update or an idempotent
   "ensure permissions" step for existing rows.
6. Signal from the decision analysis: option B (`DisableAccessTokenEncryption()`) exposes
   little. Access tokens carry `sub`, role names, `tenant_id` and scope; `email`/`name` go
   to the id_token only (`GetDestinations`), and the id_token already carries the roles and
   tenant. The switch is server-wide (`OpenIddictServerOptions`), tokens live 15 minutes,
   and it is reversible with one more deploy.

## Mechanism / how it was verified

No OpenIddict source was on the machine. The framework behaviour was confirmed from the
shipped binaries in `src/IAM.API/bin/Release/net10.0`: the localized log/error strings
live in `OpenIddict.Abstractions.dll` as plain ASCII and can be pulled with
`re.finditer(rb'[\x20-\x7e]{6,}', data)` filtered on "introspect". That surfaced the
audience/presenter rejection message and the "not explicitly listed as an audience" claim
filtering message, and the handler names (`ValidateAuthorizedParty`, `AttachAudiences`)
in `OpenIddict.Server.dll`.

## Implications for Jengo

- When a ticket proposes "grant client X permission Y" as the fix for an OAuth flow,
  check the framework's SECOND gate too (audience/presenter/scope), not only the
  permission gate the error message names.
- A recommendation may legitimately differ from the ticket's own proposed default. Here
  the ticket called B "bigger blast radius"; on inspection A is the bigger piece of work
  and B the more reversible one. Say so with numbers (effort 3 vs 8) in the decision comment.
- When source is unavailable, the shipped DLL string table is a cheap, honest oracle for
  framework behaviour. State that the evidence is binary strings, not a test run.
- A sibling task can sit at `done` with no implementation anywhere (3231 was `done` while
  taskmanager develop/main contained no JwtBearer/introspection code). Grep the target repo
  before trusting a board status when a dependency chain runs through it.

## Connections to Existing Knowledge

- [[iam-jengo-agi-svc-access-tokens-are-jwe-blocks-local-jwt-bearer-validation-3231]] - the
  discovery this task's refinement builds on (JWE by default).
- [[iam-system-openiddict-encryption-cert-restart-survival-3314]] - same repo, encryption
  cert investment (PR #114); does not argue for keeping encrypted access tokens, only that
  refresh tokens must survive restarts (they stay encrypted under option B).
- [[iam-new-client-onboarding-recipe-and-vault-credential-scope-gap-1023]] - onboarding a
  new client to IAM is a seeder change plus a live update; option A multiplies that per RS.

## Actionable Takeaways

- Task 3481 refined and set to `needs input` with a Decision proposal (A introspection,
  B disable access-token encryption, recommendation B). Next step is the owner's one-letter
  answer; then reopen 3231 and unblock 1748 with the chosen mechanism.
- After B ships, the follow-up for TaskManager is JwtBearer against the IAM authority
  with audience validation off (or IAM adding `aud`) plus a `sub` allow-list.
