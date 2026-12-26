# Coach OS group join codes (5832): what the refinement read in the existing code that the one-line design glosses over

Task 5832 (board 8, 2026-10-18), refined to `refined`, value 34 / effort 8 / urgency 21 / risk 40 / intent 76. No code written. Repo <github-org>/coachingplatform, read from `origin/main` (local clone C:\projects\coachingplatform is 134 commits behind; never read its working tree). Sibling of [[coachos-bundles-5829-refined-no-rules-open-rule-and-group-access-put-replace-all-trap]] (same CodeHub access port; 5830 per-participant, 5831 public courses).

## Facts a build agent needs and the ticket does not say
- **Reset does not log in.** `POST /api/auth/wachtwoord-reset` only returns `{ gelukt: true }`. The invitation mail (`UitnodigingEndpoints.VerstuurUitnodiging`, private static) links to `/{slug}/wachtwoord-reset?token=...`, so "joins and immediately sees content" is really join -> mail -> set password -> normal login. Only `/api/auth/bevestig` (intake double opt-in) returns a JWT.
- **No password at join, on purpose.** `/api/intake` handles the unverified-e-mail problem with `Bevestigd=false` + a confirm mail; invite-style accounts are `Bevestigd=true` because the coach vouches. A public join form has no voucher, so the mailed set-password link is what proves mailbox ownership. Letting the joiner pick a password would let anyone squat a third party's address.
- **"Hashed at rest" and "copyable link" collide.** Resolved as: store SHA-256 (the code is >=128-bit random, no slow hash needed), show the full link once at creation, list shows status/uses/expiry only. Same pattern as the tenant API keys in docs/API.md (3925).
- **A rate limiter keyed on the remote IP behind a reverse proxy may only see the proxy address**, i.e. one shared bucket for every public endpoint, unless forwarded headers are configured. The spec tells the builder to check this. `MaxGebruik` (required, 1-1000) is the real cap on mail volume per code.
- **Tests:** `Coach.Tests` is xUnit + EF InMemory only. InMemory throws on `ExecuteUpdateAsync`, so the atomic "consume one use" test (`UPDATE ... WHERE GebruiktAantal < MaxGebruik`) needs SQLite in-memory.
- **Routing:** `/api/groepen/join` does not clash with `/api/groepen/{id:int}` because of the `:int` constraint.
- **Schema:** new table = DbSet + `CREATE TABLE IF NOT EXISTS` in `TenantInitService` (EnsureCreated skips existing tenant DBs).
- Existing deelnemer e-mail is linked (membership only grants content); the response must be identical either way so account existence does not leak.

## Process note
The JengoWork description cap is 2485 characters; the first honest draft was 2760. Cut by merging Done-when lines and moving implementation pointers to one Technical-notes paragraph, not by dropping a Done-when item. A correction found after the move to `refined` went in as a comment (the live-status guard's own-session branch), not a description re-PUT.
