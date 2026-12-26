---
name: taskmanager-sidebar-tsx-dead-code-appsidebar-live-3396
description: TaskManager's frontend/src/Sidebar.tsx is dead code (only its own test imports it) since the AppSidebar.tsx/shadcn redesign (PR #100) — a task's own file:line technical notes citing Sidebar.tsx or App.css hover-gates are stale and must be re-verified against App.tsx's actual imports before implementing; confirmed 4x (3396, 3397, 3649, 3733) including a case where the dead file already had a complete-looking implementation of the exact feature being asked for
metadata:
  type: project
---

# TaskManager: Sidebar.tsx is dead code, AppSidebar.tsx is what's live (2026-09-15, task 3396)

Task 3396 ("Add board rename to the board actions menu, and make that menu reachable on
mobile") had detailed Technical notes citing `frontend/src/Sidebar.tsx:119-138`
(`renderBoard`, board actions menu) and `App.css:408-409` (hover-only `.tree-action`
visibility). Both citations were **stale** — `Sidebar.tsx` is not rendered anywhere in the
live app. `App.tsx` imports `AppSidebar` from `./AppSidebar`, not `Sidebar` from
`./Sidebar`; the only reference to `Sidebar.tsx` in the whole frontend is its own
`Sidebar.test.tsx`. A prior UX-overhaul PR (#100, merged ~2026-09-14) replaced the entire
sidebar with a shadcn-based `AppSidebar.tsx`/`BoardTree` and never deleted the old file or
its test.

**The live redesign is not a superset of the old sidebar's features.** `AppSidebar.tsx`'s
`BoardTree.renderBoard` shipped with a bare board-name button and *no* actions menu at
all — no rename, no move-to-folder, no mark-active/inactive, no AGI-monitored toggle.
Some of the old menu's actions migrated elsewhere (Access → the Users admin page via
`ManageUsersView.tsx` reusing `BoardAccess.tsx`'s `revokeAccessWithConfirm` helper;
Delete board → a toolbar button in `BoardView.tsx`, admin-only); the rest (Move to
folder, Mark active/inactive, AGI-monitored toggle, and now-fixed Rename) simply have no
live UI entry point at all.

## Why a refinement session missed this

The refinement comment on task 3396 (visible before implementation) described the menu as
already having "Move to folder, Access, Mark inactive/active, and Delete - no Rename" —
i.e. it was written against `Sidebar.tsx`, the same stale file. Grepping/reading a file by
name without first confirming it's actually imported by the app's entry point can produce a
confident, detailed, and entirely wrong technical spec.

## Actionable takeaway

Before trusting a task's own file:line technical notes (or writing new ones during
refinement) for any React/Vue/etc. frontend component, confirm the cited file is actually
on the live import graph — `grep -rn "from './ComponentName'" src/App.tsx` (or trace one
hop further if App.tsx delegates) — not just that the file exists and has plausible-looking
content. This is a sibling failure mode to the already-documented "stale main vs. develop
checkout" trap ([[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]]):
both look like a normal, matching file until you check it against the actual thing that's
live, and both can independently apply to the same task (this session hit the stale-branch
trap too — the base repo's own checkout was sitting on `main`, and only the `develop`-based
worktree revealed the real, further-evolved `Sidebar.tsx` content before the dead-code
discovery on top of that).

## The fix that worked: shadcn's `SidebarMenuAction showOnHover`

Once redirected to the real component, the actual "make it tappable on mobile" requirement
solved itself for free: `components/ui/sidebar.tsx`'s `SidebarMenuAction` component (with
`showOnHover`) already implements a hide-until-hover-only-at-`md:`-breakpoint pattern via
Tailwind (`md:opacity-0` plus `group-hover/menu-item:opacity-100` etc.) — below 768px there
is no `opacity-0` class in effect at all, so the trigger stays fully visible/tappable with
zero custom CSS. `sidebarMenuButtonVariants` also auto-reserves right padding
(`group-has-data-[sidebar=menu-action]/menu-item:pr-8`) when a sibling
`data-sidebar="menu-action"` element is present, so the row layout doesn't need manual
spacing adjustments either. Worth reaching for `SidebarMenuAction`/`showOnHover` by default
for any future "add a hover-reveal row action" ask in this shadcn-sidebar codebase, instead
of hand-rolling opacity/visibility classes.

