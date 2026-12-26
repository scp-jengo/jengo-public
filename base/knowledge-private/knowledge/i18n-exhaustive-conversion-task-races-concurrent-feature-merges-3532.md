---
title: A multi-hour exhaustive i18n-conversion task races ordinary concurrent feature merges — resolve conflicts by translating the newly-merged strings, not by picking a side
source: task 3532, PR #111 (TaskManager, Dutch/English i18n rollout)
type: pattern
date_integrated: 2026-09-16
tags: [taskmanager, i18n, merge-conflict, worktree, react-i18next, concurrent-sessions]
relevance_to_jengo: distinct from knowledge/review-i18n-sibling-tasks-same-line-collision-repeat-conflict-869efjup5.md — that doc covers a batch of topically-adjacent lint-sweep siblings colliding on the exact same line; this covers a single long-running "convert everything" task racing ORDINARY, topically-unrelated feature work merging underneath it for hours
---

# Exhaustive i18n-conversion tasks race concurrent feature merges; resolve by translating the new strings, not picking a side

## Core Claims

1. An "add i18n to the whole frontend" task (~24 components, hours of real work across
   multiple sessions) is structurally different from a normal scoped feature PR: because it
   touches nearly every user-facing file in the app, ANY unrelated feature PR that merges to
   the base branch while the i18n branch is still open has elevated odds of touching a file
   the i18n branch also touched — not because the two tasks are topically related (they
   aren't), but purely because the i18n branch's surface area is close to the whole app.
2. Confirmed on task 3532: two unrelated same-day PRs (#109, restoring a board-context menu
   with `Access`/`Move to folder`/`Mark active`/`Delete board` items in `AppSidebar.tsx`; #108,
   attachment versioning in `TaskDetailPanel.tsx` replacing `removeAttachment(Attachment)` with
   `removeVersion(AttachmentDocument, version)`) both merged to `develop` while the i18n branch
   was mid-flight, producing real `git merge origin/develop` conflicts in both files — not
   trivial log-append conflicts, and not the same-line-lint-sweep case the sibling doc above
   covers (these siblings were never dispatched together, never knew about each other, and
   share no common origin).
3. The correct resolution is neither "keep HEAD" (loses the sibling's real new feature) nor
   "keep origin/develop" (reintroduces hardcoded English strings into a task whose entire point
   is eliminating them) — it's a **superset merge with translation**: keep the sibling's new
   behavior in full, and translate every new user-facing string IT introduced through the same
   i18n catalog and key-naming convention the rest of the branch already established, adding
   new catalog keys where the sibling's feature has no existing coverage.
4. This differs from the plain "superset merge" pattern in the sibling doc
   ([[review-i18n-sibling-tasks-same-line-collision-repeat-conflict-869efjup5]]): there, both
   sides' edits are already finished, semantically independent changes to the same line
   (structural fix + literal-argument rename) that combine by simple juxtaposition. Here, one
   side (the sibling feature merge) is i18n-**unaware** — its raw English strings need NEW work
   (catalog key additions in both language files, `t()` wiring) to reach parity with the rest of
   the i18n branch, not just careful juxtaposition of two already-complete edits.

## Key Concepts

- **Surface-area-driven conflict odds**: an exhaustive/sweeping task's conflict risk with
  concurrent unrelated work scales with how much of the codebase it touches, not with topical
  relatedness to what's landing concurrently — worth expecting for any task shaped like "convert
  every X" (i18n, a design-system/theming pass, an accessibility sweep, a logging-format
  standardization).
- **I18n-unaware sibling**: a concurrently-merged feature PR that has no idea an i18n rollout is
  in flight and ships plain hardcoded strings exactly as the app looked before the i18n task
  started — from the i18n branch's perspective, every such sibling merge is a small amount of
  new, not-yet-covered debt to close during the next conflict-resolution pass, not a one-time
  problem solved at branch-creation time.

## Architecture / Mechanism

`git merge origin/<base>` surfaces the conflict at the exact lines both sides touched (e.g. the
sibling PR's new `DropdownMenuItem` block landing at the same position the i18n branch's earlier
commit had already converted the file's OTHER items around). Resolving requires: (1) keep the
sibling's new JSX structure and behavior intact, (2) wrap every literal string it introduced in
`t('<namespace>.<newKey>')`, reusing an EXISTING catalog key when the exact same English string
already exists elsewhere in the catalog (checked via `grep` before inventing a duplicate), (3)
add the new key(s) to BOTH language catalogs with a real translation (not a copy of the English
value) following the existing namespace/naming convention in that file, (4) also check the
sibling's own non-JSX user-facing strings (a `confirm()`/`prompt()` dialog body is just as
user-facing as JSX text and just as easy to miss in a conflict-resolution pass focused on the
JSX diff).

## Implications for Jengo

- On any exhaustive-conversion task, treat every `git merge origin/<base>` mid-task as an
  expected, recurring event, not a one-off step done once before opening the PR — re-merge
  immediately before finalizing (`gh pr ready`), not just once at branch creation, since hours
  of real implementation work can span several sibling merges landing underneath it.
- When resolving, don't stop at making the merge compile/build clean — a sibling's confirm()/
  prompt() dialog text, or a `.toLocaleString()`/`.toLocaleDateString()` call with no locale
  argument, is exactly as much "hardcoded English UI text" as a JSX literal and is easy to miss
  when eyeballing only the JSX portion of a 3-way diff.
- Before inventing a new catalog key for a string the sibling merge introduced, grep the
  existing catalog for the identical English value first — a sibling feature restoring
  previously-removed UI (as here, `AppSidebar`'s board-context menu had a "Delete board" action
  that already existed as `boardView.deleteBoard` in a different component) may already have
  translation coverage under a different namespace, worth reusing over duplicating.

## Connections to Existing Knowledge

- Sibling to, and explicitly distinguished from,
  [[review-i18n-sibling-tasks-same-line-collision-repeat-conflict-869efjup5]] (same-line
  collision from a *dispatched-together* lint-sweep batch, both sides already i18n-aware) and
  [[merge-conflict-classification-redundant-parallel-implementation]] (superset merge of two
  already-complete, semantically-independent edits).
- See [[worktree-pending-diff-prior-session]] and
  [[live-concurrent-worktree-detection-via-repeated-diff-growth]] for the companion finding from
  the same session (resuming a stalled-but-pushed WIP worktree, confirming it was genuinely idle
  rather than a live concurrent session) and the sibling update in
  `msys-env-var-path-conversion-and-shared-host-file-lock-workarounds.md` (verifying a locked
  dev-server PID belongs to the SAME worktree before killing it).

## Actionable Takeaways

1. Scope any exhaustive/sweeping conversion task expecting recurring `git merge origin/<base>`
   conflicts throughout its lifetime, not just at PR-open time — re-merge and re-verify
   immediately before `gh pr ready`, every time, regardless of how long ago the branch was
   created.
2. Resolve such conflicts as a superset-plus-translation merge: preserve the sibling's full new
   behavior, then bring its new strings up to the same i18n standard the rest of the branch
   already enforces (existing-key reuse via grep first, new keys in both language files
   otherwise, including non-JSX strings like `confirm()`/`prompt()` bodies).
3. Re-run the full build + test suite after every such merge resolution, not just a syntax
   check — a 3-way conflict resolution across TSX files is exactly the kind of edit likely to
   introduce a subtle logic slip (e.g. accidentally dropping an `isAdmin &&` guard while
   reconciling two versions of the same JSX block).
