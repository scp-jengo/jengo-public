---
title: Sticky header pins at the scroll container's content edge (padding gap shows scrolled text) + vitest returns '' for .css?raw
source: JengoWork task 3655 (board 3 taskmanager, testing-failed round after PR #130 -> PR #145)
type: pattern
date_integrated: 2026-09-20
tags: [taskmanager, css, sticky, scroll-container, padding, vitest, tsc, playwright, testing-failed]
relevance_to_jengo: Two reusable gotchas from making the task-detail header sticky - a CSS one (padding on the scroll container defeats a flush sticky pin) and a test-tooling one (a CSS-source guard test cannot use ?raw under vitest).
---

# Sticky header pins at the content edge; vitest empties CSS imports

## What happened

Task 3655 first shipped "save bar sticky" (PR #130, on top of task 2978's sticky Move-to row).
the owner replied "testing failed" with an annotated screenshot: a red box + "STICKS TO TOP" around
the title, status buttons, swimlane, Project/Due/Meeting, Auto-fill, Score, the 4 confidence
badges, Value, Effort and Human acceptance. The fix (PR #145) wraps all of that in ONE
`.task-detail-sticky-header` (`position: sticky; top: 0`) inside `TaskDetailPanel`.

## Gotcha 1 - sticky `top: 0` stops at the scroller's padding edge

`.task-editor-detail` / `.batch-body` are the scroll containers and had `padding: 1.25rem`.
Measured in Chromium: with the sticky header inside, `header.y - scroller.y == 20px` at every
scroll position, and the scrolled description text was visible in that 20px band ABOVE the
opaque header. Chrome positions a sticky box against the scroll container's content box, not
its scrollport edge, so container padding becomes a see-through gap.

Fix that works in every state: move the VERTICAL padding off the scroll container onto its
inner wrapper (`.task-editor-detail { padding: 0 1.25rem }`, `.task-editor-detail-inner
{ padding: 1.25rem 0 }`; same for `.batch-body` / `.batch-body-inner`, and the mobile 0.75rem
variant). Then `top: 0` pins flush (measured `header.y == scroller.y`). Rejected alternatives:
`top: calc(-1 * pad)` + `padding-top` (needs a negative margin that overlaps the row above when
unscrolled) and a `box-shadow` band above the header (paints over the previous sibling when not
stuck). The same trick also makes the bottom `position: sticky; bottom: 0` save bar flush.

## Gotcha 2 - a CSS-source guard test can't use `?raw` under vitest

jsdom applies no CSS, so a unit test cannot prove stickiness. A cheap guard is to assert the
rule still exists in `App.css`. But under vitest `import css from './App.css?raw'` (and
`?inline`) yields `''` - the CSS plugin empties it - so the assertion fails with a
misleading "rule not found". Read the file from disk instead:

```ts
/// <reference types="node" />
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
const appCss = readFileSync(resolve(process.cwd(), 'src/App.css'), 'utf8')
```

`process.cwd()` rather than `new URL(..., import.meta.url)` because jsdom's global `URL` is not
Node's `URL`. The `/// <reference types="node" />` line is what keeps a COLD `npx tsc -b --force`
green under this repo's restricted `"types": ["vite/client", ...]` (verified 2026-09-20; the
failure mode without it is [[vitest-passes-tsc-fails-node-imports-in-restricted-types-tsconfig-1436]]).

## Design decisions worth re-using

- A pinned header must be bounded: `max-height: 45vh; overflow-y: auto` so a narrow pane (544px
  when sidebar + chat are open) can never push the body off screen. Measured: 202px at a 760px
  pane, 260px at 544px.
- Let related widgets flow in ONE wrapping flex row (`display: contents` on the score wrapper)
  instead of stacking a second strip - saved ~90px at narrow widths.
- Mobile (<=768px): dissolve the wrapper with `display: contents` so only the pre-existing
  sticky row stays pinned - a full pinned header would fill a phone screen. Moving the Swimlane
  select OUT of that row (into the scrolling field row) kept the pinned row at its old 112px.
- A human's "testing failed" that quotes a screenshot: fetch it via
  `GET /api/items/{taskId}/attachments` (-> `latest.id`) then `GET /api/attachments/{id}`; the
  mock-up overrides the original Done-when where they conflict (here: the AI-confidence fields
  left the collapsed Advanced section because the owner wants them always visible).

## Related

[[sticky-flex-sibling-padding-double-counting]] (sticky stays in flow), [[taskmanager-stale-modal-technical-note-sticky-works-across-shared-scroll-contexts-2978]],
[[taskmanager-local-dev-bypass-auth-playwright-verification]] (scratch backend: `ConnectionStrings__Default`
+ `JengoAgi__BaseUrl=http://localhost:1` + `dotnet run --no-build --urls`; kill by the PID from `netstat -ano`).