## Connections

- [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]] — sibling
  "trust but verify which checkout/branch is actually live" trap, hit in the same session.
- [[taskmanager-mobile-bug-report-hover-only-css-gate-not-missing-feature-3396]] — the
  refinement-session knowledge doc for this same task, written against the stale file;
  its CSS-gate diagnosis was directionally right (a real component once had exactly that
  hover-gate bug) but pointed at code nobody's browser ever loads.

## Update 2026-09-15 (task 3397, review session) — a stale citation of Sidebar.tsx does NOT
## imply the described feature is unreachable; verify AppSidebar.tsx's own wiring per-case

Task 3397's own technical notes cited `frontend/src/AuditView.tsx (Sidebar.tsx:206)` for how
the sidebar's "Audit log" nav item reaches the page — the same stale-file pattern this doc
documents. Reviewing PR #105, the natural next worry was that the whole Audit Log page might
be reachable only through dead code, same as task 3396's missing board-actions menu. That
worry was wrong here: `grep -n "audit" frontend/src/AppSidebar.tsx` showed a real, live
`SidebarMenuButton` wired to `view === 'audit'`, and `App.tsx` renders `<AuditView />` for
that view — the feature is genuinely reachable in the live app, only the file:line citation
in the task's technical notes was stale.

**Takeaway:** finding a stale `Sidebar.tsx` citation on a TaskManager task is not by itself
evidence the referenced feature is dead — `Sidebar.tsx` and `AppSidebar.tsx` diverged at
different times for different features (the board actions menu never migrated; the Audit Log
nav item did). Always grep `AppSidebar.tsx` for the specific feature/view in question rather
than assuming a stale-citation task inherits task 3396's "no live entry point" conclusion.

## Update 2026-09-19 (task 3649) — a THIRD confirmed instance, this time for folders, plus
## the always-visible counterpart to `showOnHover`

Task 3649 ("Add a discoverable Create Board option to folder menus and the sidebar root")
had the same stale-citation shape again: its Problem/Solution/Technical notes all cited
`Sidebar.tsx` line numbers (hover-only `.tree-folder-actions`, an unlabeled root `<input>`).
`grep -rn "Sidebar'" frontend/src/*.tsx` (excluding `AppSidebar`/`ui/sidebar` matches) still
shows only `Sidebar.test.tsx` importing it — unchanged since task 3396.

New finding this time: **`AppSidebar.tsx`'s folder rows had NO actions at all**, not just a
hover-gated subset like the board-menu case in 3396 — no create-board-in-folder, no rename,
no new-subfolder, no delete-folder, and no root-level-folder creation anywhere (old or new
UI). Confirmed via `grep -n "addFolder\|createFolder" frontend/src/AppSidebar.tsx` returning
nothing before this task's fix. Board rows already had their own `DropdownMenu` +
`SidebarMenuAction showOnHover` trigger (from 3396); folders got the identical structural
pattern but *without* `showOnHover`, since the task explicitly required the trigger to be
visible without hovering (not just tappable-on-mobile like the board trigger already was).
Passing no `showOnHover` prop to `SidebarMenuAction` is the correct way to get an
always-visible row action in this shadcn-based sidebar — the component's hover-hiding classes
are ONLY applied when that prop is true; omitting it (default `false`) leaves the trigger at
full opacity on every breakpoint. Worth remembering as the direct counterpart to this doc's
own "reach for `showOnHover` by default" tip above — the choice is a one-line prop, not a
different component.

