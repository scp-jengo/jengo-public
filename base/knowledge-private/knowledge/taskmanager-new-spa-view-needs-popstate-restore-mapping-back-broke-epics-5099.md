---
title: TaskManager - a new SPA view/route also needs a popstate restore() mapping, or Back breaks (task 5099 review)
source: review of <github-org>/taskmanager PR #292 (EH-02 epic portfolio + drilldown), 2026-10-13
type: discovery
date_integrated: 2026-10-13
tags: [taskmanager, react, routing, popstate, back-button, playwright, review]
relevance_to_jengo: every new top-level screen added to the TaskManager shell hits the same trap; the implementer's own browser script passed 21/21 because it only ever typed URLs
---

# A new TaskManager view needs three route touch points, not two

`frontend/src/App.tsx` keeps one `view` state and mirrors it into the address bar by hand. A new screen (here `/epics`)
needs ALL of:

1. the initial `useState` view (a page load on the URL),
2. `selectView()` (push the URL when the sidebar item is clicked, and clear it when leaving),
3. the **popstate `restore()`** added by task 5249 (Back/Forward).

PR #292 did 1 and 2 and forgot 3. `restore()` ends with `setView('board')` as the catch-all, so every popstate onto
`/epics...` flipped the app to the board view:

- Back from `/epics?epic=1` to `/epics`: the app jumped to some board and `BoardView`'s URL effect pushed
  `/board/<ref>` over the history, so Forward was lost too.
- Back from a task opened out of the drilldown: URL read `/epics?epic=1` but the task editor stayed on screen.

The page-level `onPop` handler inside `EpicsPage` was correct and masked nothing: App's listener fires too and unmounts
the page first. Fix = one line in `restore()` (`if (location.pathname === EPICS_PATH) { setView('epics'); return }`).

## Why nothing caught it

- `EpicsPage.test.tsx` tests the page alone; there is no App-level test harness (App.tsx is too large to mount).
- The implementer's Playwright script (`scripts/verify-5099-epics.py`, 21/21) reached every screen with `page.goto(url)`.
  A typed URL is a fresh page load, so it exercises touch point 1 only. Same family as the "verified the direct URL, never
  the click-through" traps in the relative-link and SPA-catch-all notes.

## How to apply (review checklist for any TaskManager PR that adds a screen or URL shape)

- grep `restore` / `popstate` in App.tsx for the new pathname.
- In the browser: reach the screen by clicking (sidebar, then a row), press Back, press Forward, open a task from it and
  press Back. Assert URL AND the visible `h1`, not only the URL (the second failure had a correct URL and the wrong screen).
- Add the click-through checks to the PR's verify script (R1-R4 in verify-5099-epics.py are a template).

Related: a PR's own new test file can be red at its own head when develop moved a shared mock (here the `@dnd-kit/core`
mock lacked `TouchSensor` / `useDndContext` after #293, 9/9 failing). Re-run the PR's NEW test files alone after every
develop merge, not only the aggregate - the aggregate hid them among the 34 known baseline failures
(33 AppSidebar + 1 TaskDetailPanel, confirmed identical on clean develop 0703fe8).
