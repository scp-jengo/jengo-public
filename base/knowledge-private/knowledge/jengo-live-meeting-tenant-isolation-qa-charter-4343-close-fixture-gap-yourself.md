---
title: A "Blocked: decision needed" QA charter can often be closed by doing the more rigorous test yourself, not escalating
source: JengoWork task 4343, jengo-live-meeting
type: pattern
date_integrated: 2026-09-29
tags: [qa-charter, tenant-isolation, no-pr-task, review-loop-prevention, test-fixture-gap]
relevance_to_jengo: recurring failure mode across review-dispatched sessions on manual-QA-shaped tasks
---

# A "Blocked: decision needed" QA charter can often be closed by doing the more rigorous test yourself

## Core Claims

1. Two prior sessions on task 4343 ("Test multi-tenant client isolation in Jengo Meet") correctly
   verified isolation at the data layer (an existing, exhaustive `test/tenant.test.js`), attempted
   an HTTP-layer test, got 0 meetings back, and — instead of diagnosing *why* — posted a
   "Blocked: the owner's decision needed" comment offering a false binary: "SQL-layer is enough" vs.
   "a full HTTP test requires additional test-data preparation work" (implying a the owner-level
   scoping decision). A second identical reminder comment followed with still no reply.
2. The actual cause of the 0-meetings result was mundane and entirely agent-fixable: the injected
   database rows had no matching `.md` transcript file on disk, and the endpoint's own
   `backfill.ensureFresh()` reads the transcript directory as the source of truth on every request.
   Seeding two real transcript fixture files (one tenant-tagged, one default-workspace) and hitting
   the real endpoint through a signed session cookie (the exact pattern already used by
   `test/folders-api.test.js`/`test/meeting-control.test.js` in this repo) produced a clean, complete
   pass with zero design decision required from the owner at all.
3. A "Blocked, need your decision" comment is not automatically evidence that a decision is
   actually needed — it can be a symptom of an agent stopping at the first plausible-looking wall
   instead of asking "is this wall actually a scoping/permission/judgment question, or is it a
   fixable data-setup gap in my own test?"

## Key Concepts

- **QA-charter task**: a review-status task whose deliverable is a verification result (pass/fail
  on some acceptance criterion), not a PR diff. This repo's own review dispatch protocol already
  has a "NO-PR QA-CHARTER CLASSIFICATION" branch for exactly this shape, but that branch assumes
  the charter hasn't been touched yet — it doesn't cover the case where the charter WAS attempted,
  got a confusing intermediate result, and stalled asking for a decision that isn't really needed.
- **Repo-established live-server test pattern**: jengo-live-meeting already has a mature convention
  (`test/folders-api.test.js`, `test/meeting-control.test.js`, `test/agent-access.test.js`) for
  booting the real `server.js` with `IAM_ISSUER` set, signing session cookies with the same HMAC
  the server itself uses (`SESSION_SECRET`), and driving the real HTTP surface. A prior session
  that only tried API keys and got confused by a 0-result never reached for this existing,
  directly-reusable pattern.

## Key Relations

- A blocked-on-human comment that offers exactly two options, neither of which is "let me actually
  fix the test setup," is a signal to re-derive the root cause from the code (why did the count
  come back 0?) before accepting the binary as real.
- The fix for "my HTTP test returned nothing" is usually "read the endpoint's own data source",
  not "ask what level of rigor is acceptable."

## Implications for Jengo

- When a review-dispatched session finds a task stuck on a "please decide between option A/B"
  comment with no human reply, and option B is "do the more thorough thing" — check whether doing
  option B is actually cheap and agent-doable before deferring further. A live end-to-end test in
  a repo with an established real-server test harness is usually a 30-60 minute task, not a
  decision that needs a human's judgment call.
- Converting a one-off verification script into a committed regression test (mirroring the repo's
  own existing test file conventions) is worth doing even when the underlying guarantee is
  already covered indirectly elsewhere — it closes the SPECIFIC gap that caused the confusion
  (nothing explicitly asserted the session-cookie-driven `/api/past-meetings` LIST was disjoint,
  only individual-record 404s and API-key-driven checks existed) and prevents the same stall from
  recurring.
- Filing a small, separately-scoped follow-up task for an unrelated pre-existing test failure
  discovered along the way (rather than either fixing it out-of-scope or silently ignoring it) is
  the correct sizing — it doesn't block or bloat this task's own PR.

## Connections to Existing Knowledge

- `jengo-live-meeting-folders-api-red-is-a-deterministic-port-3981-clash-not-a-flake-3549.md` —
  same repo's test-suite quirks.
- `orchestrator-review-status-reque-loop.md` — the general "verdict never actuated" / stuck-comment
  loop pattern this task exhibited, applied here to a QA-charter rather than a code-review verdict.

## Actionable Takeaways

- On any "Blocked: need a decision" comment authored by a prior AGENT session (not a human) with no
  human reply, read what the two options actually are. If one of them is mechanically achievable
  (fix a test fixture, seed real data, use an existing test harness pattern already in the repo),
  do it rather than re-posting the same choice a third time.
- In this repo specifically: `/api/past-meetings` needs real `.md` files under
  `JENGO_TRANSCRIPTS_DIR` — DB rows alone are not enough, because `backfill.ensureFresh()` treats
  the transcript directory as ground truth on every read.
