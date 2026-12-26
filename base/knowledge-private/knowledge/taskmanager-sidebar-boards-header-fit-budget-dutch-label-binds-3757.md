---
name: taskmanager-sidebar-boards-header-fit-budget-dutch-label-binds-3757
description: TaskManager AppSidebar Boards header has only ~238px for label + header buttons at the fixed 16rem width; the Dutch label width (not English) is what overflows when a second labeled button is added (task 3757, 2026-09-20)
metadata:
  type: project
---

# TaskManager sidebar Boards header: the width budget is set by Dutch, not English (task 3757)

Task 3757 added an admin-only "New folder" button beside "Create board" in `AppSidebar.tsx`'s
Boards header (JengoWork board 3, PR #140). Done-when required the header to stay on one line
at the narrowest sidebar width. Measured in headless Chromium (vite dev + Playwright
`page.route('**/api/**')` mock, see [[jengo-agi-frontend-only-verify-static-serve-playwright-mock-852]]
for the mock pattern):

- Sidebar is a fixed `SIDEBAR_WIDTH = 16rem` (256px); `SidebarGroup` padding leaves a **238px** row.
- Naive add (px-1.5 buttons, gap-1 icon/text, mr-1): English overflowed by ~3-8px, Dutch by ~29px
  ("Borden" + "Nieuwe map" + "Bord aanmaken"). English looks fine in a quick manual check; only the
  Dutch run shows the real constraint - always measure both locales.
- Tight padding (px-1, gap-0.5, label `pr-1`, no wrapper margin) still left NL 5px over. The real
  fix needed a shorter Dutch string: nl `appSidebar.createBoard` "Bord aanmaken" -> "Nieuw bord"
  (already the sibling `appSidebar.newBoard` wording). After that both locales have a 228px natural
  width, 10px spare; a 12px font would overflow by 1px, so the margin is ~8%.
- Measure with `row.scrollWidth` vs `row.clientWidth` and each child's `getBoundingClientRect()`;
  `justify-between` hides slack, so also sum the child widths for the "natural" width.

**How to apply:** any further control in this header (or a shrinking sidebar via task 3783's
resize idea) starts from this budget; check nl first. If the sidebar becomes narrower than 16rem,
labels cannot both stay visible - decide icon-only vs wrap explicitly rather than clipping.

Related: `appSidebar.createBoard` in nl.ts appears twice (a nested `newBoard` block at ~line 171
and the `appSidebar` block at ~304) - a repo-wide string replace hits both; anchor on the
neighboring `newSubfolder` line. Also see
[[taskmanager-root-folder-create-control-must-be-admin-only-empty-folder-invisible-3757]].
