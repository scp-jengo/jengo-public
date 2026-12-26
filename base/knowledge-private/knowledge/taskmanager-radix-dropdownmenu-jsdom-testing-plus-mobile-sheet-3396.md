---
title: TaskManager — testing Radix DropdownMenu in jsdom needs pointerdown (not click), and the mobile sidebar Sheet must be opened before any tree content exists
source: JengoWork task 3396 (TaskManager, <github-org>/taskmanager), round 2 — human-testing-failed after PR #104 merged
type: pattern
date_integrated: 2026-09-16
tags: [taskmanager, vitest, testing-library, radix, jsdom, playwright, mobile-sheet]
relevance_to_jengo: reusable across every TaskManager component that uses the shadcn/Radix DropdownMenu (there was zero prior test precedent for it in this repo), and extends the existing local-dev-bypass Playwright recipe for anything that lives inside the mobile Sidebar Sheet.
---

# Radix DropdownMenu jsdom tests + mobile Sheet Playwright gotcha

## Core Claims

1. **Radix's `DropdownMenuTrigger` opens on `onPointerDown`, not `onClick`.** A plain
   `fireEvent.click(trigger)` in a vitest/@testing-library/react test never opens the menu —
   `DropdownMenuContent` never mounts, and every `findByText`/`findByRole` query against menu
   items times out with no other error signal. Fix: `fireEvent.pointerDown(trigger, { button: 0
   })`. Once open, `DropdownMenuItem` (`onClick: composeEventHandlers(props.onClick,
   handleSelect)`) and `DropdownMenuSubTrigger` (has both `onClick` and `onPointerMove` hover
   handlers) both respond fine to plain `fireEvent.click` — only the top-level trigger needs the
   pointerdown workaround.
2. jsdom has no `Element.prototype.hasPointerCapture`/`releasePointerCapture`/`scrollIntoView` —
   Radix's Menu/Popper internals call these unconditionally, so without polyfilling them in
   `beforeAll` (same pattern this repo's test files already use for `window.matchMedia`), tests
   throw `TypeError: target.hasPointerCapture is not a function` deep inside Radix, not at the
   call site.
3. **A `getByText`/`getByRole` query that matches BOTH a sidebar tree row's label and a
   `DropdownMenuSubContent` item with the identical text (e.g. a folder named "Clients" and a
   "Move to folder → Clients" submenu entry) throws `Found multiple elements`.** Scope with
   `findByRole('menuitem', { name: '...' })`, not `findByText`, whenever the same string
   plausibly exists elsewhere in the tree.
4. **This repo has zero prior test coverage of a Radix DropdownMenu interaction** (grepped
   `*.test.tsx` for `DropdownMenu` — no hits before this task). PR #104 (round 1 of this same
   task) added a Rename menu item with no test at all; round 2 (task 3396) is the first to
   actually click through one, in `AppSidebar.test.tsx`.
5. **Live Playwright verification gotcha (extends the existing dev-bypass recipe): at mobile
   viewport widths, TaskManager's whole sidebar renders inside a Radix `Sheet` that is NOT in
   the DOM until the hamburger (`[data-slot="sidebar-trigger"]`) is tapped once.** A script that
   waits for `text=<some board name>` right after `page.goto()` can pass (the board name also
   renders as the page's main heading, outside the sidebar) while every sidebar-scoped selector
   — including any board-row "…" actions button — times out, because the Sheet's content simply
   isn't mounted yet. Click the trigger exactly once (a second click while it's already open
   toggles it closed and the Sheet's own full-viewport backdrop overlay then intercepts every
   subsequent click on the trigger itself, `subtree intercepts pointer events`). Also: a `folder`
   the board gets moved into via UI interaction starts collapsed again after the move — expand it
   again (click the folder row) before continuing to interact with a row inside it. Avoid
   `page.reload()` between steps if at all possible — it closes the mobile Sheet again and forces
   redoing this whole open/expand dance; prefer verifying persistence via a follow-up `curl`
   against the same cookie session instead of a UI reload.
6. **This app's own `isAdmin` formula in `App.tsx` treats an EMPTY `iamRoles` array as admin**:
   `const isAdmin = !me ? false : (me.iamRoles?.includes('admin') || !me.iamRoles?.length)`. The
   local `Auth:DevUser` dev-bypass session always has `iamRoles: []` (see
   `taskmanager-devbypass-admin-claim-plus-stale-technical-notes-3217.md`), so under this
   formula it evaluates `isAdmin === true`, not false. This is a genuinely different fact from
   that doc's "the dev-bypass session has no role claims" — it means the plain dev-bypass session
   *cannot* be used to live-verify an `isAdmin === false` UI branch (e.g. an admin-gated Delete
   button correctly hidden) without either the throwaway `Program.cs` claim-editing trick from
   that doc (which only produces MORE admin-ness, not less) or seeding a real non-empty,
   non-admin `iamRoles` value that survives the claim-reset middleware — which that doc already
   established doesn't survive under the cookie-session path. Coverage for the negative
   (non-admin-hides-X) branch is therefore usually a unit-test-only concern on this repo, not a
   live-Playwright one; say so explicitly in the PR/ClickUp verification note rather than
   silently skipping it.

## Implications for Jengo

- Any future TaskManager task touching a component that uses `DropdownMenu`/`DropdownMenuSub`
  (there are several: `AppSidebar`'s `BoardSwitcher` and `BoardTree`, and likely others as the
  shadcn migration continues) can reuse the `beforeAll` polyfill block + `pointerdown`-to-open
  pattern directly, rather than re-deriving it from a failing test run.
- Any live Playwright check that needs to reach sidebar content at a mobile viewport width must
  open the Sheet first — don't assume `text=<board name>` succeeding proves the sidebar itself is
  reachable.
- Don't reach for a live non-admin Playwright pass on this repo by default — check whether
  `isAdmin`'s specific formula in the component under test would even produce `false` for a
  dev-bypass user before spending time trying to set one up.

## Connections to Existing Knowledge

- `taskmanager-devbypass-admin-claim-plus-stale-technical-notes-3217.md` — the claim-reset
  middleware and self-fetch vs. prop-threaded admin gate findings this doc's point 6 builds on.
- `taskmanager-local-dev-bypass-auth-playwright-verification.md` — the base dev-bypass +
  Playwright recipe this doc's point 5 is an addendum-class finding for.
- `taskmanager-sidebar-tsx-dead-code-appsidebar-live-3396.md` — round 1 of this same task,
  establishing that the legacy `Sidebar.tsx` menu (Access, Move to folder, Mark active/inactive,
  AGI toggle, Delete) never made it into the `AppSidebar`/`BoardTree` redesign; round 2 (this
  session) is the fix that actually restores them, after the owner's live test caught the gap.

## Actionable Takeaways

1. Reuse the `beforeAll` pointer-capture/scrollIntoView polyfill + `fireEvent.pointerDown(...,
   {button: 0})`-to-open pattern for any future TaskManager Radix DropdownMenu test.
2. Scope ambiguous-text queries inside a DropdownMenu to `getByRole('menuitem', {name})`.
3. For any mobile-viewport Playwright check on this repo, tap `[data-slot="sidebar-trigger"]`
   once before querying anything inside the sidebar, and avoid `page.reload()` mid-script —
   verify persistence via a follow-up `curl` on the same cookie session instead.
4. Don't attempt a live non-admin-gate Playwright check here without first confirming the
   component's actual `isAdmin` formula can produce `false` for a dev-bypass session.
