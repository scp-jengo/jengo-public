# Login enumeration + lockout DoS: keep the hard lock for later factors, throttle the first factor by typed identifier + IP

**Date:** 2026-10-09 | **Dispatch:** backlog refinement

## What a scanner can find in a login flow
- Unknown email returns before any password-hash call, known email pays a hash verify: measurable timing oracle.
- A locked account returns a distinct "locked until <time>" message before the password is checked: confirms existence and leaks the expiry.
- Five anonymous bad passwords lock an account for 15 minutes: any known email can be locked out by anyone (account DoS). A global per-IP limit does not help.

## Why the obvious fix ("just remove the lock") is wrong
The lockout fields are ONE shared counter used by several paths: password login, email-OTP 2FA verify, TOTP/recovery codes and a change-password check. Second-factor and "already authenticated" oracles need a persistent per-account lock because the secret is low entropy (6 digits) and the caller already knows a credential. Only the anonymous first factor (email + password) is the DoS vector.

## Design chosen in the refined spec
- Password step: stop writing the counter; throttle by (typed email normalised, IP) with progressive delay held in IMemoryCache. Key on the TYPED value, not on the user row, so unknown and known emails behave identically. 429 + Retry-After. Add a per-IP failed-login cap (key = remote IP after forwarded-headers handling, never a raw header).
- Unknown email: verify against a precomputed work-factor-12 dummy hash. Same body for unknown / wrong password / locked-with-wrong-password.
- A locked account may say "locked" only after the correct password was proven, and without the timestamp.
- Do not reset FailedLoginAttempts at the password stage while 2FA is pending (currently it does, which lets someone holding the password reset the OTP counter).

## Reusable pattern
When a lockout counter is shared across auth steps, split by what the caller has proven: anonymous first factor gets throttle-by-input (cannot lock the victim), proven-first-factor second factor and credential-check oracles keep the persistent lock. Check sibling security tasks for the same counter BEFORE specifying a removal.

## Operational gotcha
A JengoWork task URL contains a public id (`/task/lj1xg6GghG`); the v2 API only answers on the numeric id (`/api/v2/task/5166`). Calling the v2 route with the public id returns the SPA HTML (HTTP 200), not JSON.

Related: iam-system-auth-entry-point-check-matrix-isactive-lockout-2fa-4706.md, iam-system-totp-lockout-4523-incomplete-reset-plus-parallel-endpoint.md, iam-system-2fa-gate-per-entry-point-not-centralized-4573.md
