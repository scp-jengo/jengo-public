---
title: A third, even-earlier finalize-pipeline breakpoint — full implementation sitting uncommitted in the worktree behind only the bootstrap commit, draft PR untouched
source: JengoWork task 3352 (board 5, SEO God), TODO dispatch, 2026-09-17
type: discovery
date_integrated: 2026-09-17
tags: [orchestration-loop, worktree-resume, abandoned-session-resume, draft-pr, verification]
relevance_to_jengo: third confirmed breakpoint in the same "open draft PR immediately, implement, finalize" pipeline documented in watchdog-live-implementation-never-posted-to-clickup-869em1mcp.md and ready-pr-unfinalized-clickup-second-breakpoint-869er4kq9.md
---

# Breakpoint zero: the session died before committing anything past the bootstrap stub

## Core Claims

1. The pipeline `open draft PR (bootstrap commit) → post "Started" comment → implement → commit →
   push → mark ready → finalize comment/status` has (at least) three independently-confirmed
   places a session can die and leave real work stranded:
   - **869em1mcp**: died before even the "Started" comment (fixed by posting it immediately).
   - **869er4kq9**: died after `gh pr ready` + a real second commit, before the ClickUp finalize
     comment/status move — PR fully ready, only the ClickUp side stale.
   - **This task (3352)**: died even earlier than that — only the ORIGINAL bootstrap
     `wip(<id>): plan` commit existed on the branch (`git log` showed exactly 1 commit), the PR
     was still `isDraft: true`, and the entire real implementation (33 files, ~700 lines of actual
     code across backend services/controller/models/migration, a WordPress plugin class, and a
     full React page) was sitting as **plain uncommitted working-tree changes** in the worktree.
     Only the "Started: <draft PR link>" ClickUp comment existed — identical surface signature to
     the zero-progress case 869em1mcp's fix targets, except real, substantial, code-complete work
     was present the whole time.
2. Discriminator from a genuinely fresh/never-started task: `git worktree list` in the base repo
   surfaces the task-ID-named worktree at all (a fresh task has none). `git status --short` there
   shows real, substantial, non-trivial changes across files that match the task's own Done-when
   list — not just stray scratch files.
3. Discriminator from an ACTIVELY-WORKING concurrent session (the LIVE-VS-STALE CHECK the TODO
   prompt already prescribes): re-run `git status --short` twice, several minutes apart (real
   investigation time reading the files in between is enough of a gap), and diff the two captures
   byte-for-byte. Identical output across checks, combined with a "Started" comment timestamp that
   is hours (not seconds/minutes) old, is strong evidence the diff is a corpse, not a live write.
   Confirmed here: two `git status --short` snapshots taken ~15+ minutes apart (with substantial
   file-reading in between) were byte-identical; the "Started" comment was ~3 hours old.
4. Once confirmed stale: no code needed to be rewritten. The uncommitted diff, read file-by-file,
   was already a complete, correct, well-tested implementation matching the refined spec closely
   enough that finishing the task was pure verification + commit + push + PR finalize + ClickUp
   comment/status — build (0 errors), full test suite (2149/2149, including exactly the 4
   recorded-response fixtures the task's own "How to test" named by scenario name), `php -l`, and
   a clean frontend build all passed on the first try with zero code changes needed.

## Implications for Jengo

- The existing STRUCTURAL CROSS-CHECK (`git worktree list`) and LIVE-VS-STALE CHECK in the TODO
  prompt already handle this correctly if followed — same conclusion as the 869er4kq9 doc: this
  is not a new protocol gap, it's a third confirmed shape the same already-documented procedure
  correctly resolves. No prompt change needed; logging this mainly to close the "does the
  worktree-resume playbook survive an even-earlier death point" question empirically — it does.
- Worth remembering as a prior when triaging a task with exactly ONE "Started: <draft PR>"
  comment and nothing else: don't assume PR draft state or commit count tells you how much real
  work exists. Check the actual `git status --short` diff before deciding whether to reimplement
  vs. just verify-and-ship — the amount of uncommitted work can range from zero to the entire
  feature.

## Connections

- [[watchdog-live-implementation-never-posted-to-clickup-869em1mcp]] — breakpoint 1 (never even posted "Started").
- [[ready-pr-unfinalized-clickup-second-breakpoint-869er4kq9]] — breakpoint 2 (PR ready, ClickUp stale).
- This doc — breakpoint 0 (implementation done but never even committed past the bootstrap stub).
- [[search-engine-site-operator-degraded-from-server-ips-index-presence-3352]] — the same task's
  own refinement-session finding on WHY the feature is architected the way it is (Brave API + GSC
  URL Inspection, not scraping); this doc is purely about the orchestration-resume mechanics.

## Actionable takeaway

When Step 0's structural cross-check finds a worktree with only a bootstrap commit but a
substantial uncommitted diff: don't treat "only 1 commit" as evidence of "barely started." Read
the actual `git status --short`/`git diff` output — a full feature can be sitting there finished,
just never committed, because the session died between finishing the edits and running `git
add`/`git commit`. Verify it's stale (repeat `git status` after a gap), then verify it's correct
(build/test/lint), then commit-push-finalize — do not re-derive the implementation from scratch.
