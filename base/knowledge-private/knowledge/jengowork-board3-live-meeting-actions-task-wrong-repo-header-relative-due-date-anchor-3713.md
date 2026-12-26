---
title: JengoWork board 3 carries jengo-live-meeting tasks (dispatch header names the wrong repo), and due-date parsing anchors to "now"
source: JengoWork task 3713 (Gantt timeline on the Actions page), BACKLOG refinement 2026-09-24
type: discovery
date_integrated: 2026-09-24
tags: [jengowork, board-3, jengo-live-meeting, refinement, repo-mapping, due-dates]
relevance_to_jengo: a TODO agent trusting the dispatch header would open the wrong repo; a bar chart built on the existing date parser would silently drift daily
---

# Board 3 task, live-meeting code: verify the repo before trusting the header

## What happened
Task 3713 sits on JengoWork board 3 ("TaskManager"), so the auto-assembled project context
named `<github-org>/taskmanager` and `C:\projects\taskmanager`. The description's file paths
(`lib/db/index.js`, `public/js/pages.js`, `renderActions()`, `lib/due-dates.js`) live in
**<github-org>/jengo-live-meeting** (Node/Express, branch `develop`). The TaskManager repo is
ASP.NET Core and has no Actions page or extracted items. A first refinement pass had already
written a good spec but never named the real repo and never moved the status off `backlog`.

## Check that caught it
Grep the header repo for the description's own identifiers before reading anything else
(`actionItems|created_at|due_date` -> one unrelated hit in ClickUpV2Controller.cs). Then
`git ls-tree -r --name-only origin/develop` in the candidate repo for the cited paths.
Base clone was on stale `master` without `lib/db/` at all: always `git fetch` and read
`origin/develop`, never the working tree.

## Second finding: parseDueDate anchors relative wording to `now`
`lib/due-dates.js parseDueDate(text, now)` resolves "Friday" / "in 2 weeks" against `now`.
Fine for bucketing (overdue/today/week), wrong for any feature that PLOTS the date: a bar from
`created_at` to "Friday" would lengthen every day. Anchor to the item's own `createdAt` when the
date is used as a coordinate. Also: an item with due text but no parseable date ("asap") is
`undated`; "no due date" in a spec must mean "no parseable due date".

## Third finding (not acted on): dueDateIso is requested and dropped
The extraction prompt in server.js asks the model for `dueDateIso` (YYYY-MM-DD, only when
unambiguous) but `lib/drafts.js normalizeItem` only reads `dueDate`, and no branch stores it
(`git grep dueDateIso` hits only the two prompt lines, added in cc5e82a). Persisting it would be
a cleaner source for timeline dates than parsing spoken wording; it needs a schema column, so it
is a separate follow-up, not part of 3713.

## Actionable takeaways
- Refining or implementing a board-3 task: identify the repo from the description's paths, not
  from the board mapping. jengo-live-meeting work is trunked on `develop`.
- When a prior comment says "refined" but status is still `backlog`, re-verify its claims live
  and close the status gap instead of re-running or discarding the work.
- Client files in jengo-live-meeting (`public/js/*.js`) are browser-global IIFEs and cannot be
  `require()`d; logic that needs a node:test unit test must live in `lib/`.

## Connections
- jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392.md
- jengowork-refined-auto-advance-blocked-by-extra-score-field-3054.md (status stayed `backlog`
  after a PUT carrying intent_confidence too: read `.status.status` off the response, then PUT it)
- jengo-live-meeting-board6-teams-view-3714-cross-repo-stale-checkout.md (same stale-checkout trap)
