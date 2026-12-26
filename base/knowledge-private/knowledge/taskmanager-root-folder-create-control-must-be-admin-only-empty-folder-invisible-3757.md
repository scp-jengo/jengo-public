---
name: taskmanager-root-folder-create-control-must-be-admin-only-empty-folder-invisible-3757
description: TaskManager sidebar "create root folder" (task 3757) - GET /api/folders hides empty folders from non-admins (3653), so a create-folder control shown to non-admins produces folders that vanish right after creation
metadata:
  type: project
---

Task 3757 asked for a labeled control in `AppSidebar.tsx`'s Boards header that calls
`api.createFolder(name, null)` (nothing in the live UI created a root folder; only the folder
"..." menu's "New subfolder" existed, task 3649). Its Done-when says "the new folder appears in
the sidebar tree".

**Why this is not a plain wire-up:** `FoldersController.List` (task 3653, see
[[taskmanager-folder-subtree-filter-admin-empty-containers-3653]]) returns a non-admin only
folders that contain (directly or nested) a board they can access. `Create` has no such gate
(only `IsCustomer` -> Forbid). So a non-admin who creates an empty root folder gets a 200 and a
row in the DB, but `onChanged()` re-fetches `/api/folders` and the folder is not in the response:
the tree looks unchanged and the user sees nothing. Admin bypasses the filter, so admin sees it.
The existing `addSubfolder` has the same latent problem for non-admins (out of scope of 3757).

**How to apply:** when refining/reviewing any "create X" UI whose list endpoint has a
visibility filter added later, check that a freshly created empty X passes that filter for the
role shown the control. Here the spec gates the button on the `isAdmin` prop AppSidebar already
receives; the alternative (non-admin creators see their own empty folders) needs a backend
change (creator tracking) and was left as a stated, unconfirmed inference in the task comment
(intent_confidence 78, value 8, effort 3). Legacy `Sidebar.tsx` is dead code
([[taskmanager-sidebar-tsx-dead-code-appsidebar-live-3396]]) - the control belongs only in
AppSidebar.
