---
title: IAM password login - uniform failure, reserve-up-front throttle, and the traps found on the way (task 5166)
source: iam-system task 5166, PR #182
type: pattern
date_integrated: 2026-10-09
tags: [iam-system, security, login, enumeration, rate-limiting, imemorycache, forwarded-headers, testserver]
relevance_to_jengo: reusable shape for any anonymous credential endpoint (login, step-up, reset) plus three test/implementation traps
---

# IAM password login: uniform failure + per (email, IP) progressive delay

## Core Claims

1. An enumeration-proof password login needs **three** things at once, not one: the same message
   (`Invalid email or password`), the same status, AND the same work. The work part is a dummy
   BCrypt verify (same work factor 12 used everywhere in IAM) for an unknown email *and* for a stored
   value that is not a BCrypt hash (`BCrypt.Net.SaltParseException` throws instantly - an empty
   `PasswordHash` was a 500 oracle). The lock check must come AFTER the password check, otherwise a
   locked account answers faster/differently than a wrong password.
2. Replace the hard lock with a throttle keyed on the TYPED email + IP (hash of trimmed, lower-cased
   FormKC email; IPv6 on its /64; IPv4-mapped on the IPv4). Nothing in the key depends on whether the
   account exists, so unknown emails behave identically. A per-IP cap (30 / 15 min) is still needed:
   every invented email gets its own free failures otherwise.
3. **Reserve up front, refund on success.** If the throttle only records the failure after the
   BCrypt check, a burst of parallel requests all pass the check first (200 parallel requests = 200
   guesses). `BeginAttempt` counts the attempt immediately; `RecordSuccess` clears the pair and gives
   back one IP slot. Refused attempts are not counted (hammering does not extend the wait), and a
   refused caller is refused even with the correct password (otherwise the right password is an oracle
   that skips the delay). Check the IP cap BEFORE creating pair state, or a capped IP can still grow
   the cache by cycling invented emails.
4. The persistent lock stays only for the 2FA step (task 4523). A correct password must NOT reset
   `FailedLoginAttempts` while a second factor is pending (it would hand out fresh code guesses);
   clear it only when the lock has expired or the user has no 2FA.

## Traps

- `IMemoryCache.GetOrCreate` is **not atomic**: two first requests can each get their own state object
  and both see an empty counter. Serialise state creation (a plain lock around GetOrCreate is enough).
  Audit other hand-rolled rate limiters for the same weakness.
- ASP.NET `TestServer` has `RemoteIpAddress == null`, and `UseForwardedHeaders` then trusts ANY
  `X-Forwarded-For`, so a spoofing test passes vacuously. Give the request a real untrusted remote
  address with an `IStartupFilter` that sets `context.Connection.RemoteIpAddress` before the app's
  pipeline (see `AuthControllerLoginThrottleTests.RemoteIpFactory`), then assert a rotating XFF does not
  escape the throttle.
- Time-dependent throttles: inject `TimeProvider` (optional ctor param, default `TimeProvider.System`)
  and drive a `ManualTimeProvider` in tests; no sleeping. Keep the pair's idle reset explicit (compare
  timestamps) instead of relying on the cache's sliding expiry, which uses its own clock.
- JengoWork lane path for the status move: `todo -> busy -> (own comment) -> review`; see
  [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].
- Mutation-check the security tests: removing the dummy BCrypt verify or the 2FA-counter guard each
  made exactly the intended test fail.

## Reuse

Any anonymous endpoint that checks a secret (step-up code, reset token, API key exchange) can use
`ILoginThrottle`'s shape: key on caller input, never on account existence; reserve up front; refund on
success; same response for all failure causes.
