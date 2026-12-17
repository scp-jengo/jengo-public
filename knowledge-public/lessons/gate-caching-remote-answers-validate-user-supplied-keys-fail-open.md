---
title: A gate that caches per-key answers from a remote service must only ask about validated keys, and must distinguish "unreachable" from "refused"
type: fix-pattern
tags: [entitlements, fail-open, circuit-breaker, regression-test, mutation-check]
---

# Fixing a user-fed fail-open gate

Context: a gate asks a remote service whether a feature is enabled for a given key (a slug from a URL or tool argument), caches per-key answers, and keeps a shared "remote is down" state that makes every lookup fail open. A user could feed made-up keys, drive the shared state into "down", and thereby bypass the gate for everyone.

## Three rules

1. Only validated keys reach the remote, the cache and any lock map. A slug from a URL is user input: resolve it against your own database first (cache hit first, query only on a miss) and treat a non-existent key as "not ours" (allowed, the controller 404s, no remote call, no cache entry, no lock). This also bounds the cache and lock map to the number of real keys. Change the API shape to force it (`ProjectAllowedAsync(db, slug)`), so a caller cannot forget the check.
2. The client reports three outcomes, not "answer or null": `Answered`, `Unreachable`, `ScopeRejected`. Only `Unreachable` (transport error, timeout, 5xx, 401, unusable body) may open the shared down window. A per-key refusal is not an outage. Do not widen "refusal" to "any 4xx": the same service may answer `400 unknown_service` when the two sides disagree on a service key, and treating that as a per-key refusal would make every lookup read as unmanaged (a silent fail-open for all tenants). Distinguish by the error field in the body.
3. Callers that already hold a database-sourced key can skip the existence check.

## Traps while proving it

- A time-window regression test must put the poison immediately before the probe. A first version advanced the clock after each poison request, so the last window had expired when the probe ran, and the test passed against the buggy gate. Advance first, poison, then probe.
- Mutation is the cheap proof a regression test is real: remove the existence check and the refusal branch, confirm the new tests fail, restore, confirm green.
- When running a scratch instance: a configuration key like `Urls` in appsettings beats `ASPNETCORE_URLS`; pick ports from a free range and never kill by process name; start servers with a real process launcher rather than a shell `&` child that dies when the tool call returns; use a stub of the remote that mimics its real validation so a live check can prove made-up keys never reached it.
