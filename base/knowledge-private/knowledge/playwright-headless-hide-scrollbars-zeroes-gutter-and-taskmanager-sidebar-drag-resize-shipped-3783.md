---
name: playwright-headless-hide-scrollbars-zeroes-gutter-and-taskmanager-sidebar-drag-resize-shipped-3783
description: Playwright headless Chromium launches with --hide-scrollbars, so el.offsetWidth - el.clientWidth is 0 for every scroller and any "scrollbar >= N px" check passes/fails vacuously; launch with ignore_default_args=['--hide-scrollbars']. Also records how TaskManager sidebar drag-to-resize + 14px scrollbar shipped (PR #142, JengoWork 3783).
metadata:
  type: pattern
---

# Measuring scrollbar width in headless Playwright + TaskManager sidebar resize (task 3783, 2026-09-20)

Follow-up to [[taskmanager-sidebar-resize-rail-is-cosmetic-plus-chromium-scrollbar-width-overrides-webkit-3783]]
(the refinement). This is the implementation session.

## Verification trap: the gutter reads 0 in headless Chromium

`playwright.chromium.launch()` in headless mode passes `--hide-scrollbars` by default. With it,
a scroller that clearly overflows (`scrollHeight 1856 > clientHeight 586`) reports
`offsetWidth == clientWidth` (gutter 0), whatever the CSS says, and `getComputedStyle` still
shows the CSS you wrote (`scrollbar-width: auto`). A ticket whose Done-when is "offsetWidth minus
clientWidth is 12 or more" therefore looks broken (or, for a `>=` check inverted, vacuously fine).
Fix: `p.chromium.launch(ignore_default_args=['--hide-scrollbars'])`. After that the numbers are real:
pre-change native thin bar = 10px, new `::-webkit-scrollbar { width: 14px }` = 14px. Also screenshot
with the flag off, otherwise the bar is not even in the image.

Baseline trick used: inject `[data-slot="sidebar-content"]{scrollbar-width:thin !important;
scrollbar-color:var(--border) transparent !important}` with `page.add_style_tag`, measure and
screenshot ("before"), then remove the tag and measure the real rule ("after") in the same page.

## What shipped (PR #142, frontend only)

- `SidebarRail` in `components/ui/sidebar.tsx`: pointer-drag resize, 4px threshold separates drag from
  click, a finished drag sets a `suppressClick` ref so the trailing click does not toggle, clamp
  14-28rem, persisted in `localStorage` `taskmanager.sidebarWidth`. Only when `!isMobile` and
  `state === 'expanded'`.
- Width state lives in a SECOND context (`SidebarResizeContext`), not in `useSidebar()`'s value, so a
  drag re-renders only the rail; provider children are the same element refs and bail out. Width
  transitions are disabled while dragging via `data-resizing` on the wrapper +
  `group-data-[resizing=true]/sidebar-wrapper:transition-none` on the gap and container.
- App.css: `[data-slot="sidebar-content"]` resets `scrollbar-width/color: auto` (else Chromium 121+
  ignores the `::-webkit-scrollbar` rules), 14px track, 2px transparent border + `background-clip:
  content-box` thumb (10px visible, 14px grab area). `@supports not selector(::-webkit-scrollbar)`
  gives Firefox visible colours (untested).
- jsdom 30 has `PointerEvent` with `clientX`/`pointerId`, so `fireEvent.pointerDown/Move/Up` drive the
  drag in vitest; `setPointerCapture`/`hasPointerCapture` are absent, guard with `?.`.

## Local verification recipe that worked (2 min)

`npm run build` (writes into `TaskManager.Api/wwwroot`, gitignored) -> `dotnet build` -> run
`dotnet bin/Debug/net10.0/TaskManager.Api.dll --urls http://<ip-address>:<port>` from the project dir with
`ConnectionStrings__Default=Data Source=C:/temp/<id>/scratch.db`, `ASPNETCORE_ENVIRONMENT=Production` ->
seed agent User + ApiKey via sqlite3 (see [[taskmanager-dev-bypass-admin-mismatch-seed-agent-key-3732]])
-> create boards through `POST /api/boards` -> Playwright `extra_http_headers={"Authorization": token}`.
`$!` from bash is the MSYS pid; find the real one with `Get-NetTCPConnection -LocalPort <port> -State Listen`
and stop only that PID. The header also gets sent to fonts.gstatic.com and causes harmless CORS
console errors.
