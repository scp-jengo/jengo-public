---
title: A ForwardedHeaders-strips-header fix scoped to "the broken behavior" can leave a second, identical bug in the SAME file — grep the whole file for the anti-pattern, not just the call site you're chasing
source: jengo-agi task 459 (IAM login redirect lands on wrong app), 2026-08-17
type: pattern
date_integrated: 2026-08-17
tags: [aspnetcore, middleware, auth, oidc, forwarded-headers, jengo-agi, code-review, self-audit]
relevance_to_jengo: the exact knowledge doc written for 869ejxa11 already said "grep-check any other ASP.NET Core app" for this bug class — but a second, un-grepped instance existed in the SAME FILE that produced that doc, and survived one full fix-and-merge cycle undetected
---

# A targeted fix for "header stripped before this ONE check reads it" doesn't imply every read of that header in the file was found

## Core Claims

1. Task 869ejxa11 found and fixed an app's proxy-detection check reading
   `ctx.Request.Headers.ContainsKey("X-Forwarded-Proto")` *after* `UseForwardedHeaders()` had
   already stripped it (see
   `aspnetcore-forwardedheaders-strips-header-before-downstream-middleware-reads-it.md`). The fix
   added a capture middleware that stashes header-presence into `ctx.Items` *before*
   `UseForwardedHeaders()` runs, and wired the check to read that instead.
