---
name: taskmanager-sidebar-resize-rail-is-cosmetic-plus-chromium-scrollbar-width-overrides-webkit-3783
description: TaskManager left sidebar - the "<-> resize" cursor on the sidebar edge is a cosmetic class on SidebarRail (click only toggles collapse, width is the fixed SIDEBAR_WIDTH 16rem constant), and the sidebar scroller is fought by App.css global `* { scrollbar-width: thin }` which in current Chromium disables any ::-webkit-scrollbar width override; refined 2026-09-20 (JengoWork 3783)
metadata:
  type: project
---

# TaskManager sidebar: resize handle is fake, scrollbar override needs a reset (task 3783, 2026-09-20)

Ticket 3783 ("scrollbar in the left sidebar is barely selectable, and the <-> resize icon
when dragged should make the bar bigger/smaller on desktop") turned out to describe two
real, independent gaps in the shadcn-based `AppSidebar.tsx` (the live sidebar; `Sidebar.tsx`
is dead code, see [[taskmanager-sidebar-tsx-dead-code-appsidebar-live-3396]]).

## Findings (read from origin/develop, local `main` checkout was 21 commits behind)

- **The resize cursor is cosmetic.** `components/ui/sidebar.tsx` `SidebarRail` carries
  `cursor-w-resize` classes (stock shadcn) but its only handler is `onClick={toggleSidebar}`.
  Sidebar width is the constant `SIDEBAR_WIDTH = '16rem'` written to `--sidebar-width` on
  `SidebarProvider`; nothing reads a pointer drag. Only `sidebar_state` (open/closed) is
  persisted, via a cookie. A user who sees the resize cursor and drags gets no effect - not
  a regression, a never-built feature. Any implementation must keep click-to-toggle working
  (distinguish click from drag by a movement threshold).
- **The scroller is `SidebarContent` (`overflow-auto`)**, and `App.css` (PR #102, restored
  visible scrollbars after the UX overhaul) sets `* { scrollbar-width: thin; scrollbar-color:
  var(--border) transparent }` plus `::-webkit-scrollbar { width: 8px }`. Thumb colour is
  `--border` (#d4d4d4 light / #2a2a2a dark) on a near-identical sidebar background, so the
  thumb is both narrow and low-contrast.
- **Trap for the implementer:** in Chromium 121+, a non-auto standard `scrollbar-width` or
  `scrollbar-color` on an element makes the browser ignore that element's
  `::-webkit-scrollbar` rules. Adding a wider `::-webkit-scrollbar { width: 14px }` for the
  sidebar therefore does nothing while the `*` rule still applies `scrollbar-width: thin`;
  the override must first reset `scrollbar-width: auto; scrollbar-color: auto` on the sidebar
  scroller. Machine check: `el.offsetWidth - el.clientWidth` on the scroller.

## Disposition

Refined to `refined` (value 8, effort 5, intent_confidence 78). Uncertainties named in the
ticket comment: "bar" read as the sidebar (not the scrollbar), and the 12px / 14rem-28rem
limits and width persistence are refiner-chosen defaults.

## Process note

First draft of the description was 2513 chars (cap 2485; target 600-1500) - a spec with five
Done-when boxes plus test/review/technical sections lands around 2100 after trimming, so
budget for it up front rather than iterating on the length assert.
