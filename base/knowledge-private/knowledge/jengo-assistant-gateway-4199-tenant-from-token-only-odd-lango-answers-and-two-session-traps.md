---
title: Assistant Gateway 4199 review fixes - tenant comes from the token only, odd Lango answers fail closed, and two session traps
source: JengoWork task 4199 (<github-org>/jengo-assistant-gateway PR #2, review round 1), 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [jengo-assistant-gateway, iam, lango, tenant, auth, fail-closed, windows, python, vault]
relevance_to_jengo: Every future gateway/MCP-style service that sits between an OAuth token and several downstream systems (AGI, Lango, audit, executor) has the same tenant-splitting hazard; and two session traps cost real time/exposure here.
---

# What the review found

`iam-system` only puts `tenant_id` in a token when the app-role gate resolved a tenant
(`AuthorizationController.cs`, around line 171). Apps without a role catalog and global or unscoped roles get a
token **without** `tenant_id` - the normal case for a brand-new client. PR #1 (task 4200) said "without a tenant
claim the body value is used" and left the rest to 4199. Result in PR #2's first version: for a tenant-less token with
body `tenantId = "victim-tenant"`, AGI got `victim-tenant`, but Lango, the audit rows, the approval row and the
executor all used `''`. A tenant-scoped Lango policy never applied to the tenant actually acted on, and the audit
log named a different tenant than the action.

# The rule that fixes it (use it for any token-in, many-downstreams service)

1. **One resolved tenant per request**, derived from the validated token only (`GatewayIdentity.TenantId`).
2. Every downstream (AGI request, Lango `tenantId`, audit row, approval row, executor request, session lookup)
   reads that same value. No second code path re-reads claims or the request body.
3. A request body that names a tenant the token does not carry is **refused (403 + audit `authz.tenant_mismatch`)** -
   including when the token has no tenant at all. The service cannot verify membership of a tenant the caller
   merely names, so it must not let the caller choose one. A tenant-less caller works with *no* tenant.
4. The real way to work inside a tenant is for IAM to issue `tenant_id` (give the client a role catalog).

Rejected alternative: "store the body tenant everywhere" (makes the pipeline consistent but keeps the spoofing hole).

Tests that pin it (all on the real auth pipeline, `TenantBoundaryTests`): compare, in one test, the tenant AGI saw,
the identity Lango was asked about (`FakeLango.Identities`), every audit row, and the executor request. Reverting the
single `TenantMatches` line fails 3 tests.

# Odd Lango answers: valid JSON is not a valid answer

`JsonDocument.Parse` accepts `[]`, `"x"`, `null`, `42`. `RootElement.TryGetProperty` then throws
`InvalidOperationException` (not in a typical `HttpRequestException/JsonException` catch filter) and `GetInt32()` throws
`FormatException` on `1.5`. Net effect before the fix: a 500 and *no* deny audit row on an authorization path that is
documented as fail-closed. Fix: check `ValueKind == Object`, `ValueKind == String` before `GetString()`, and use
`TryGetInt32`. Test with the real authorizer behind the real endpoints (stub `HttpMessageHandler`, not `FakeLango`), for
both the per-message check (503 + audit) and the per-mutation check (denied outcome, nothing held, nothing run).

# Two session traps worth remembering

- **Python text-mode write on Windows rewrites LF files as CRLF.** A `read -> replace -> write` script on a
  LF-checked-out repo turned three small edits into 240/261/303-line whole-file diffs (`git diff --stat` caught it).
  Use `open(p, encoding='utf-8', newline='')` for both read and write, or use the Edit tool. Fix after the fact:
  `bytes.replace(b'\r\n', b'\n')`.
- **Never preview a vault credential with a regex mask written on the spot.** The vault CLI prints the plaintext secret; a hand-written mask may not match the token format and then prints the secret in full. Pull the field straight into a variable and print only its length.

# Process notes (already documented elsewhere, confirmed again)

- JengoWork lane path todo -> busy -> own comment -> review (+ `implementation_confidence`): a status PUT to `review`
  before the comment returns `{"gate":"comment","missing":["comment"]}`. See
  `taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment.md`.
- Follow-up for deferred hardening (audit retention, rate limit on unauthenticated callers) filed as task 5198, not
  left as a promise in the PR text.

Related: `iam-system` tenant claim behaviour; Lango `POST /api/v1/decide` contract (`lango.decide.v1`); task 4200
(session store), 4203 (mutation E2E), 5122 (AGI execute contract).
