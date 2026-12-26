---
title: A client method can correctly receive an auth secret from the UI and still never send it
source: JengoWork task 652 (jengo-desktop D3 Enrollment + ConsentGrant), review session, 2026-08-23
type: pattern
date_integrated: 2026-08-23
tags: [review-protocol, auth, http-client, enrollment, cross-repo-contract, dotnet]
relevance_to_jengo: Adds a new check to the review-protocol prompt (BuildReviewTaskPrompt in jengo-agi/Services/AgentCoordinator.cs, "fifty-seventh branch"). Recurring shape whenever a client half and a server half of one feature are built as separate same-day sibling tasks/PRs.
---

# A secret/token parameter can be correctly threaded end-to-end from the UI and still be dropped inside the method that's supposed to send it

## Core Claims
1. Tracing a secret/token parameter's data flow ("does the UI's value reach the method?") is a
   necessary but NOT sufficient check. The parameter can arrive at the method correctly and then
   simply never be read again inside that method's body — no header set, no body field, nothing.
2. This is invisible to the compiler (an unused *parameter*, unlike an unused local variable,
   produces no C# warning) and invisible to the client project's own build/tests, since nothing in
   the client repo references the server's actual auth contract.
3. A neighboring method in the SAME class correctly performing the analogous wiring (e.g. a
   heartbeat call setting `Authorization` for its own token) is a false reassurance on a fast read —
   it proves the pattern is known, not that every method applies it.
4. A PR's own claimed verification ("end-to-end against a stub server") does not catch this if the
   stub doesn't enforce the same auth check the real server does — the stub silently accepts an
   unauthenticated request that the real server would reject with 401.

## Architecture / Mechanism
Confirmed sequence (jengo-desktop task 652 / PR #4, "D3: Enrollment + ConsentGrant"):
1. UI enrollment form → `EnrollRequest(ServerUrl, EnrollmentKey, Profile)` → Program.cs's
   `/api/enrollment/enroll` handler → `node.EnrollAsync(req.ServerUrl, req.EnrollmentKey, ct)`.
   The key is correctly threaded all the way to `NodeAgentService.EnrollAsync`'s own parameter list.
2. Inside `EnrollAsync`, `enrollmentKey` is never referenced again — the outbound
   `client.PostAsJsonAsync($"{serverUrl}/api/node-agent/enroll", new { name, machine, osVersion,
   appVersion, consent, consentVersion })` call sets no `Authorization` or `X-Api-Key` header.
3. The receiving server endpoint (jengo-agi, PR #106, "feat: node registry + enrollment API",
   merged the SAME day, ~8 minutes before this review) requires exactly that key via a shared
   `ExtractIntakeKey(HttpRequest)` helper (`Authorization: Bearer <key>` or `X-Api-Key: <key>`) and
   returns 401 without it.
4. Net effect: every real enrollment attempt from the shipped Desktop UI would fail with
   "server weigerde enrollment: 401" — the task's own core deliverable is unreachable in
   production, while the PR's own comment claimed "End-to-end geverifieerd tegen stub-AGI", which
   evidently didn't enforce the same check.
5. Found by grep alone: `grep -n "enrollmentKey" NodeAgentService.cs` showed exactly one hit — the
   parameter's own declaration. No live repro was needed to confirm this; the absence is total and
   unambiguous.

## Implications for Jengo
- **Client/server split tasks (same feature, two same-day sibling PRs) are exactly the shape where
  this hides.** Neither side's own build or tests can catch it — the client compiles fine calling a
  URL it never validates the shape of; the server compiles fine requiring a header nothing in its
  own repo ever fails to send. Only a review that reads BOTH sides' code together catches it.
- **"Verified end-to-end against a stub" is not proof against a real server** unless the stub
  enforces the exact same auth/validation the real target does. Treat that claim as scoped to
  whatever the stub actually checks, not as a general correctness proof.
- **The check is cheap**: for any secret/token parameter passed into a method whose whole purpose is
  authenticating an outbound call, grep the method body for that parameter's name. One hit (its own
  declaration) is conclusive — no live harness required for this particular failure shape, unlike
  many other checks in this family that need runtime verification.

## Connections to Existing Knowledge
- Sibling to the review protocol's existing `API-KEY-BRIDGE-ROLE-NOT-VERIFIED CHECK` and
  `ALT-AUTH-PATH-SKIPS-EXISTING-MFA-GATE CHECK` — same family ("does this code actually enforce/
  send the auth it claims to"), but those catch a wrong/missing check on the RECEIVING side; this
  one catches a parameter silently dropped on the SENDING side.
- Complements `stacked-pr-retarget-after-squash-merge-false-conflict.md` (same task's PR was also
  hit by that exact pattern, third confirmed occurrence in the same D1→D2→D3 series) — two
  independent, unrelated findings on the same review.

## Actionable Takeaways
- Added as check #57 ("CLIENT-CAPTURED-AUTH-PARAMETER-NEVER-FORWARDED CHECK") to
  `BuildReviewTaskPrompt` in `jengo-agi/Services/AgentCoordinator.cs`.
- When reviewing any client-side enroll/connect/pair/link method that accepts a secret parameter,
  grep for that parameter's name inside the method body before trusting that "it's threaded from
  the UI" means "it's actually sent."
