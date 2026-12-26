# Jengo Meet: "meetings list not newest first" = group sort key mixes two scales (task 5034)

**Date:** 2026-10-07 | **Repo:** <github-org>/jengo-live-meeting | **Dispatch:** backlog refinement (JengoWork board 6)

## Trigger
Bug report with an empty description: "jengo meet does not show the meetings list in chronological order from newest to oldest". No page named, no repro.

## Root cause (reproduced, not just read)
`public/index.html` groups the Meetings page by week. `meetingGroup()` returns a sort key `order`:
- Today = 3, This week = 2, Last week = 1 (hand-picked ordinals)
- every older week = `weekStart.getTime() / 1e10` (about 178 in 2026, a scaled timestamp)
- undated = -Infinity

`renderMeetingGroups()` sorts groups with `b.order - a.order`, so every older-week group (about 178) outranks Today (3). The page shows "Sep 14 - Sep 20" above "Today". Newest-first holds inside each scale, never across the two.

## What was NOT the bug (cheap to rule out first)
- `GET /api/past-meetings` is already newest first (`listMeetings` ORDER BY COALESCE(started_at, created_at) DESC; fallback sorts by startedAt/modified desc).
- Home "Recent meetings" = `allMeetings.slice(0, 3)` of that same server order - correct.
- Open-meetings lobby (`GET /api/meetings`) sorts by createdAt desc - correct.
- Separate, minor: the no-index fallback of `GET /api/proposals` sorts by `meetingFilename`; filenames are `meeting-<CODE>-<date>.md`, so that is code order, not date order.

## How it was verified headlessly (no browser, no server)
Slice the real functions out of the inline script and run them in Node: take the text of `public/index.html` between `function sameDay(` and `function renderMeetingGroups(`, wrap it in `new Function('t', code + '; return { meetingGroup };')` with an i18n stub `t = k => k`, feed synthetic `startedAt` values (today, 10/21/42 days ago, null), apply the page's own `sort((a,b) => b.order - a.order)`. Output put three older-week groups above `today`. Anchor on function-declaration markers, not line numbers (the file moves daily). Say plainly that pixels were not seen.

## Reusable lesson
Whenever a sort key is built from two different mechanisms (named buckets + computed values), check that the scales cannot overlap. Pick one scale, or make the named buckets obviously dominate (e.g. 3e15/2e15/1e15 above any `getTime()`), or sort by a tuple. The same smell: `Infinity`/`-Infinity` sentinels next to arithmetic comparators (`b - a`) - fine for one sentinel, NaN if two share a value.

## Refinement outcome
Task 5034 refined: title rewritten, spec + test plan (group-heading order asserted via node:test or a Playwright spec seeding startedAt across ~6 weeks, like `tests/folders.spec.js`), value 5 / effort 2 / risk 8 / intent_confidence 85, status `refined`. On JengoWork the 4-field PUT (description+value+effort+intent_confidence+risk) did NOT auto-advance out of backlog; the explicit status PUT was needed (matches `jengowork-refined-auto-advance-blocked-by-extra-score-field-3054.md`).

Related: `jengo-live-meeting-merge-to-develop-is-a-deploy-4790-review.md` (a merge to develop deploys).
