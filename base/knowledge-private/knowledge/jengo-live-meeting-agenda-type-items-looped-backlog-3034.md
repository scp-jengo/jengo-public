---
title: jengo-live-meeting filed meeting-agenda items into the same coding pipeline as action items, causing infinite backlog loops
source: JengoWork watchdog task 3034 ("Discuss mobile view issues"), jengo-live-meeting PR #15
type: discovery
date_integrated: 2026-09-09
tags: [jengowork, meeting-agent, board6, jengo-live-meeting, watchdog, loop-diagnosis]
relevance_to_jengo: jengo-live-meeting is the standing pipeline that files every JengoWork board-6 task Jengo processes from live meetings — a mis-filed task class here silently wastes agent dispatches across every future meeting, not just one task.
---

# Meeting-agenda items looped forever because they were filed exactly like action items

## Core Claims

1. jengo-live-meeting's `.drafts.json` sidecar tags every extracted meeting item with
   `type: "action"` or `type: "agenda"`. `action` items describe a concrete fix ("remove the dark
   overlay"); `agenda` items are explicitly deferred discussion topics ("needs further discussion
   in the next meeting") with no engineering spec to extract.
2. `fileDraftTask()` in `server.js` (the function that POSTs an accepted draft item to JengoWork)
   only used `item.type` cosmetically — to pick the Dutch label appended to the description
   ("Agendapunt volgende meeting" vs "Actiepunt") — but hardcoded `status: 'backlog'` for the
   actual JengoWork task regardless of type.
3. A `backlog` task enters the standard automated `backlog → todo → review` coding pipeline. An
   `agenda` item can never be refined into acceptance criteria (there is nothing to build — "let's
   talk about this next meeting" is not a spec), so every refinement pass fails to move it forward
   and it re-queues indefinitely. JengoWork task 3034 was dispatched 3 times over the same day,
   still `backlog`, zero comments from any of the 3 passes (nothing to say — no code angle exists).
4. The transcript behind an `agenda` item's paraphrase is not hiding extra specificity the way a
   vague `action` item's transcript sometimes does (see
   `jengowork-agenda-item-trace-to-source-meeting-transcript-865.md`) — checking the source
   transcript for task 3034 confirmed the participant's remarks really were just "phone view is really very
   bad" / "we are totally on the wrong side", nothing more concrete. The concrete mobile complaint
   from the same meeting was already filed separately as a proper `action` item (task 3036).

## Key Relations

- `item.type` (drafts.json) → Dutch label in description (already correct) → JengoWork `status`
  at filing time (was NOT correct — always `backlog`).
- `status: backlog` → orchestrator's backlog-refinement dispatch → tries to produce acceptance
  criteria → fails for `agenda` items by construction → task re-enters `backlog` unchanged →
  watchdog eventually fires on the loop counter.
- This is a distinct failure shape from the watchdog prompt's existing "recurring
  rotation/checklist task" (item G) and "scope-bundled silent session death" (item I) patterns —
  those describe tasks an agent legitimately cannot finish alone but that still have SOME
  actionable engineering content; an `agenda` item has none by design, the loop is 100%
  attributable to a filing-time status bug, not task complexity or scope.

## Architecture / Mechanism

`fileDraftTask(item, target, meetingContext, boardId)` in `<jengo-root>-live-meeting\server.js`
builds the JengoWork POST body at the very end of the function. Before this fix:
```js
body: JSON.stringify({ name: item.title, description, status: 'backlog', priority: item.priority })
```
After (PR #15, `fix/3034-agenda-status-needs-input`):
```js
const status = item.type === 'agenda' ? 'needs input' : 'backlog';
body: JSON.stringify({ name: item.title, description, status, priority: item.priority })
```
`needs input` is a human-owned lane on JengoWork (agents cannot re-queue a task sitting there via
the normal backlog/todo dispatch), which is the correct terminal resting state for "this needs an
actual meeting conversation" — it stops the loop at the source instead of relying on the watchdog
to catch each individual mis-filed agenda item after the fact.

The ClickUp-target branch of the same function (used when a meeting is scoped to a different
board via `boardId`/`target === 'clickup'`) sends no `status` field at all to jengo-agi's
`/api/intake/task` endpoint — left untouched, since that endpoint's own default-status behavior
is a separate codebase (jengo-agi) not audited as part of this fix.

## Implications for Jengo

- Any future JengoWork board-6 task that traces back to a `.drafts.json` entry with
  `type: "agenda"` and reads as a deferred discussion topic (not a fix request) should be
  recognized immediately as **not** an implementation gap — checking the drafts.json `type` field
  is now a fast, high-confidence diagnostic, faster than reading the transcript.
- This fix only prevents the bug for meetings run AFTER PR #15 deploys. Any already-filed `agenda`
  task still sitting in `backlog` right now (there are 11 other `.drafts.json` files with
  `type: "agenda"` entries across meetings back to 2026-08-28 — not all necessarily filed/accepted,
  and not audited individually in this pass) can still be a live, undiagnosed instance of this
  exact loop. A future backlog-scan or watchdog pass encountering ANY board-6 task with no code
  angle and a description matching "needs further discussion"/"needs further investigation in the
  next meeting" phrasing should check for this pattern before assuming it's a one-off ambiguous
  ticket needing `needs input` from scratch — it may be worth a bulk audit of open board-6 backlog
  items against their source drafts.json files' `type` field.

## Connections to Existing Knowledge

- `jengowork-agenda-item-trace-to-source-meeting-transcript-865.md` — the established technique
  for tracing a board-6 task back to its `.drafts.json`/transcript; this doc extends it by using
  the SAME sidecar's `type` field as a structural loop-diagnosis signal, not just a content-tracing
  aid.
- `jengowork-board6-sibling-scope-dedup-and-dangling-obsolete-instruction-875.md` — same board,
  same triage-inbox mental model; that doc's pattern is about scope overlap between siblings, this
  one is about a category of item that should never have entered the coding pipeline at all.

## Actionable Takeaways

- Fixed at the source: `fileDraftTask` now files `agenda`-type items to `needs input`.
  jengo-live-meeting PR #15 (https://github.com/<github-org>/jengo-live-meeting/pull/15).
- For any watchdog/refinement session hitting a board-6 loop with zero implementation angle: check
  the source `.drafts.json`'s `item.type` before spending a full diagnosis cycle — `type: "agenda"`
  alone is close to sufficient to explain the whole loop.
- Not done in this pass, worth a follow-up: audit currently-open board-6 `backlog` tasks against
  their own `.drafts.json` `type` field for other live agenda-item loops predating this fix.

## Addendum (2026-09-09, same-day redispatch after fix landed)

A follow-up BACKLOG-workflow dispatch fired on this exact task 3034 minutes after the fix/PR #15
comment above was posted — the dispatch prompt's own "Current Description" field still carried the
pre-triage snapshot (no "Agendapunt volgende meeting" framing, no reference to the needs-input
move). A live GET confirmed the real status was already `needs input` (orderindex 1, still below
`refined`'s orderindex 2, so the numeric LIVE-STATUS GUARD check alone would technically have
allowed re-running refinement). What actually stopped a redundant/harmful re-diagnosis was reading
this exact knowledge doc plus the task's own comment thread — comment 6926 already IS the decision
proposal, comment 6930 documents the shipped fix. Confirms two things: (1) dispatch-queue staleness
is real even minutes after a same-day resolution, not just across longer gaps; (2) the orderindex
check in the LIVE-STATUS GUARD is necessary but not sufficient for `needs input` specifically,
since `needs input` sits below `refined` in every board's status list by construction — a session
landing here should always read the comment thread for a prior decision proposal before treating a
low orderindex as license to re-refine. No ClickUp write made this pass.
