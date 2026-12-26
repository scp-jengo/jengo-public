---
name: jengo-live-meeting-4563-duplicate-of-4550-known-context-shortcut
description: jengo-live-meeting task 4563 was a fresh-worded duplicate of already-refined task 4550 (dead per-entry sequence field); the KNOWN PROJECT CONTEXT gotcha list named the exact matching note by filename before any codebase investigation started
metadata:
  type: project
---

## What happened

Task 4563 reported the same test failure task 4550 already diagnosed and refined
five minutes earlier: `test/meeting-control.test.js:193` failing because
`GET /api/meetings/:id/transcript` stamps a `sequence` field on every entry.
Different title, different reporter framing (4563 read as a fresh bug report,
not an obvious dupe by text alone), same root cause.

The dispatch prompt's own "KNOWN PROJECT CONTEXT" block (auto-assembled from
recent knowledge notes for this project) already listed
`jengo-live-meeting-dead-per-entry-sequence-field-4550.md` as the very first
gotcha filename, before any Explore agent or codebase read happened. Reading
that note first gave the complete, already-correct root cause (PR #76/task
4305 added `sequence: startIdx + i` to the shared transcript route;
`mcp/tools.js`'s `formatLiveTranscript()` never reads it, so it's dead
weight) and named task 4550 as the canonical, already-`refined` ticket for
it (value 5 / effort 1 / risk 10, no PR yet). Re-deriving the root cause
independently against `origin/develop` (not the stale `master` checkout -
the note also already flagged that trap) simply confirmed the note's own
finding.

## The reusable pattern

**Read the KNOWN PROJECT CONTEXT gotcha filenames FIRST, before Phase 2
codebase investigation, and treat an obvious filename match as a live
duplicate-detection signal** - not just background reading material. This is
a cheaper and earlier check than the skill's existing dedup pitfalls
(#10 identical-twin list scan, #197 domain-keyword PR search, #199 same-ticket
comment thread), all of which require either a same-list text match or an
active search. Here the match was free: the orchestrator had already
identified and listed the relevant note by filename, keyed off the project
rather than the ticket text, so a title/body-similarity scan (4563's title
never said "sequence" the way 4550's did until after this session rewrote
it) would not have caught it on its own.

## Disposition chosen and why

Task 4550 was `refined` but NOT at an advanced status (no PR, not
`review`/`testing`/`done`) - so skill pitfall #142 ("full duplicate of a
sibling at an ADVANCED status - skip Phase 3, route to needs input +
HUMAN_ONLY") does not literally apply by its stated trigger. Applied its
substance anyway: since 4550 already carries a complete, independently
re-verified spec, drafting a second full Definition-of-Ready for 4563 would
either duplicate it verbatim (pointless) or drift from it (risk of two
inconsistent PRs for a one-line fix later). Replaced 4563's description with
a short incident-style duplicate notice (not a 6-section DoR), set
`intent_confidence` honestly high (92, since the duplication is fully
verified, not inferred), left `value`/`effort` null (this ticket carries no
independent work), and routed to `needs input` since only the owner can
formally close a duplicate (agents can't set `done`/`closed`/`obsolete` on
this list).

## Reuse

Any refinement session on this project (or any project with a populated
KNOWN PROJECT CONTEXT block) should scan the listed gotcha filenames for a
keyword match against the current task's *symptom* (test name, endpoint,
file), not just its title wording, before starting independent
investigation - the filename itself can be the fastest duplicate-detection
signal available, cheaper than any grep-based dedup pitfall.
