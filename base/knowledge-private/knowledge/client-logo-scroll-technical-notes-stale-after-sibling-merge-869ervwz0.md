---
title: A task's "Technical notes" can go stale between authoring and dispatch when a sibling task merges a PR touching the exact same mechanism
source: task 869ervwz0 (a client Insights, "Homepage logo click doesn't scroll to top when already on the homepage"), implementation session
type: pattern
date_integrated: 2026-08-31
tags: [a client-platform, react-router, soft-nav, verification, refinement-drift, worktree-fanout]
relevance_to_jengo: a fix suggestion citing a specific function/behavior can reference code a sibling task already deleted days earlier — always diff the cited mechanism against current develop before implementing the literal suggestion
---

# Technical notes describing a mechanism a sibling PR already replaced

## Core Claims

1. Task 869ervwz0's own "Technical notes" (written when the task was refined) diagnosed the bug
   correctly in spirit (same-page logo click gets soft-navigated but `RouteContentSync`'s effect
   never re-fires) but cited a specific mechanism — `pageSwap.ts`'s `isHomePath()` helper and
   `PublicRouter.tsx`'s full-`window.location.reload()` carve-out for homepage navigation — that
   no longer existed on `develop` by the time this session ran. `git worktree list` on the base
   repo surfaced an existing worktree `a client-platform-869er8qk0` (different ClickUp task,
   branch `fix/869er8qk0-logo-soft-nav-home`) whose merged PR #1231 (2026-08-29, two days before
   this session) had deliberately DELETED `isHomePath()` and the reload carve-out entirely,
   making the homepage a normal soft-nav "owned page" destination like every other route.
2. This is distinct from `a client-homepage-i18n-technical-notes-pointed-at-dead-code-869ekr5qt.md`
   (a citation pointing at code that was ALREADY dead/unreachable at write-time, a refinement
   research error) — here the cited code was correct and live when the technical notes were
   written; a SIBLING task's PR then deleted it before this task was dispatched. The underlying
   bug symptom this task describes (same-page logo click doesn't scroll) still exists on current
   `develop`, but for a subtly different reason post-#1231: the OLD reload carve-out used to make
   cross-page→home a hard reload (which incidentally reset scroll); the NEW code makes
   cross-page→home also go through soft-nav (and correctly scrolls via `syncChromeAfterSwap`),
   but same-page→home still falls through the same `[pathname, search]`-keyed effect gap as
   before — same visible bug, different current-state mechanism.
3. Blindly implementing the technical notes' literal suggestion ("skip interception for a
   same-path click, or explicitly scroll to top when the destination path equals the current
   path") was still directionally correct — but referencing `isHomePath()` in the fix would not
   have compiled (function deleted). The correct move was to read the CURRENT state of both
   `PublicRouter.tsx` and `pageSwap.ts` on `origin/develop` first, confirm the described mechanism
   still exists, and only then write the fix against what is actually there today.
4. This was caught during the STRUCTURAL CROSS-CHECK (`git worktree list`) step of Step 0 — not
   because the worktree matched this task's own ID, but because its branch name ("logo-soft-nav-
   home") was topically adjacent enough to warrant inspecting its diff before starting. A
   same-topic sibling worktree/PR is worth reading in full even when it's for a different task ID
   and already merged: it can silently rewrite the exact code path the current task is about to
   touch.

## Implications for Jengo

- Before implementing a task's own "Technical notes" fix suggestion verbatim, re-verify the cited
  function/behavior against `origin/develop` HEAD, not just the task's prose. A technical note is
  a snapshot at refinement time; `git log --oneline -- <cited file>` since that date (or simply
  reading the current file) catches drift a pure git-blame-style trust would miss.
- When Step 0's `git worktree list` surfaces a topically-adjacent sibling (same file area, similar
  branch name) under a DIFFERENT task ID, read its diff even if it's for an unrelated ticket and
  already merged — it may have changed the exact mechanism the current task's own notes assume is
  still there.
- The fix itself stayed small once re-diagnosed against current code: add a same-path+search check
  in `GlobalLinkInterceptor`'s `onClick` (`PublicRouter.tsx`) that calls `window.scrollTo(0, 0)`
  directly instead of routing through `go()`/`navigate()`, leaving the (already-correct,
  now-soft-nav) cross-page→home path untouched.

## Connections to Existing Knowledge

- `a client-homepage-i18n-technical-notes-pointed-at-dead-code-869ekr5qt.md` — sibling failure mode:
  there the citation was wrong from the start (dead at write-time); here it was right at write-time
  and made stale by an intervening sibling merge.
- `multi-repo-task-requires-filesystem-wide-worktree-fanout.md` — same underlying discipline (don't
  trust a single task's own scope in isolation; check what sibling work already changed) applied
  here within a single repo instead of across repos.

## Actionable Takeaways

- For any a client Insights `react-frontend/src/router/` task: `isHomePath()` and the homepage
  full-reload carve-out no longer exist as of PR #1231 (2026-08-29) — the homepage is now a normal
  `OWNED_PAGE_READERS` soft-nav destination (`bi-home-data` → `HomePage.tsx`). Any future technical
  note citing `isHomePath` is itself now stale.
