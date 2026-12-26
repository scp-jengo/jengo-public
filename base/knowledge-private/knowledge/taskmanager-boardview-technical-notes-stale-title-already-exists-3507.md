---
title: TaskManager task 3507's technical notes cited a stale BoardView.tsx with no title heading — the real develop already has one from PR #100
source: JengoWork task 3507 (board 3, "Show a total task count next to the board title")
type: pattern
date_integrated: 2026-09-16
tags: [taskmanager, jengowork, stale-technical-notes, boardview, playwright]
relevance_to_jengo: extends the already-known "Sidebar.tsx is dead code" stale-citation pattern to a second, actively-live file (BoardView.tsx itself) — the risk isn't confined to one known-dead file, any actively-evolving component can drift out from under a task's technical notes
---

# TaskManager: a task's technical notes can go stale even for a file that IS live and IS the correct edit target

## Core Claims

1. Task 3507's technical notes said "`BoardView.tsx` currently renders no title for the board
   at all (only `Sidebar.tsx:117` shows the board name, as a sidebar nav label)" and specced
   adding a brand-new heading. Reading the live `develop` branch's `BoardView.tsx` (not the
   base repo's stale `main` checkout — see the sibling gotcha below), the board view already
   has a full header block (`board-subheader` > `board-title-row` > `h1.board-title`) shipped
   by PR #100's "Jengo Work UX overhaul" weeks earlier. The task's premise ("no title exists")
   was simply wrong by the time it was dispatched.
2. This is a DIFFERENT instance of the same failure class documented in
   [[taskmanager-sidebar-tsx-dead-code-appsidebar-live-3396]] — but that doc is about a file
   that is permanently dead code (`Sidebar.tsx`, superseded by `AppSidebar.tsx`, never deleted).
   `BoardView.tsx` here is NOT dead code — it's the correct, live, actively-imported file, and
   it WAS the right edit target. The staleness was about the file's CONTENT (an old snapshot
   without the title row), not about which file is live. Don't over-generalize "check
   AppSidebar.tsx instead of Sidebar.tsx" as the whole lesson — the deeper lesson is that ANY
   technical-notes citation on this fast-moving repo can describe a version of a file that
   no longer exists, even when the file itself is exactly the one you should be editing.
3. Compounding cause: the base repo's own ambient checkout (`C:/projects/taskmanager`) was on
   `main`, which is far behind `develop` (PR #100 and everything since). A first `Read` against
   the base repo showed a ~360-line `BoardView.tsx` with no title row at all — matching the
   task's stale premise exactly and looking like independent confirmation of it. Only reading
   the actual worktree (checked out from `origin/develop`, per the mandatory `--base develop`
   rule) showed the real, current, ~1300-line file with the title row, filters, view-mode tabs,
   etc. already present. This is the same "stale main vs. develop checkout" trap documented in
   [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]], but here it did
   double damage: it wasted a full Read+Edit attempt against the wrong file content (the Edit
   tool's old_string didn't match the real worktree file at all, forcing a full re-read).

## Implications for Jengo

- Never trust a task's file:line technical notes (or even your own first Read of a
  cited file) as ground truth for a TaskManager frontend change — always confirm you're
  reading the WORKTREE's checkout (based on `origin/develop`), not the base repo's ambient
  checkout, before drafting an Edit's `old_string`.
- A task's technical notes being wrong doesn't mean the task is wrong or that you should stop
  and ask — it just means the concrete edit is smaller than described (add one span next to an
  existing heading, not build a heading from scratch). State the correction plainly in the PR
  body/ClickUp comment so a reviewer isn't confused when the diff looks smaller than the task
  description implies.

## Connections to Existing Knowledge

- [[taskmanager-sidebar-tsx-dead-code-appsidebar-live-3396]] — sibling stale-citation failure,
  but for a permanently-dead file rather than a live one that had simply evolved.
- [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]] — the base-repo
  main-vs-develop checkout trap that compounded this one.
- `taskmanager-local-dev-bypass-auth-playwright-verification.md` — this session added a new
  addendum there (board-creation modal selectors, collapsed-empty-lane gotcha) rather than a
  separate doc, since that file already collects dated Playwright-recipe addendums for this repo.

## Actionable Takeaways

1. On TaskManager/JengoWork frontend tasks, always diff the task's technical-notes file:line
   citations against the REAL worktree checkout before drafting an edit — treat a citation that
   "looks confirmed" by a first Read as provisional until you've verified you Read the worktree,
   not the base repo.
2. A stale "no title/no X exists" premise in a task description is common enough on this
   fast-moving repo to check for by default, not just when something looks obviously off.
