---
title: jengo-live-meeting's MAX_SCREENSHOTS_PER_MEETING is a single shared Playwright test-env value — a new display-only cap test needs it bumped, not just a new test added
source: task 3035 (JengoWork board 6), 2026-09-10, todo implementation session
type: pattern
date_integrated: 2026-09-10
tags: [jengo-live-meeting, playwright, test-infra, screen-capture]
relevance_to_jengo: repo-specific but generalizes — a shared webServer env cap used by one existing test becomes a silent ceiling on any later test that needs "more than the cap" to exercise a different, independent limit (a client-side display cap vs. a server-side storage cap).
---

# jengo-live-meeting: testing a *display* cap smaller than the *storage* cap requires raising the shared storage-cap test env, not just adding a test

## Core claim

`playwright.config.js`'s `webServer.env.MAX_SCREENSHOTS_PER_MEETING` is ONE global value
for the whole Playwright test run (single `webServer`, `reuseExistingServer: false`,
`workers: 1`) — every spec file that uploads screenshots shares the same server process
and the same cap. It was set to `3` specifically so `screen-capture.spec.js`'s 429-overflow
test could cheaply exercise the storage bound (upload 3, 4th fails).

Task 3035 added a *client-side, display-only* cap (`MAX_VISIBLE_SCREENSHOTS = 4` in
`public/index.html`) that only makes sense to test when total stored screenshots
EXCEEDS the display cap — i.e. the test needs at least 5 real uploads to succeed against
the live `/api/screenshot` endpoint. With the storage cap frozen at 3, the 4th upload
in any new test would itself 429, making it structurally impossible to seed 5+ real
screenshots through the normal capture flow.

## Why this is easy to miss

A new test for "cap X to the newest N" instinctively looks like a self-contained
addition — write the test, upload N+1 things, assert. It's only when the uploads
themselves start failing with an unrelated 429 that the shared test-env ceiling becomes
visible, and by then it's tempting to either lower the new display cap to fit under 3
(wrong — the real cap value must match production) or seed the transcript some other
way. There is no test-only "seed room.transcript directly" hook in this repo (checked:
`window.__jengoTest.sendWs` only relays real client→server WS message types, none of
which let a test push a synthetic `📸 Screenshot`-speaker entry).

## Actionable rule

When a new test needs to prove a *display/UI* cap is lower than a *storage* cap in this
repo, raise `playwright.config.js`'s `MAX_SCREENSHOTS_PER_MEETING` to comfortably clear
both cap values (task 3035: raised 3→6, for a display cap of 4), and update every
existing test that hardcodes the old cap number in its own loop count / assertion
(`screen-capture.spec.js`'s 429 test: loop count and `body.max` assertion both needed
the same 3→6 change). Grep the whole `tests/` directory for the env var name before
changing it, not just the one spec file you're adding to — a second unrelated
screenshot-consuming test elsewhere would silently start passing under a now-looser
storage cap without an update.

## Connections to existing knowledge

- Same repo family as
  [[jengo-live-meeting-screenshot-timeline-leaks-into-stripTranscriptMarkdown-1343]] —
  that note covers a *content* gap in the same screenshot-timeline feature (task 1343);
  this one covers a *test-infra* gap in verifying a later cap (task 3035) on the same
  feature. Both are "the screenshot timeline keeps growing consumers/constraints that
  weren't anticipated when the original entry type was added" instances.

## Update 2026-09-10 (review session) — a cleaner alternative shipped instead, don't
## default to bumping the shared storage cap next time

Two independent implementation sessions each opened a PR for task 3035 (a same-task
duplicate-dispatch race, not a sibling-task collision). PR #16 followed this note's own
"raise the shared `MAX_SCREENSHOTS_PER_MEETING`" advice (3→6) and updated the existing
429-overflow test's numbers to match. PR #18 took a different, better path: it extracted
the join-replay logic into a `replayTranscript()`/`capReplayedScreenshots()` pair and
exposed `replayTranscript` on the existing `window.__jengoTest` test-hook object, so the
new test seeds a **synthetic** 7-screenshot transcript directly through the real replay
path — no real uploads, no interaction with the storage cap at all — while
`MAX_SCREENSHOTS_PER_MEETING` stays untouched at its original value (3) and the existing
429 test needs no edits either. PR #18 merged first; PR #16 was closed as superseded and
its branch deleted.

**Corrected rule**: before reaching for "bump the shared test-env storage cap" to test a
smaller *display* cap in this repo, check whether the render path can be extracted into a
pure function and exposed via `window.__jengoTest` for direct synthetic-data seeding
instead — it avoids touching a shared, other-tests-depend-on-it config value entirely.
The "no seed hook exists" premise in this note's original body is now false: `replayTranscript`
is exactly that hook, reusable by any future test needing to seed a synthetic transcript
through the real join-replay code path.
