---
name: taskmanager-folder-subtree-filter-admin-empty-containers-3653
description: TaskManager folder-list access filter (task 3653) — reusing AccessibleBoardIds for a container-presence check silently drops empty containers unless admin explicitly bypasses the filter
metadata:
  type: project
---

Task 3653 filtered `GET /api/folders` (and the ClickUp-compat
`GET /api/v2/space/{id}/folder`) to only return folders that contain an accessible board,
directly or via a nested sub-folder. New `BoardAccessExtensions.FoldersWithAccessibleBoard`
does the ancestor-walk; it reuses `AccessibleBoardIds` for the actual visibility rule rather
than duplicating admin/customer/tenant logic.

**Why:** `AccessibleBoardIds` special-cases admin by returning "every board id that exists",
not "skip filtering". That's fine for filtering boards themselves (an admin sees every board
either way), but it stops being a no-op once you build a *derived* container-presence check
on top of it (does this folder hold an accessible board anywhere in its subtree?). A
completely empty folder — no boards at all, even nested — has zero board ids in ANY set,
including "every board that exists", so a naive `folders.Where(subtreeHasAnyOf(accessibleBoardIds))`
silently drops empty folders even for an admin. That's a real regression: before this task,
folders were returned completely unfiltered, empty ones included.

**How to apply:** whenever you reuse `AccessibleBoardIds`/`HasBoardAccessAsync` to build a
filter on something OTHER than boards themselves (a container, a derived list, a count),
check whether admin's "return everything" answer at the board layer still means "return
everything" at your derived layer. If not — as with empty containers here — bypass the
filter explicitly for `IsAdmin` (`visibleIds = IsAdmin ? all.Select(x => x.Id).ToHashSet() : <subtree filter>`)
rather than trusting the board-level bypass to propagate. Verified via a dedicated test
(`FoldersApiTests.List_adminSeesEveryFolder_includingOneWithNoAccessibleBoardAnywhere`) that
would fail without the explicit bypass.

Separately: `FoldersController.List` already 403s every customer request unconditionally
(added by task 3595's PR #118, one day before 3653 was refined — "a tenant customer never
sees or manages folders"). Task 3653's own Done-when text ("admins and customers keep seeing
the same folders as today") predates that awareness slightly; the correct reading is "the
customer's existing 403 is unchanged", not "customers see a filtered folder list" — folders
are Forbidden to customers entirely, so there is no folder set to filter for them at all.