Root-level folder creation specifically has NO UI path anywhere, even after this fix (only
subfolder creation from inside an existing folder's new menu) — filed as JengoWork task 3757
rather than expanding this PR's scope, since no Done-when item asked for it.

## Connections (2026-09-19 addition)
- [[taskmanager-local-dev-bypass-auth-playwright-verification]] — the verification recipe
  used to confirm this fix end-to-end; see its own 2026-09-19 addendum for a new shared-host
  port-collision wrinkle hit this session.

## Update 2026-09-19 (task 3733) — a FOURTH confirmed instance, and a new wrinkle: the dead
## file can already contain a complete, working-looking implementation of the very feature asked for

Task 3733 ("Add pin/favorite for boards in the sidebar project list") had the same
stale-citation shape a fourth time: Problem/Done-when/Technical notes all cited `Sidebar.tsx`
(`renderBoard`, a `COLLAPSE_KEY`/`EXPANDED_KEY` localStorage convention) as the file to change.
`grep -rn "from './Sidebar'"` again showed only `Sidebar.test.tsx` importing it, and
`AppSidebar.test.tsx`'s own comment ("restored from the legacy (dead-code) Sidebar tree",
added by the task-3396 fix) is now a standing, load-bearing confirmation baked into the repo
itself — worth grepping for that exact phrase first before re-deriving dead-code status from
scratch on any future task.

New wrinkle this time, worse than the missing-menu-action case in 3396/3649: `Sidebar.tsx`
ALREADY HAD a complete, plausible-looking pin/favorite implementation — a `favorites: number[]`
prop, `onToggleFavorite` callback, a "★ Unpin from favorites / ☆ Pin to favorites" row in the
board actions menu, and a whole rendered "Favorites" section with its own header, count badge,
and empty state. Skimming `Sidebar.tsx` alone (without first confirming it's on the live import
graph) would make a reasonable reader conclude the feature already exists and just needs
surfacing/wiring — it does not: the `favorites`/`onToggleFavorite` props aren't threaded from
anywhere (no caller passes them, since nothing imports `Sidebar`), and `AppSidebar.tsx` has no
equivalent state at all. The fully-built-looking legacy code was a false signal in the opposite
direction from 3396/3649's "menu action is just missing" — here the risk was assuming
existing-and-just-needs-connecting, when the real gap was ground-up implementation against a
structurally different component (shadcn `SidebarMenuButton`/`SidebarMenuAction` vs. the old
custom CSS-class tree rows).

Fix shipped in `AppSidebar.tsx`/`BoardTree` instead: `taskmanager.pinnedBoards` localStorage key
(array of ids, same tier as `EXPANDED_FOLDERS_KEY`), a pin/star `button` positioned at
`right-6` (one slot left of the existing `SidebarMenuAction` "…" trigger at `right-1`, since
`cn`/`twMerge` resolves the conflicting `right-*` utility cleanly), and a `PinnedBoards`
component reusing the same `SidebarMenuButton` row markup as `BoardTree.renderBoard` for visual
consistency — the pinned-boards list is derived by mapping ids through the live `boards` prop
each render, so a board whose folder was deleted or that got marked inactive still renders fine
(it never reads `folderId`).

### Actionable takeaway
When a TaskManager sidebar task's technical notes cite `Sidebar.tsx` and that file **already
contains a plausible implementation of the exact feature being asked for**, do not treat that as
evidence the feature is done or half-done — treat it as a stronger version of the same
stale-citation trap. Confirm dead-code status first (grep for `AppSidebar.test.tsx`'s "legacy
(dead-code) Sidebar tree" phrase, or re-derive via `grep -rn "from '\./Sidebar'"`), then
re-implement fresh against `AppSidebar.tsx`'s actual component structure rather than trying to
port/rewire the legacy code, since the two sidebars' underlying primitives (custom CSS tree rows
vs. shadcn `Sidebar*` components) are not drop-in compatible.

### Connections (2026-09-19/3733 addition)
- [[taskmanager-dev-bypass-admin-mismatch-seed-agent-key-3732]] and
  [[taskmanager-no-launch-profile-drops-development-environment-3731]] — the dev-bypass
  Playwright recipe used to verify this task; unlike those two, this feature needed no admin
  rights (client-side-only, no board mutation), so the plain `Auth:DevUser` cookie login was
  sufficient without the agent-API-key-seeding step.

### Recurrence 2026-10-13 (task 4350)
PR #208 built the nested folder drag-and-drop into this dead `Sidebar.tsx` and was merged; the live sidebar still dragged the
whole top-level folder, so the task failed testing twice. Fixed in `AppSidebar.tsx` (PR #281). Check that a component is
imported by `App.tsx`/`AppSidebar` before adding UI to it. Details: [[taskmanager-4350-sidebar-dnd-built-in-dead-sidebar-tsx-twice-33-known-failures-were-one-test-helper-bug]].
