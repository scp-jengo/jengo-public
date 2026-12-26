---
title: Paging Google Calendar events over a moving time window - the cursor must carry the query's window, not just Google's pageToken
source: task 3554 (jengo-live-meeting, PR <github-org>/jengo-live-meeting#51), 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [google-calendar, pagination, pageToken, cursor, jengo-live-meeting, testing, clock-drift]
relevance_to_jengo: any feature that lists events (or any query-bound, token-paged API) with a bound computed from "now" needs this; the naive "pass the token back" version fails on the second click and looks like a flaky API
---

# A bare Google pageToken cannot page a list whose timeMin is "now minus 2h"

## Core Claims

1. Google's `events.list` page tokens belong to the exact query that issued them (same
   `timeMin`/`timeMax`/`orderBy`/`singleEvents`/`maxResults`). Jengo's Calendar computed
   `timeMin = now - 2h` per request (so a call already under way still shows), so a "Load
   more" made a minute later carries a different `timeMin` and the token is refused.
   Caveat, stated honestly: this is my reading of Google's rule, enforced in the test fake
   but NOT confirmed against a live account in this session. The design is safe either way,
   because it always re-sends identical parameters.
2. Fix: `nextPageToken` handed to the browser is an opaque base64url cursor
   `{t: googleToken|null, a: timeMinMs, b: timeMaxMs, d: windowDays, w: windowIndex}`. The
   server decodes it and re-issues the identical query. The browser only ever holds a string.
3. Going past the window: when Google has no further pages the cursor advances to the next
   contiguous window `[b, b+d)`, up to a horizon (180 days here). An empty window (nothing
   survives normalising: declined invites, working-location blocks) is skipped server-side,
   bounded to 4 extra fetches per request, so "Load more" never answers with an empty page
   while more exists. Bounded because one request must stay bounded.
4. Three edge cases that only appear when you actually build it:
   - **Straddlers.** Google matches on overlap, not start, so an event running across a
     window boundary comes back in BOTH windows. For windows after the first, drop timed
     events whose start is before that window's `timeMin`. All-day events have no instant
     to compare, so they are kept and the client de-duplicates by id.
   - **Sliver window from clock drift.** The horizon is `now + 180d`, recomputed per request.
     The last window was clipped to the horizon as it stood when its cursor was made, so on
     the next request it looks a few ms short and spawns a window of nothing. Treat "within
     one day of the horizon" as the end.
   - **The cursor is unsigned user input.** Decode must bound everything: types, integer
     fields, token length, window span, and how far ahead it may reach. Refuse with 400
     before any Google call.
5. Do NOT change the first-page semantics: `days` (default 14) only applies to the first
   request; a cursor carries its own window.

## Testing pattern that made this trustworthy

The fake Google **enforces the token/query binding** (400 on mismatch), and the real server
runs against it (see [[jengo-live-meeting-windows-host-test-harness-quirks-and-fake-upstream-preload-3554]]).
Mutation check: making the server send a drifting `timeMin` fails 5 endpoint tests. A test
that cannot fail proves nothing; that mutation is the proof this one can.

## Implications for Jengo

- Any "load more" over an API whose page token is query-bound needs the query in the cursor
  when any bound is relative to now. Look for `now`-derived params before trusting a
  pass-through token.
- Overlap-matched windows always produce boundary duplicates; decide who de-duplicates.
- A horizon recomputed from a moving clock needs tolerance at its edge.

## Connections to Existing Knowledge

- [[jengo-live-meeting-calendar-toggles-3554-scope-split-hard-predecessor-vs-policy-reversal]]
  (the refinement of the same task)
- [[jengo-live-meeting-mcp-server-4002-built-key-on-redirect-and-e2e-two-run-trick]]

## Actionable Takeaways

- When a task says "page via Google's pageToken", check what the query's bounds are computed
  from before implementing; if any is relative to now, wrap the token with its window.
- Put the bounded-hops constant and the horizon in named constants and export them, so the
  endpoint test can assert on them instead of hard-coding numbers.
