---
title: The saved meeting report persists the live rolling summary but never reads it back
source: JengoWork task 4425, jengo-live-meeting
type: pattern
date_integrated: 2026-09-29
tags: [jengo-live-meeting, data-persisted-but-not-rendered, architecture]
relevance_to_jengo: repo architecture note + a reusable "persisted but unread" diagnostic
---

# The saved meeting report persists the live rolling summary but never reads it back

## Core Claims

1. `saveTranscript()` (`server.js`) writes `room.liveSummary` (task 3598's AI Intelligence
   panel — a rolling narrative + keyDecisions/actionItems/keyMoments, maintained live during
   the call) into every saved `.md` file as a `## Samenvatting` section, deliberately shaped
   so the transcript-line regex parser ignores it (own code comment: "invisible to them by
   construction").
2. Nothing else in the codebase ever read that section back out. The saved-meeting report
   viewer (`openTranscriptViewer`/`renderReport`/`renderOverview` in `public/index.html`)
   fetches the raw file, runs `parseTranscript()` (front matter + `**Context:**` line +
   `**[time] Speaker:**` lines only), and separately fetches `/api/past-meetings/:file/drafts`
   for a COMPLETELY DIFFERENT pipeline (the accept/reject proposals from
   `generateDraftsForTranscript`, type-tagged `decision`/`action`/`highlight`/`agenda` items).
   The two "decisions"/"action items" concepts in this app are NOT the same data.
3. This meant the live rolling summary silently vanished the instant a meeting ended — not
   because of a regression in the sense of "code that used to work broke", but because the
   write side and the read side were built at different times (task 3598 added the write,
   nothing ever added the corresponding read for the saved page) and never connected.

## Key Concepts

- **Persisted-but-unread data**: the write path (`saveTranscript`) and the read path (the
  report viewer) can drift apart silently — a grep for the writer's own output format
  (`## Samenvatting`, `### Besluiten` etc.) across the WHOLE frontend, not just the obvious
  consumer, is what surfaces this. `git grep` for the string literal the writer emits is a
  fast, reliable way to check whether ANY reader exists at all.
- Two parallel "decisions/actions" concepts exist in this repo: the live rolling summary
  (ephemeral during the call, persisted read-only at save time) vs. the drafts/proposals
  pipeline (LLM-extracted, human-reviewable, accept/reject workflow, separately persisted in
  `.drafts.json`). Don't conflate them when diagnosing a "my decisions disappeared" report.

## Key Relations

- "Everything visible live must also be visible on the saved page" bug reports in this repo
  are a strong signal to check BOTH: (a) is the data actually persisted at all (grep
  `saveTranscript`/`endMeeting`), and (b) is there a reader for it on the saved-page side —
  these are independent questions with independent answers.

## Implications for Jengo

- For any future "X disappeared after the meeting ended" report in jengo-live-meeting: first
  confirm whether X is written into the `.md` file's front matter or body at all (most live
  panel state now is, per task 3598/3667's persistence work), then separately confirm whether
  `parseTranscript()`/`renderReport()` in `public/index.html` actually consumes it. A "yes" to
  the first and "no" to the second is exactly this bug shape, fixable by adding a parser +
  render branch without touching the write side at all.
- "Suggested Tasks" (task 3678, matches currently-OPEN JengoWork tasks) and the "Topics" tab
  (`#topics-body`, confirmed to have ZERO populating code anywhere in the repo, even live) are
  NOT instances of this pattern — the former is legitimately live-only by design, the latter
  was never built. Don't try to "restore" either without separately scoping new work.

## Connections to Existing Knowledge

- `jengo-live-meeting-tenant-isolation-qa-charter-4343-close-fixture-gap-yourself.md` — same
  session block, same repo: root-cause via code reading beats accepting a prior framing.

## Actionable Takeaways

- When a report says "the live panel showed X, the saved page doesn't", grep the writer's own
  markdown output format across the entire frontend before assuming X was never captured.
