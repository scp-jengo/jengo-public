TaskManager task-card/list links: real anchors + SPA-preserving new tab (task 4451, PR #222)
================================================================================================

Task asked for task cards to support middle-click/ctrl-click-to-new-tab.
A topic-keyword PR search immediately surfaced PR #201 (task 4344, merged
2 days earlier) with an almost identical title ("open board/task in new
tab via Ctrl/middle-click"). Per the PR-ALREADY-MERGED / DUPLICATE-SIBLING
protocol, the right move was NOT to skip this task as already-done, but to
audit the merged diff against THIS task's own acceptance criteria line by
line — which surfaced two real, separate gaps the sibling PR didn't cover:

1. **The sibling PR only converted a small "Open task" icon on the kanban
   card to a real `<a href>` — the card's own TITLE, the primary click
   target, was untouched**, still a plain `<span>`. Reading the actual
   current source (not trusting the PR title/description) is what caught
   this — the PR's own body only claimed to fix "kanban cards" generally.

2. **A second, more subtle bug found by literally checking the acceptance
   criteria one at a time**: the sibling PR's own `<a href>` conversions
   in `TasksView.tsx` (and the pre-existing link in `AuditView.tsx`) had
   **no `onClick` handler at all**. This app has no client-side router or
   global anchor-click interceptor — a bare `<a href="/board/...">` with
   no onClick means every plain left click triggers a REAL, full browser
   page navigation/reload, not SPA navigation. The sibling PR's own test
   plan only checked "does ctrl-click open a new tab" (trivially true for
   ANY anchor, needs zero code) and never checked "does a PLAIN click stay
   in the app" for those two links specifically — so a real functional gap
   shipped, silently, in an already-merged, already-reviewed PR.

**General lesson**: when a task's AC explicitly separates "ctrl/middle-
click opens new tab" from "plain click keeps SPA behavior (no reload)" as
two distinct bullet points, verify BOTH halves independently, even for
code that already looks converted to `<a href>`. A bare anchor conversion
trivially satisfies the modifier-click half for free (browser default
behavior) while completely failing the plain-click half if no onClick
exists — and a superficial "is this a real `<a href>` now?" code read can
miss that the plain-click half was never actually implemented.

## Verifying this class of bug needs a REAL browser, and `context.expect_page()` timing

jsdom/RTL cannot prove real new-tab-opening or real multi-step drag
gestures. Playwright's `context.expect_page()` DOES correctly catch a
native ctrl/middle-click-triggered anchor navigation (no `window.open`
needed in app code) — but the new page's `.url` can transiently read
`about:blank` right after `expect_page()` resolves; add
`new_page.wait_for_load_state("load")` PLUS a short explicit wait before
reading `.url`, or the check reports a false negative.

## dnd-kit drag verification: `drag_to()` is too coarse; a 422 during a drag test can mean the drag WORKED

A single Playwright `locator.drag_to()` call is unreliable against
dnd-kit (pointer-event + activation-distance based, not native HTML5 DnD)
— it failed identically on both the modified AND a freshly-reverted
unmodified baseline, proving it was a script limitation, not a real
regression (the standard way to rule this out: revert the diff, rerun the
exact same script, compare failure counts). A real multi-step
`mouse.down()` → several `mouse.move()` steps with small waits →
`mouse.up()` sequence gets dnd-kit's drag to fire correctly. When a drag
test fails with a 422 from the move API rather than "nothing happened",
read the 422 body before concluding the drag broke — a 422 means the drag
mechanism DID complete a real drop and call the real move endpoint; the
422 itself can be an unrelated, correctly-functioning gate (here: TaskManager's own comment gate rejecting a drop into a comment-gated
lane, because the test script's drop coordinates landed on the wrong
column) rather than evidence dnd-kit itself is broken.


## Update 2026-10-14 (task 5532, follow-up ask): which task items are STILL not anchors

the owner asked again for middle/right-click "Open in new tab" on task items (meeting GF4ODY). The auto-refinement on that ticket described Vue Router `router-link`; the repo is React 19 with no router library (same wrong-stack pattern as task 5534). What is already done on origin/develop: All Tasks (`TasksView`), board card title and the card "Open task" quick link (`BoardView`), `EpicWork`, `AuditView`, `SubtasksPanel`, all via `inAppLinkClick` from `frontend/src/linkClick.ts`. Since task 5409 a ctrl/cmd/shift-click on the board card TITLE is multi-select on purpose; middle-click and right-click still reach the browser there.

Still `<button>`/`<div onClick>` (no href, so no native new tab): Needs Human Attention card title and Jengo-phase task titles (`HumanAttentionView.tsx` `hv-card-title`, `hv-jengo-task-title`, `hv-jengo-blocked`), `CalendarView` / `BoardCalendarView` chips, `BoardGanttView` titles, and `TaskCard` (task editor side list + Batch Review list). Fix = same recipe: `<a href="/board/{boardPublicId}/task/{publicId}" onClick={e => inAppLinkClick(e, ...)}>`; CSS that targets `button.hv-card-title` and tests that look the title up by role `button` need updating. Check each surface for a "bulk select on modifier click" rule like 5409 before letting ctrl-click through.
