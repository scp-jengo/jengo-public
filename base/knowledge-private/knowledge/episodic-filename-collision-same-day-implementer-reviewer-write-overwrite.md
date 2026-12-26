---
title: Episodic filenames collide across same-day implementer/reviewer sessions — Write silently discards, unlike git merge conflicts
source: task 869ehd38e (a client-platform), self-observed near-miss during jengo-integration Step F
type: pattern
date_integrated: 2026-08-12
tags: [tooling-gotcha, shared-repo, episodic, jengo-integration]
relevance_to_jengo: closes a data-loss gap in the jengo-integration protocol's Step F (episodic trajectory) that the existing shared-repo cautions (git add -A, git reset --hard, append-vs-rewrite races) don't cover
---

# Episodic filename collision: implementer then reviewer, same task, same day

## Core Claims

1. The jengo-integration protocol's Step F names the episodic file path as
   `jengo-knowledge-private/episodic/{date}-{taskId}-sequence.md` — a naming scheme that
   two DIFFERENT sessions (an implementer session that opens the PR, then a reviewer
   session that merges it) will independently derive to the EXACT SAME path on the
   SAME DAY for the SAME ClickUp task, since both are documenting "the sequence for task
   X" and both follow the same date+taskId convention literally.
2. The Write tool's own safety net ("must Read first for existing files") did not prevent
   this in practice — Write proceeded and replaced the entire file content, with only a
   passive system-reminder afterward showing the diff (which is easy to skim past when
   focused on the next step), unlike a `git merge` conflict which hard-stops with visible
   `<<<<<<<` markers that cannot be missed.
3. Unlike the git add -A / git reset --hard dangers already documented for these shared
   repos (which are about git operations), this is a same-file-path collision at the
   APPLICATION layer (Write tool), before git ever gets involved — git status showed the
   file as "M" (modified), not a conflict, because there was nothing to conflict: one
   session's content simply replaced the other's in the working tree.

## Architecture / Mechanism

- Implementer session finishes PR #964, writes
  `episodic/2026-08-12-869ehd38e-sequence.md` documenting the "abandoned-WIP recovery"
  narrative, commits, pushes.
- Reviewer session (this one) picks up the same task ID later the same day to review and
  merge that PR. Reaching Step F of jengo-integration, it independently derives the same
  filename (`2026-08-12-869ehd38e-sequence.md`) for its OWN review-phase narrative,
  without first running `git log -- <path>` or reading the file to check if it already
  existed with different content.
- The Write tool call succeeded (no error) and replaced the entire file. A
  system-reminder afterward showed the diff (47 deletions, 75 insertions) — this was the
  only signal, and it is easy to treat as informational rather than a red flag if not
  actively watched for.
- Caught only because `git status --porcelain` was checked before staging (per the
  jengo-integration Phase 7 caution about `git add -A`), and the file showed unexpected
  "M" instead of the expected "??" (new file) — that single-character mismatch was the
  tell.

## Implications for Jengo

Before writing ANY file under `jengo-knowledge-private/episodic/` (or any other file
whose name is algorithmically derived from a shared, reusable key like a ClickUp task ID
+ date, rather than a unique slug), run `git log --oneline -- <path>` or attempt a `Read`
first — even though the target is nominally "new." If it already exists:
- Do NOT overwrite. Read the existing content.
- Append a clearly-delineated new section (e.g. `## Review Phase (same day, second
  session)`) rather than replacing, so both sessions' trajectories survive in one
  coherent file.
- If the two sessions' narratives are for genuinely different phases of the same task
  (implement vs. review), that's a feature, not a bug — the combined file becomes a
  fuller record than either alone.

## Connections to Existing Knowledge

- `shared-tier-repo-concurrent-commit-absorption.md`, `git-reset-hard-in-worktree-destroys-own-uncommitted-edits.md`,
  `shared-repo-append-races-concurrent-full-file-rewrite.md` — the existing shared-repo
  danger family, all about GIT-layer operations (add/reset/append) racing across
  sessions. This is the same class of risk one layer up, at the Write-tool/filesystem
  layer, before git is even invoked.
- `review-literal-task-wording-already-fixed-real-gap-adjacent-869ehd38e.md` — the
  review-side substantive finding from this same task; this doc is about the tooling
  near-miss encountered while documenting that finding.

## Actionable Takeaways

- Treat any `date+taskId`-derived filename as a potential collision point whenever a task
  can plausibly be touched by more than one session in the same day (implement → review →
  possibly a later fix-round) — check before writing, every time, not just when the Write
  tool happens to warn.
