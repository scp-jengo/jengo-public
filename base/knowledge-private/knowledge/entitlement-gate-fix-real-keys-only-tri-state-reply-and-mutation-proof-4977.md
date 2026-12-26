---
title: Fixing the user-fed fail-open entitlement gate - ask only about real keys, a three-way plane reply, and proving the regression tests by mutation (task 4977, Knowledge PR #53 round 2)
source: JengoWork task 4977 TODO re-dispatch after a CHANGES REQUESTED review (board 31), jengo-knowledge PR #53 commit 52b846e, 2026-10-05
type: fix-pattern
date_integrated: 2026-10-05
tags: [jengo-cloud-workspace, entitlements, fail-open, circuit-breaker, regression-test, mutation-check, scratch-instance, jengo-knowledge]
relevance_to_jengo: The review doc names the hole; this is the fix shape and the three traps hit while proving it. Reuse when a gate caches per-key answers from a remote service and keeps a shared "remote is down" state.
---

# The fix, in three rules

Companion to [review-global-down-window-fed-by-user-supplied-scope-failopen-4977.md] (the finding) and [jengo-cloud-workspace-service-entitlements-4977-enforcement-map.md] (where the gate sits).

1. **Only validated keys reach the remote, the cache and the lock map.** A slug from a URL or tool argument is user input; the gate resolves it against `db.Projects` (cache hit first, so the query only runs on a miss) and treats a non-project as "not ours": allowed, the controller 404s, no remote call, no cache entry, no semaphore. This also bounds `_cache`/`_locks` by the project count. The API changed shape to force it: `ProjectAllowedAsync(db, slug)`, so a caller cannot forget the check (the gate-by-slug-only overload is gone).
2. **The client reports three outcomes, not "answer or null".** `Answered / Unreachable / ScopeRejected`. Only `Unreachable` (transport, timeout, 5xx, 401, unusable body) may open the shared plane-down window. The plane's `400 {"error":"invalid_scope_id"}` is a per-scope refusal (unmanaged, window stays shut). Do NOT widen it to "any 4xx": the same plane answers `400 unknown_service` when product and plane disagree on a service key, and calling that a scope refusal would make EVERY lookup read as unmanaged (silent fail-open for all tenants). Distinguish by the body's `error` field.
3. **Callers that already hold a DB-sourced slug skip the existence check** (workers use a private `AskAsync`), so the fix costs nothing on the hot worker path.

# Three traps while proving it

- **A time-window regression test must put the poison immediately before the probe.** My first probe B ("bad slug every 16 s for 80 s, then ask") advanced the clock AFTER each poison request, so the last 15 s window had already expired when the probe ran and the test PASSED against the buggy gate. Rule: advance first, poison, probe; then confirm with a mutation.
- **Mutation is the cheap proof a regression test is real.** Remove the existence check and the scope-refusal branch, run the new tests: 5 had to fail (they did, after fixing probe B), restore, 195/195 green. Do this before claiming "tests cover the review's probes".
- **Scratch-instance gotchas on this host:** (a) `appsettings.json` sets `"Urls": "http://<ip-address>:5280"` and that key beats `ASPNETCORE_URLS`; set `$env:Urls` and pass `--no-launch-profile` to `dotnet run`. (b) Other sessions' instances already hold 5280 and 5393; pick ports from a free range and never kill by name, find your own listener with `Get-NetTCPConnection -LocalPort <p> -State Listen` and stop that PID. (c) Bash `&` children die when the tool call returns; start servers with PowerShell `Start-Process -PassThru` (real Windows PID, redirected logs). (d) A stub plane that mimics the real validation (400 invalid_scope_id) is what lets a live check prove "made-up slugs never reached the plane" (read its `/asked` log).

# Evidence
195/195 unit tests (14 new), 22/22 live HTTP + Playwright checks on a scratch instance with the stub plane (off tenant: 403 + not-in-plan screen; mixed user: normal app; global-admin key unaffected; made-up slug 404 and invisible to the plane; off space still 403 right after).

# Not new (already documented)
Task 4977's `todo -> busy -> comment -> review` status path is in jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md; a direct `todo -> review` PUT gets "transition ... is not in the allowed transitions configured for this lane" and a review move without a comment after the busy move gets `{"gate":"comment","missing":["comment"]}`.