2. The SAME FILE (`Program.cs`) had a SECOND, textually earlier-declared piece of code —
   `AddOpenIdConnect(...)`'s `OnTicketReceived` event (added by an earlier, unrelated fix,
   869ec262t/PR#55) — doing the exact same anti-pattern: `ctx.Request.Headers.ContainsKey
   ("X-Forwarded-Host")`, evaluated after `UseForwardedHeaders()` already stripped it. This
   normalizer was supposed to redirect users back to `/jengo-agi/` after login; instead it was
   silently dead code on every production login, and users landed on the domain root (a
   different app) instead.
3. PR#89's own review/verification explicitly "traced full middleware registration order in
   Program.cs to confirm the capture middleware runs first with no earlier short-circuit" — a
   thorough check of the ONE call site being fixed — but did not grep the rest of the file for
   OTHER direct reads of any `X-Forwarded-*` header. The bug survived one full
   discover-fix-review-merge cycle on the exact file that had just been identified as containing
   this anti-pattern.
4. Task 459 (a different ClickUp task, filed independently, with no textual link to 869ejxa11)
   is what actually surfaced the second instance — via a LIVE Playwright login round trip, not a
   code read. A code-only review would very plausibly have missed it too, since the buggy
   condition (`ctx.Request.Headers.ContainsKey("X-Forwarded-Host")`) reads as entirely reasonable
   in isolation; the bug is only visible when you already know `UseForwardedHeaders()` strips it,
   AND you go looking for every place that assumption is silently violated.

## Key Concepts

- **Scoped-fix blindness**: a bug-fix session naturally scopes its own verification to "does the
  ONE broken behavior I was chasing now work" — thorough about that one path, but with no built-in
  prompt to ask "does this SAME anti-pattern exist anywhere else in this exact file, now that I've
  proven the anti-pattern exists at all here." The knowledge doc this bug produced (see Connections)
  even explicitly recommended checking "any OTHER ASP.NET Core app" for the pattern — but the more
  obvious, higher-probability place a second instance would be hiding (the SAME app, SAME file) was
  never itself re-grepped.

## Implications for Jengo

- Whenever a fix is "read header X directly instead of a value ForwardedHeadersMiddleware/any
  other stripping middleware already normalized," the fix-verification step must include
  `grep -n "Headers.ContainsKey(\"X-Forwarded\|Headers\[\"X-Forwarded"` (or equivalent for
  whatever header/middleware pair is in play) across the WHOLE FILE the bug was found in, not just
  confirm the one call site now works. Widen to the whole repo if the middleware is
  registered once but the app has multiple entry points/areas.
- More generally: when a security/correctness bug's root cause is "a specific API usage
  anti-pattern" (not a one-off typo), the fix session's own scope should include an explicit
  anti-pattern sweep of the surrounding file/module — the same discipline
  `unknown-problem-scan.md` asks for post-task, applied narrowly to "other instances of the exact
  mechanism I just found," not the whole codebase.
- A live end-to-end round trip found what a code review missed twice (869ec262t and 869ejxa11 both
  passed review without catching this). For any bug whose symptom is externally observable
  (a browser landing on the wrong URL, a wrong HTTP status), a scripted live repro is strictly
  more reliable at catching this class of "looks correct in isolation" bug than a code read, no
  matter how careful the reader — see the `headless-verify-*` pattern family for how to build one
  without a real interactive session.

## Connections to Existing Knowledge

- `aspnetcore-forwardedheaders-strips-header-before-downstream-middleware-reads-it.md` — the
  original discovery (869ejxa11) of the anti-pattern; this doc is the "the same audit needs to
  also cover its own file" follow-up.
- `aspnetcore-forwardedheaders-strips-header-before-downstream-presence-check.md` — sibling doc,
  same underlying framework behavior.
- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — the Playwright
  technique used to actually catch this live, from a headless orchestration session with no
  browser MCP tool available.

## Actionable Takeaways

- Task 459 fix: hoisted the existing `ViaProxyItemKey` `ctx.Items` stash (already correct, already
  reviewed, already proven safe by PR#89) so `OnTicketReceived` reads it too, instead of
  duplicating the capture pattern a third time. Re-using an already-vetted stash beats writing a
  parallel one.
- Any future review of a "ForwardedHeaders strips the header" class fix should explicitly grep the
  whole file for the anti-pattern before closing the task, not just confirm the reported symptom
  is fixed.

## Update 2026-08-26 — the doc's own advice was still not followed; a THIRD and FOURTH instance found

Task 869epy9kg (the owner reported: IAM login through jengo-agi lands on the domain-root webui
instead of `/jengo-agi`) was refined by re-running exactly the grep this doc recommends —
`grep -n 'Headers.ContainsKey("X-Forwarded'` across `Program.cs` — despite task 459 (which fixed
the second instance) having been merged and deployed 9 days earlier, on the same file this doc was
written about. The grep immediately surfaced **two more live instances**, neither previously
caught by code review:

3. **Third instance** (the trigger for 869epy9kg): a redirect fix-up in the unauthenticated-request-gate middleware
   (a trailing-slash correction guarded by `ctx.Request.Headers.ContainsKey("X-Forwarded-Host")`) — added by an EARLIER
   task (869eh4k39) that was itself *about* this same redirect-to-wrong-app symptom, and whose own fix used the direct
   header check instead of the by-then-already-known-bad pattern. A live unauthenticated request showed the OIDC
   `redirect_uri` param was correct, but this fix-up was dead code, same mechanism as instances 1 and 2.
4. **Fourth instance** (filed as its own task, not fixed inline since it had a different observable
   symptom): a cookie-options handler applying a path scope only when the same stripped header was present — the same dead
   check, with the same mechanism already proven in this file.

**The sharper lesson:** recommending the grep in a knowledge doc is not the same as it being run.
Between this doc's creation (2026-08-17, after fixing instance 2) and 869epy9kg (2026-08-26,
finding instances 3 and 4), a NEW instance (3) was even introduced by a task that was itself
fixing a symptom of this exact bug class, without anyone connecting it back to the known
anti-pattern or its own knowledge doc. A knowledge doc is not a check that runs itself — it is
only as effective as the next session's willingness to `grep` before declaring a fix scoped and
complete. For this specific bug class in this specific file, the grep is now cheap and mechanical
(`grep -n 'Headers.ContainsKey("X-Forwarded\|Headers\["X-Forwarded"' Program.cs`, expect only the
`ViaProxyItemKey`-stash capture middleware and comments to remain once all instances are fixed) —
run it at the START of any jengo-agi auth/proxy-related task, not just when explicitly chasing
this bug, since a new call site can be added by an unrelated fix (as instance 3 was).
