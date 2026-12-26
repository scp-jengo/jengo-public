# Gateway auth review (4199): tenant-less IAM tokens split the authorization tenant from the downstream tenant

**Date:** 2026-10-09 | **Task:** 4199 (JengoWork board 78, Jengo Assistant Gateway) | **PR:** <github-org>/jengo-assistant-gateway#2 (stacked on #1) | **Verdict:** changes requested

## The pattern

When a gateway resolves the tenant in two places, they can disagree, and the disagreement hides exactly where authorization happens.

- `AssistantController.TryResolveTenant` (from PR #1): token `tenant_id` claim wins; with NO claim, the request body picks the tenant. That tenant is what AGI is called with.
- `IdentityResolver.Resolve` (PR #2): `GatewayIdentity.TenantId` comes from the claim only, so it is `""` for a tenant-less token.
- Everything that matters for authorization used the identity: the Lango `/decide` call (sends `tenantId = null` when empty), every audit row, the `PendingApproval` row and the executor request.

Probe on the real auth pipeline (WebApplicationFactory, throwaway test): tenant-less IAM token plus body `tenantId = "victim-tenant"` gave AGI tenant `victim-tenant`, but audit rows, approval and executor all carried tenant `''`. A device linked by a tenant-less person could do the same for its 30-day lifetime.

## Why tenant-less tokens are normal, not an edge case

`iam-system` `AuthorizationController.cs:171` only sets `tenant_id` when the app-role gate resolved a tenant. Apps without a role catalog, and global/unscoped role assignments, get tokens with no `tenant_id`. A new IAM client for a gateway has no role catalog until someone creates one, so its tokens will usually have no tenant. The implementer wrote "IAM already puts tenant_id in its tokens" after checking the claim name in source; checking the condition under which it is set was the missing step.

## How to review for it

1. Find every place the tenant is derived (grep `tenant_id`, `tid`, `TenantId` in controllers and identity code). More than one derivation = suspect.
2. Follow the tenant to each consumer: policy engine call, audit write, persisted approval, executor/downstream call. They must all use the SAME value the downstream system is told.
3. Run a probe with a token that has no tenant claim and a body naming a tenant. Compare what downstream received with what policy and audit saw.
4. Fix directions: use one resolved tenant everywhere (store it on the approval), or refuse a body tenant when the token has none.

## Smaller finds in the same review

- `System.Text.Json`: `JsonElement.TryGetProperty` throws `InvalidOperationException` when the root is not an object (`[]`, `"x"`, `null`), and `GetInt32()` throws `FormatException` for `1.5`. A "fail closed" HTTP client that only catches `JsonException` turns these into a 500 with no audit row. Check `ValueKind` first and use `TryGetInt32`.
- An endpoint added in an earlier PR (`GET session/{id}`) did not get the new scope check when the next PR introduced scopes. When a PR introduces a scope model, grep every `[Authorize]` action, not only the ones in the diff.
- A reviewer on GitHub cannot "request changes" on a PR authored by the same account (agents share `<github-org>`); post a normal PR comment and make the verdict explicit.

## Links

Related: `jengo-assistant-gateway-5122-repo-exists-skeleton-agi-link-cannot-work.md`, `jengo-agi-tools-gateway-4008-key-scopes-wave-v1-prefix-trap.md`. Review checklist family: GATE-CONFIGURATION-WRITE-PATH-UNPROTECTED, CHILD-ID-NOT-SCOPED-TO-VALIDATED-PARENT (same idea: a value validated in one place and used in another).
