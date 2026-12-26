---
name: jengo-live-meeting-dead-per-entry-sequence-field-4550
description: jengo-live-meeting task 4550 - a shared endpoint's per-entry pagination field broke an older strict-shape test, and the real consumer never read it; also corrects the repo's trunk branch in clickup-refinement.md
metadata:
  type: project
---

## What happened

Task 4550 reported that `GET /api/meetings/:id/transcript` entries gained an
unwanted `sequence` field, breaking `test/meeting-control.test.js`'s
`start -> list -> live transcript -> summary -> stop -> saved transcript and
summary` test (which asserts each entry has exactly `language`, `speaker`,
`text`, `ts`). The reporter's own root-cause guess was "probably the same
entry objects are now shared with the plain transcript route instead of
being a copy" - implying two separate routes.

That guess was wrong. There is only ONE route,
`app.get('/api/meetings/:id/transcript', ...)` in `server.js` - it always
served both the plain UI-style transcript view and, since PR #76 (task 4305,
merge commit `16e81ed`), the MCP `get_transcript` tool's paginated view too.
PR #76 added `sequence: startIdx + i` directly into that route's shared
`entries.map()`, for every caller, no exceptions.

Checking the actual (and only) consumer, `mcp/tools.js`'s
`formatLiveTranscript()`, showed it never reads `entry.sequence` at all - it
paginates entirely off the top-level `latest_sequence` / `next_cursor` /
`has_more` / `total_entries` fields PR #76 also added. The per-entry
`sequence` was pure dead weight: added because it seemed like it belonged
next to a cursor-based pagination feature, never actually consumed, and it
broke an older, narrower test contract nobody revisited when the endpoint's
shape changed.

## The reusable pattern

When extending a SHARED endpoint's response for one new consumer's need
(here: MCP pagination), check whether the metadata you're adding at
per-item granularity is actually read by that consumer, or whether
top-level cursor/summary fields already cover it. Per-item duplication of
already-available top-level state is free to add and easy to justify in the
moment ("might as well stamp the sequence on each item") but has zero
verification pressure behind it - nothing fails if it's wrong or unused -
while it silently widens the contract every OTHER caller of that same
shared endpoint sees, including pre-existing tests asserting an exact key
set.

Concretely: before adding a field to a shared response shape, grep every
consumer for whether it actually reads that specific field, not just
whether the feature it belongs to is "related."

## Secondary finding: stale branch info in the refinement skill

`clickup-refinement.md`'s board-6 repo-mapping row said branch `master` and
"no local checkout on this machine" for `<github-org>/jengo-live-meeting`. Both
were stale: a local checkout now exists at `<jengo-root>-live-meeting`,
and `master` is 11 commits behind `origin/develop` and does NOT contain PR
#76 (task 4305) at all - `develop` is the real PR trunk. Fixed in the same
commit as this doc; see `MEMORY.md`'s `jengo-live-meeting-index.md` group,
which already said "develop is trunk" at the index level but the skill's
own per-board table had never been corrected to match.

## Reuse

Any future jengo-live-meeting refinement/implementation/review session
should verify against `origin/develop`, not the checked-out `master`
working tree - a stale-checkout freshness check (skill Phase 2's
"Freshness pre-check") would have caught this immediately, but only if run
against the right branch name to begin with.
