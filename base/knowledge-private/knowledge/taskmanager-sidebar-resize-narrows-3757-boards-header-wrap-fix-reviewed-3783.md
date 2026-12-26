---
name: taskmanager-sidebar-resize-narrows-3757-boards-header-wrap-fix-reviewed-3783
description: Review of TaskManager PR #142 (sidebar drag-to-resize, JengoWork 3783) - merging develop showed task 3757's admin Boards header clipping below ~15.75rem; fixed with flex-wrap; header budget re-measured with a real 14px scrollbar
metadata:
  type: pattern
---

# Sidebar resize (3783) composed with the Boards header buttons (3757) - review 2026-09-20

Sequel to [[taskmanager-sidebar-boards-header-fit-budget-dutch-label-binds-3757]] and
[[playwright-headless-hide-scrollbars-zeroes-gutter-and-taskmanager-sidebar-drag-resize-shipped-3783]].

## What the review found

PR #142 (drag the rail, 14-28rem, 14px sidebar scrollbar) was correct on its own. `develop` had
moved: task 3757 (PR #140) added an admin-only "New folder" button beside "Create board". Only
`AGENT_PROGRESS.md` conflicted, so git said clean, but the two compose badly:

- 3757 measured a 238px header row with Playwright's default `--hide-scrollbars` (gutter 0). With
  a real scrollbar the row is 224px (16rem - padding - 14px bar) and the natural width of
  label + two buttons is 228px, so 16rem was already 4px over (it spilled into padding, unnoticed).
- Dragging narrower (min 14rem) put the row at 192px: "Create board" cut off and a horizontal
  scrollbar appeared in `SidebarContent` (`overflow-auto`). Any admin dragging below ~15.75rem hit it.
- Non-admins were fine (one button).

Fix made in the review (same PR): row `flex flex-wrap ... justify-between`, button wrapper `ml-auto`,
label `pr-0`, both buttons `px-0.5` (~216px natural). Verified in Chromium en+nl at 14/15/15.75/16/20rem:
one line at >=15.75rem, buttons wrap to a second line (row 53px) below, `scrollWidth == clientWidth`.

## Reusable lessons

1. When a task widens/narrows a shared shell (sidebar width, scrollbar gutter), re-measure every
   sibling task's "fits on one line" claim with a REAL gutter (`ignore_default_args=['--hide-scrollbars']`).
2. A sibling's fit budget measured without a scrollbar is off by the gutter; recompute from
   `row.scrollWidth` vs `row.clientWidth` in a run where the sidebar actually overflows vertically.
3. `flex-wrap` beats hiding labels for a discoverability control (3649/3757): no locale-specific
   pixel thresholds, nothing lost. Trim padding only enough to keep the DEFAULT width on one line.
4. Merge-conflict-free is not composition-safe: diff what develop changed in the component your
   PR's new range affects (here `AppSidebar.tsx`, untouched by the PR, changed by develop).
5. Dark-theme scrollbar thumb: `--text-muted` #64748b on sidebar #0a0a0a is ~4:1, fine for a 3:1 UI-component floor.

Local verification recipe unchanged: dotnet scratch DB + `ASPNETCORE_ENVIRONMENT=Development`
(dev user is client-side admin, so the admin-only header renders); set language server-side with
`PUT /api/auth/language` because the cached `taskmanager.language` is overwritten by `/api/auth/me`.
