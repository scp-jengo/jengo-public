---
title: IAM's jengo-agi-svc access tokens are JWE-encrypted, not signed JWTs — blocks any resource server's local JWKS validation
source: task 3231, TaskManager (<github-org>/taskmanager)
type: discovery
date_integrated: 2026-09-15
tags: [openiddict, oauth, jwt, jwe, iam-system, taskmanager, resource-server, introspection]
relevance_to_jengo: Two separate tasks (TaskManager 3231, IAM 1748) both planned "validate an IAM-issued jengo-agi-svc token locally via JWKS" without first decoding a real token — the plan was unimplementable as written for a structural reason neither task's own refinement pass caught.
---

# IAM access tokens are JWE, not plain JWTs — local JWKS validation is impossible

## Core Claims

1. A live `jengo-agi-svc` client_credentials access token fetched from
   `https://<iam-host>/auth/connect/token` is a 5-segment JWE
   (`{"alg":"RSA-OAEP","enc":"A256CBC-HS512","typ":"at+jwt","cty":"JWT"}`), not a
   3-segment signed JWT. No resource server other than IAM itself — holding the
   matching RSA private key — can decrypt or validate it locally via IAM's public
   JWKS (`https://<iam-host>/.well-known/jwks`). This is true
   regardless of requested `scope` (tested with and without `openid`).
2. Root cause: `iam-system/src/IAM.API/Program.cs` (~L173-255) configures
   OpenIddict's `.AddServer()` with signing AND encryption credentials
   (`AddDevelopmentEncryptionCertificate()` / a loaded production cert +
   `AddEphemeralEncryptionKey()`) but never calls `.DisableAccessTokenEncryption()`.
   OpenIddict's documented default is to encrypt every token type (access,
   refresh, authorization code) unless that call is made or reference tokens /
   `UseDataProtection()` are used. Confirmed independently by
   [[iam-system-openiddict-encryption-cert-restart-survival-3314]], which was
   investigating a DIFFERENT bug (ephemeral-key restart survival) but stated the
   same underlying fact: "the app uses OpenIddict's default JWT+JWE format for
   every token type."
3. The id_token (used for human OIDC login, `Auth:Authority` in TaskManager's
   `Program.cs`) is UNAFFECTED — OpenIddict's `AttachSecurityCredentials` handler
   only signs identity tokens, never encrypts them. This is why the existing
   human-login flow works fine and gave no prior signal that anything was wrong
   with the M2M side.
