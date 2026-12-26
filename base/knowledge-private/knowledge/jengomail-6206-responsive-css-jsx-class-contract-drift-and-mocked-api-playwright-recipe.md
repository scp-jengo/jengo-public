# JengoMail 6206: responsive CSS / JSX class-contract drift + mocked-API Playwright recipe

Task 6206 (JengoMail board 37), PR <github-org>/jengomail#87, reviewed 2026-10-21.

## What broke
The phone layout (task 3544) is driven by an `@media (max-width: 1023px)` block in `frontend/src/App.css`
that keys on **class names**: `.app.mobile-pane-list|reading` (which pane shows), `.sidebar.drawer-open`
(drawer slides in), plus a `.mobile-drawer-backdrop.open` rule that did not exist at all. A later MailView
refactor rendered `data-mobile-pane` on `.mail-shell` and `.sidebar.open` instead. Nothing failed to compile:
`tsc`, `vite build` and all 59 vitest tests stayed green, and the result on a phone was a blank list pane,
a drawer that never opened (so "Add account", which lives in the drawer, was unreachable) and an invisible backdrop.

## Why no automated gate saw it
CSS class strings and JSX class strings are not type-checked against each other, and the unit tests render
no layout. Only a real browser at the phone viewport observes the contract.

## Review checklist for any responsive/mobile UI diff
- Grep the `@media` block for every selector that includes a state class, then grep the TSX for the same
  literal. A selector with no producer (or a producer with no selector) is the bug.
- Count duplicates: leftover per-pane bars from an earlier iteration (`.mail-mobile-bar` x3) only become
  visible once the panes render, so a fix that makes panes appear can surface stacked headers.
- Check the new global state rule is not wider than the media query it belongs to
  (`.mobile-drawer-backdrop.open { display:block }` is global; resizing past 1024px with the drawer open
  leaves the dim backdrop until one tap).

## Mocked-API Playwright recipe (no backend, no login)
1. `npm ci && npm run build` in `frontend/` writes the bundle to `JengoMail.Api/wwwroot` (git-ignored).
2. Serve that folder with a throwaway `http.server` thread; `page.route('**/api/**', handler)` fulfils the API.
3. Response shapes that must be OBJECTS or the app white-screens with `e is not iterable`:
   `/api/settings/language` -> `{language:'en'}`, `/api/preferences/sidebar-expanded-accounts` -> `{accountIds:[1]}`,
   `/api/chat/catchup-status` -> `{available:false,remaining:0,cursorDate:null,unavailableReason:null}`,
   `/api/proposals?` -> `{pendingCount:0,items:[]}`. Mail data: `/api/accounts` array, `/api/accounts/1/folders`
   array, `/api/accounts/1/threads` -> `{total,skip,take,threads:[...]}`, `/api/accounts/1/message` -> MessageDetail.
4. The app does NOT auto-select a folder: first load shows "Choose a folder to view messages" until a mailbox is
   tapped (same on desktop). Open the drawer first when asserting list rows; below 1024px the folder row sits
   off-screen until then, so a plain `.click()` times out ("element is outside of the viewport").
5. Run the SAME script against a `origin/develop` build to prove it fails on the reported symptom before trusting
   a pass (6206: 5 distinct FAILs on develop, 30/30 pass on the PR).

## Process note
the owner merged PR #87 himself minutes before the review dispatch finished and another session had already posted a
merge note and a score of 85 while the task stayed in `review`. Handled per the concurrent-merge rule: no re-merge,
re-verified independently, overwrote only `review_confidence` (85 -> 88, stated in the comment) and moved the task to
`testing`. See [[concurrent-merge-partial-completion-orphaned-clickup-state-3302]].
