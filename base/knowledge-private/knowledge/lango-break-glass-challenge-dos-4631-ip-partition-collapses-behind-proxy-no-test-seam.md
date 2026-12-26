# Lango: throttling an unauthenticated challenge endpoint - lessons for the fix design (task 4631)

**Date:** 2026-09-30 - **Project:** Lango (JengoWork board 64) - **Type:** refinement re-verification of a scan finding

## Design facts verified against the code
- An in-memory challenge store that sweeps itself on every issue call lets an unauthenticated caller force repeated whole-store scans. Moving expiry cleanup to a timer is safe because consumption already re-checks validity: correctness never depended on the sweep.
- With a constant lifetime, expiry order equals issue order, so a FIFO queue gives O(1) oldest-first for both the timer purge and the "at cap, evict oldest" path; no per-request scan is needed.

## What the spec only hints at
1. **Per-address rate limits behind a reverse proxy collapse into one shared bucket** unless forwarded headers are handled. If the limiter partitions on the connection address, every caller shares the proxy's address, so an attacker at the limit can lock the real operator out, which is the exact outcome the throttle is meant to prevent. Trusting `X-Forwarded-For` blindly is worse (spoofable). Right shape: generous defaults plus an opt-in trusted-proxy configuration (default off).
2. **Tests cannot vary the caller address with a bare TestServer** (remote address is null, so every test lands in one partition). A "429 for address A but not for address B" test needs a small test-only seam that sets the remote address from a header, and the default burst must exceed the number of calls the existing tests make while sharing a factory.
3. **Reusable pieces:** an existing BackgroundService-based sweeper is the timer-cleanup pattern; a controllable fake `TimeProvider` is already swapped into the test factory.
4. A stale ADR line ("not implemented") should be corrected in the same change; a throttle note fits in the credential-inventory doc or the ADR's Consequences.

## Process note
The backlog dispatch raced with another session's refinement: a first GET showed `backlog`, while a comment already said "moved to refined" (posted milliseconds before the status/score PUT landed). Do not "execute the missing status change yourself" off a first read; re-GET immediately before any PUT.

## Related
`lango-auth-time-freshness-needs-relative-age-operator-not-fixed-literal-4635.md` (same scan batch).