4. Introspection (RFC 7662, `/connect/introspect`) is IAM's only other
   remote-validation path for an encrypted token, but it is ALSO blocked today:
   the `jengo-agi-svc` client itself is not permitted to call it (confirmed live:
   `400 unauthorized_client — This client application is not allowed to use the
   introspection endpoint`, since it lacks
   `OpenIddictConstants.Permissions.Endpoints.Introspection` in
   `IAM.API/Workers/DatabaseSeeder.cs`), and IAM's `OAuthClientsController`
   explicitly stubs `POST/PUT/DELETE /api/oauth/clients` as HTTP 501 ("needs an
   explicit design pass"), so no new introspection-capable client can be
   self-provisioned by an agent at runtime — only a DatabaseSeeder code change
   (a different repo) plus a live-data update (the client row already exists)
   can grant it.
5. Two independently-planned tasks made the identical false assumption before
   this was caught: TaskManager task 3231 ("Add JWT-bearer authentication...")
   and IAM task 1748 ("Update MCP JWT validator... fetch and cache IAM public key
   from JWKS"). Neither had actually decoded a live token before writing the plan
   — task 3231's own Technical Notes even flagged "decode a real token first" as
   an open question, which is what surfaced this.

## Key Concepts

- **JWE vs JWS**: a JWS (JSON Web Signature, 3 segments) is verifiable by anyone
  holding the signer's PUBLIC key (JWKS) — the whole point of a JWT meant for
  external resource-server validation. A JWE (JSON Web Encryption, 5 segments)
  is only READABLE by whoever holds the matching PRIVATE decryption key — by
  design, nobody else, ever, regardless of how the key is obtained.
- **OpenIddict's default token format**: signs AND encrypts every token type
  unless explicitly told not to (`.DisableAccessTokenEncryption()`) or configured
  for reference/opaque tokens. This is different from IdentityServer/Duende's
  default (JWS-only access tokens), which is likely why the "add a JwtBearer
  scheme against Authority" plan felt safe/standard to whoever wrote both tasks
  — it's the correct pattern for a Duende-style server, not an unmodified
  OpenIddict one.
- **Introspection permission is per-client, not implied by ClientCredentialsFlow**:
  a client that can request tokens for ITSELF is not automatically allowed to
  introspect tokens (its own or anyone else's) — that's a separate, explicit
  `Permissions.Endpoints.Introspection` grant IAM's seeder must include.

## Architecture / Mechanism

```
POST /connect/token (client_credentials, jengo-agi-svc)
  → OpenIddict AddServer pipeline
  → AttachSecurityCredentials handler signs the token (RS256, kid=<signing cert>)
  → a SEPARATE encryption stage wraps the signed JWT in a JWE
    (RSA-OAEP key-wrap + A256CBC-HS512 content-encryption,
     kid=<IAM's own encryption cert/key — never shared externally>)
  → access_token = 5-segment JWE(JWS(claims))
```

No amount of TaskManager-side code (JwtBearer `Authority`, `TokenDecryptionKey`
without the matching private key, manual JOSE parsing) can undo step 3 without
either (a) IAM sharing its encryption private key material (defeats the purpose
of encryption, would need per-resource-server key provisioning OpenIddict does
support via `SetResources()` + a registered public key per resource, itself a
non-trivial IAM-side feature), or (b) asking IAM itself, at request time, via
introspection.

## Implications for Jengo

- **Before planning ANY "validate an IAM-issued token locally via JWKS" feature
  for a NEW consumer, decode a real access token first — not the id_token.**
  The two independent instances of this exact same false assumption (3231, 1748)
  show it's not a one-off slip; it's the natural default assumption for anyone
  who has only ever worked with Duende/IdentityServer-style JWT access tokens,
  and OpenIddict quietly violates it.
- **A refined task's own "open question, decode a real token first" line is a
  genuine gate, not boilerplate caution** — worth treating as load-bearing
  during implementation, not skippable busywork, even when the rest of the spec
  reads as routine and well-precedented.
- **This is a cross-repo architectural blocker, not a TaskManager code
  problem** — implementing a broken/no-op JwtBearer scheme (one that would
  either 401 every real token, or worse, require weakening validation to "look
  legitimate") would be actively harmful to ship. Filed as its own IAM-board
  task (3481) with a recommended low-blast-radius default (grant `jengo-agi-svc`
  introspection permission) and a flagged bigger alternative
  (`.DisableAccessTokenEncryption()` server-wide) rather than picking one
  unilaterally — the decision affects every current IAM relying party
  (jengo-workspace, open-webui, etc.), not just this one new consumer.
- **[[iam-system-openiddict-encryption-cert-restart-survival-3314]]'s own fix
  (PR #114, dedicated persistent encryption cert) is evidence IAM's maintainers
  have been actively investing in the encrypted-token architecture, not moving
  away from it** — a signal against unilaterally recommending
  `.DisableAccessTokenEncryption()` as the default without a deliberate call.

## Connections to Existing Knowledge

- [[iam-system-openiddict-encryption-cert-restart-survival-3314]] — same
  mechanism (OpenIddict default JWT+JWE format), different bug angle (restart
  survival of the encryption key, not external validation reachability).
- [[review-ephemeral-key-tradeoff-claim-scoped-to-wrong-token-types-3160]] —
  same repo, same theme of a prior PR's own stated impact claim needing
  independent primary-source verification.
- [[iam-system-openiddict-cng-keyset-blocks-token-signing-tests-1741]] — a
  different OpenIddict test-environment limitation on this same host, unrelated
  cause (CNG keyset), same repo.

## Actionable Takeaways

- Filed JengoWork task 3481 (IAM System board, list 44) — direction decision
  needed (introspection-permission grant vs. disable-encryption), blocks both
  task 3231 (this one) and task 1748 (MCP JWT validator) from being
  implementable as currently planned.
- Posted a heads-up comment on task 1748 so its own future implementer doesn't
  repeat the identical dead-end investigation from scratch.
- Task 3231 routed to `needs input` with `implementation_confidence: 8` — no
  code shipped, correctly reflecting that the refined task's Done-when items
  cannot be met without the IAM-side prerequisite.


## Update 2026-09-24 (task 3481 refinement)

Task 3481 was refined into a Decision proposal (A introspection / B disable access-token
encryption, recommendation B). Two corrections to what is stated above: the ticket's
"grant jengo-agi-svc introspection" default is incomplete because OpenIddict 6.0 only lets
the token's own client or a listed audience introspect an access token, and the
client_credentials token carries no `aud` and no role claim (answers 3231's open question).
Details: [[iam-openiddict-introspection-only-presenter-or-audience-3481-granting-permission-alone-is-not-enough]].
Also: task 3231 shows `done` on the board although taskmanager develop/main has no JWT code.
