---
title: A per-code attempt cap written as read, ++, SaveChanges is not a cap under parallel requests; the atomic fix (ExecuteUpdateAsync) cannot run on EF InMemory
source: JengoWork task 5565 (IAM System board 44), BACKLOG refinement of security-scan finding 2c56026231, 2026-10-14
type: pattern
date_integrated: 2026-10-14
tags: [iam, security, otp, ef-core, concurrency, inmemory, executeupdate, brute-force, refinement]
relevance_to_jengo: the next IAM session that touches OtpService (or any "count attempts then lock" code) can skip the investigation and go straight to the atomic fix and its test plan
---

# OTP attempt cap: non-atomic read-modify-write, and what a fix has to deal with

## What was wrong (pattern)
A per-code attempt counter implemented as "load the newest code, check `Attempts >= Max`, `Attempts++` in memory, `SaveChanges`" has no concurrency token. N parallel guesses all read 0, all pass the check, each writes 1, so the cap does not hold. The same race exists on the success path: two parallel requests with the correct code both see the code as unused, so one code can be consumed twice.

## Claims worth keeping
1. **The service-level cap is the load-bearing control, not the IP limiter.** An in-memory limiter keyed on one remote address is a speed bump for an attacker with a /64 or a few hosts.
2. **After an atomic fix the bound is already IP-independent:** a handful of guesses per code times a bounded number of codes per address per hour is a tiny fraction of a 1,000,000-value code space. A new per-account lockout therefore adds little and, if it fires on anonymous failures, hands anyone a lever to lock a victim out of code login. A scanner's "fix" list of three items is not automatically three tasks; check whether item 1 already delivers item 3's guarantee.
3. **Two layers that share one race are one layer.** A login lockout that does the same in-memory `FailedLoginAttempts++` + `SaveChanges` undercounts under parallel requests exactly like the OTP counter. Before crediting a "defence in depth" layer, check its own atomicity.
4. **Parallel code issuance is not a guess amplifier** when only the newest code is ever evaluated and there is no fallback to an older one; racing a count-then-insert send limit only multiplies e-mails, not guess windows. Separate, lower-severity gap.

## The test-plan trap (verified 2026-10-14, throwaway console project)
On EF Core 10 `Microsoft.EntityFrameworkCore.InMemory`, `ExecuteUpdateAsync` throws `InvalidOperationException: The methods 'ExecuteUpdate' and 'ExecuteUpdateAsync' are not supported by the current database provider`. `ExecuteDeleteAsync` is the same (an existing repo test documents it). In the repo several test classes construct the real service on InMemory, so the obvious fix breaks them unless they move to a relational provider or the service branches on `Database.IsRelational()`.

The repo precedent for relational-only behaviour is a test class against the real local Postgres, scoped by a unique per-run key and cleaned up afterwards. A race test written that way is red on current develop (40 parallel wrong guesses leave `Attempts` at 1, a correct guess then succeeds) and green after the fix.

## Verification recipe (30 lines, no repo needed)
Scratch console project, `Microsoft.EntityFrameworkCore.InMemory` 10.0.*, one entity with `Attempts`/`Max`, call `ExecuteUpdateAsync(s => s.SetProperty(r => r.Attempts, r => r.Attempts + 1))` on a `Where(... Attempts < Max)` query. Put it outside every repo and delete it afterwards.

## Connections
- `ef-core-optimistic-concurrency-race-test-savechanges-interceptor.md` - the alternative (concurrency token + injected competing write) if a conditional UPDATE is not wanted.
- `ef-inmemory-does-not-enforce-required-columns-plus-null-default-revert-antipattern.md` - same family: InMemory silently or loudly differs from the relational provider.

## Actionable takeaways
- Counter-with-cap code: one conditional UPDATE (`WHERE Attempts < Max`, 0 rows = reject), increment before comparing the secret, mark-used as `WHERE UsedAt IS NULL`.
- Refining a security-scan finding: verify the line numbers on `origin/develop` (the local iam-system clone was behind), then check what the proposed fix list buys once its first item lands.
