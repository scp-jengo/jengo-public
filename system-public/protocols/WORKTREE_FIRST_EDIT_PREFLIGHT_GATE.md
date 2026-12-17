# Protocol: Worktree-First Edit Pre-Flight Gate

**Purpose:** Stop a base-repo edit before it happens, on an implementation task, via a mechanical check instead of a recalled rule.

## Why this exists

The rule "never edit base repos directly, always use worktrees" was violated repeatedly although it was present in context every time. The failure is not a knowledge gap: nothing forces a check at the moment it matters. Investigation (Read/Grep/Bash) correctly happens in the base repo; the violation is always the FIRST Edit/Write call after the fix is understood, because it feels like a continuation of investigation rather than a new phase.

## The gate

Immediately before calling Edit or Write for the first time in an implementation task (not in an active debugging mode where working in the base repo on the current branch is intended):

1. State explicitly which worktree path the edit targets, for example `<projects-root>/<repo>-<taskId>`.
2. Do not just eyeball the path. RUN a command that proves the worktree exists: `git worktree list | grep <taskId>` from inside the base repo, or `git -C <path> rev-parse --is-inside-work-tree`. A path that merely looks like the right shape is not evidence it was ever allocated.
3. If the target is the bare base-repo root (no `-<taskId>` suffix), or the command does not confirm a real worktree, STOP. Do not call Edit/Write. Allocate the worktree (`git worktree add -b <branch> <path> origin/<base-branch>`), then re-target the same edit.

Step 2 must be an executed command, not a mental comparison.

## If the gate is missed and a base-repo edit already landed

1. `git diff <changed files> > <patch path>` to capture the edit first.
2. `git restore <changed files>` in the base repo; confirm `git status --short` is clean.
3. `git worktree add -b <branch> <worktree path> origin/<base-branch>`.
4. Reapply the same edit in the worktree (`git apply --check` first, then `git apply`), or redo the edit with the worktree path as target. Do not re-derive the fix.
5. Continue from inside the worktree.

No work is lost; the cost is the exposure window (an edit briefly sitting in a shared working tree).

**Variant:** if the write landed in a plausible-shaped but never-allocated directory and `git status` there says "not a git repository", nothing is tracked. Back up the new files, remove the stray directory, run `git worktree add` for real, and recreate the files.

## Escalation note

A protocol file nobody re-reads mid-task is functionally passive. Put the gate text directly into the prompt of the dispatched agent, at the seam where the violation recurs, and prefer a tool-level guard (a pre-write check against a live `git worktree list` snapshot) over further wording changes.

## Connection to other rules

- Instantiates the "never edit base repos directly" rule as a mechanical check.
- Complements `WORKTREE_CONCURRENT_WRITE_DETECTION.md` (what to do inside a worktree that is already dirty from another process).
