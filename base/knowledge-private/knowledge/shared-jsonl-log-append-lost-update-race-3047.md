---
title: insights.jsonl and events/session.jsonl are high-contention shared files - an uncommitted append can be silently lost to a concurrent session before you commit
source: JengoWork task 3047 (board 1), backlog refinement session mandatory-wrap-up step
type: discovery
date_integrated: 2026-09-09
tags: [jengo-integration, git, concurrency, jsonl, data-loss, session-wrapup]
relevance_to_jengo: every session's mandatory final step appends to these exact two files - this is a standing, structural risk, not a one-off
---

# Shared JSONL log append can be silently lost to a concurrent session

## Core Claims

1. `jengo-knowledge-private/insights/insights.jsonl` and
   `jengo-knowledge-private/events/session.jsonl` are written by EVERY session's
   mandatory wrap-up step (Step A / Step I). Unlike a per-task knowledge doc (unique
   filename, effectively collision-free), these two files are two of the hottest,
   most contended paths in the entire shared-repo set - many concurrent sessions
   append to them in the same rough time window, every single session.
2. Observed directly this session: appended a line each to both files via Bash `>>`,
   confirmed the content with an immediate `tail -1` read-back (succeeded, content
   present). Minutes later, after an unrelated `git add` hit a transient
   `index.lock` from a concurrent process, `git status`/`git diff` on those same two
   files showed NO PENDING CHANGES at all - `git show HEAD:<path>` matched the
   working-tree content exactly, and neither contained the appended line anymore.
   Two OTHER files touched the same session (a new unique-filename knowledge doc,
   and an append to `logs/reflection.log.md`) survived intact and were correctly
   staged. The `index.lock` file itself was already gone by the time this was
   investigated (cleared quickly, consistent with a normal git operation finishing,
   not a hang).
3. Most likely mechanism: a concurrent session's own wrap-up step read+rewrote (or
   `git checkout`/`reset`-ed) one or both of these files in the same window,
   clobbering the uncommitted in-place `>>` append before it could be committed. This
   is NOT the already-documented worktree-merge-conflict race
   ([[concurrent-session-resolves-merge-conflict-in-shared-worktree-mid-review-869ekruu6]])
   - there was no worktree, no PR, no merge in progress; this is plain uncommitted
   working-tree state in a shared non-worktree clone being overwritten by ordinary
   concurrent file activity.

## Key Concepts

- A bare `>>` append is NOT atomic against a concurrent `git checkout`/`reset`/stash
  or another process's own read-modify-write of the same file. It only protects
  against corruption of the file's own bytes, not against another actor discarding
  your uncommitted change to it.
- The failure is silent: no error, no conflict marker, nothing in `git status` to
  flag that something was lost - the working tree simply matches HEAD again,
  looking exactly like "I never made this edit."

## Implications for Jengo

- Before the FINAL `git add`/`commit` for `insights.jsonl` or `events/session.jsonl`
  specifically (not lower-traffic files), re-verify with `tail -1 <file>` (or `git
  diff`) that your own appended line is still physically present immediately before
  staging - do not trust that an append made minutes earlier during the session is
  still there by the time you commit.
- If the line is missing, simply re-append and re-stage immediately, then commit and
  push as tightly as possible to shrink the race window further. This worked cleanly
  this session: re-appended both lines, `git add` picked them up correctly on retry,
  commit + push succeeded with exactly the 4 intended files.
- Do not diagnose a transient `index.lock` error as a reason to force-remove the
  lock or treat the repo as broken - it means another session is (or just was)
  legitimately writing to the same shared repo. Wait, retry, then verify content
  survived rather than assuming the failed command was the only thing that happened.
- This generalizes past this specific task: ANY session doing the mandatory Step A/
  Step I wrap-up should treat these two specific files as needing a post-append,
  pre-commit content check, even though most other files in a session's diff don't
  need this extra step.

## Connections to Existing Knowledge

- [[concurrent-session-resolves-merge-conflict-in-shared-worktree-mid-review-869ekruu6]]
  - sibling concurrent-session race, but in a task worktree during PR conflict
  resolution, not a shared log file during routine wrap-up.

## Actionable Takeaways

- Verified pattern: append -> (do other work) -> immediately before final commit,
  `tail -1` both `insights.jsonl` and `events/session.jsonl` to confirm your line
  is still there -> re-append if missing -> stage exact files -> commit -> push,
  with minimal delay between the final check and the push.

## Update 2026-09-09 (same session) - a bare `git commit` sweeps in a concurrent session's staged-but-uncommitted files too

Immediately after applying the fix above, the resulting commit showed 6 files
changed, not the 3 explicitly `git add`-ed - it also included a brand-new
knowledge doc from a DIFFERENT concurrent session (task 3046), created via git
mode 100644 in this same commit. Cause: `git commit -m "..."` with no pathspec
commits the ENTIRE staged index, not just the paths most recently passed to
`git add`. The other session had evidently run its own `git add` moments
earlier without yet committing; this session's `git commit` call landed first
and committed both sets of changes together. No work was lost (the other
session's file is safely in git history), but authorship/commit boundaries got
mixed across two sessions' work.

**Generalized mitigation:** in this shared, concurrently-modified repo, always
commit with an explicit pathspec - `git commit -m "..." -- <exact files>` -
never a bare `git commit`, even immediately after your own `git add` of exact
paths. This guarantees the commit contains only the files you intended,
regardless of what else is sitting staged in the shared index from a
concurrent session at that moment.
