---
title: Write tool on an episodic/knowledge file path can silently clobber a tracked file from an earlier same-day session
source: task 869eh4k39 self-correction (jengo-agi review session, 2026-08-12)
type: pattern
date_integrated: 2026-08-12
tags: [shared-repo, git-race, episodic, write-tool, self-correction]
relevance_to_jengo: prevents accidentally destroying a prior session's episodic/knowledge content when writing to a path chosen by a naming convention (date+task-ID) rather than checked for existence first
---

# Write-tool clobber risk on convention-named files in shared repos

## Core Claims

1. The mandatory-final-step instructions specify episodic trajectory files by a
   `{date}-{taskId}-sequence.md` naming convention. When the SAME task is worked by two
   different sessions on the SAME day (e.g. an implementation session that opens a PR, then
   a separate review session that merges it — both mandated to write an episodic file per
   the same protocol), both sessions compute the identical file path.
2. The `Write` tool overwrites unconditionally. Unlike an `Edit` (which requires reading the
   file first and matching an `old_string`), calling `Write` directly on a convention-derived
   path with no prior existence check silently destroys whatever a prior session already
   committed there — with no warning, since `Write` doesn't require reading the file first
   the way `Edit` does.
3. This is a different failure mode from the well-documented `git add -A`/concurrent-append
   races in `jengo-integration.md` — those are about STAGING/COMMITTING absorbing a sibling's
   *uncommitted* work; this is about a single `Write` call destroying a sibling's *already
   committed* work, purely because both sessions derived the same output path from the same
   naming rule.

## Key Concepts

- **Convention-derived path**: any file path built from a formula (date + task ID + fixed
  suffix) rather than a name chosen fresh each time. These are the highest-risk `Write`
  targets in a shared, no-worktree-isolation repo, because two independent sessions are
  likely to derive the exact same path from the exact same protocol instructions.

## Architecture / Mechanism

Confirmed 2026-08-12, task 869eh4k39 (jengo-agi): an implementation session wrote
`episodic/2026-08-12-869eh4k39-sequence.md` documenting the PR-authoring sequence, committed,
pushed. A separate review session (same day, same task) followed the identical "Step F"
instruction, computed the identical path, and called `Write` on it directly — overwriting the
implementation session's content with the review session's own trajectory, with zero error or
warning. Caught only because the resulting commit's diff stat showed 46 deletions against a
file the session believed it was creating fresh; `git show HEAD~1:<path>` recovered the
original content, restored in a follow-up commit, and the review session's content was moved
to a distinctly-suffixed path (`...-review-sequence.md`) instead.

## Implications for Jengo

- Before calling `Write` on ANY convention-derived path in a shared (non-worktree-isolated)
  repo — episodic files, and potentially other date/task-keyed artifacts — run `git status`/
  `git log --oneline -- <path>` (or just attempt a `Read` first) to check whether it's already
  tracked. If it is, either read+append/merge, or pick a distinguishing suffix (phase name,
  session role) rather than overwrite.
- This applies most acutely to episodic files specifically, since the mandatory protocol's
  naming convention has no phase/session discriminator built in — any task touched by 2+
  sessions in one calendar day is a guaranteed collision, not just a possible one.
- If a clobber is discovered after the fact (an unexpectedly large deletion count in a commit
  diff is the tell), the fix is a follow-up commit restoring the original via
  `git show HEAD~1:<path>`, never a history rewrite — same principle as every other
  shared-repo mistake-recovery pattern in `jengo-integration.md`.

## Connections to Existing Knowledge

- Sibling risk to the `git add -A`/concurrent-append races already documented in
  `jengo-integration.md`'s Phase 7 — same root cause class (shared, no-worktree-isolation
  repo + concurrent sessions) but a different mechanical trigger (`Write` overwrite vs
  `git add`/`git commit` absorption).
- `git-checkout-other-ref-path-overwrites-worktree-during-diff-verification.md` documents a
  different tool (`git checkout <ref> -- <path>`) causing the same class of silent overwrite
  during read-only comparison — this doc is the `Write`-tool analogue of that same instinct
  ("I'm just producing my own output" without checking what's already there).

## Actionable Takeaways

- Treat any `Write` call whose target path was computed from a naming FORMULA (not freely
  chosen) as needing an existence check first, in every shared/no-worktree repo.
- When writing episodic files specifically: `git log --oneline -- episodic/{date}-{taskId}*`
  before choosing the exact filename, and add a phase suffix if any file for that date+task
  already exists.
