# Protocol: Worktree Concurrent-Write Detection

**Purpose:** Prevent a session from editing a worktree that another live process is actively writing to right now.

## Why this exists

Worktrees are allocated at a path keyed only by task id (for example `<projects-root>/<repo>-<taskId>`). Nothing in the path encodes a session id, PID or lock. If an orchestrator dispatches a second run for a task while a first run is still in flight (re-queue racing a running job, a retry after a perceived timeout), both processes open the same directory. Neither the duplicate-PR check nor the open-PR search catches this, because it happens before any PR exists.

## When to activate

When you open a pre-allocated worktree (found via `git worktree list`, or handed to you) and `git status` shows **uncommitted changes you did not make**. Do not assume they are leftovers of a dead session; verify liveness first.

## Step 0: check for the deterministic path before touching the base repo

Before editing any file for a task, run `git worktree list | grep <taskId>` (or attempt the deterministic-path `git worktree add` and treat "already exists" as a signal to investigate, not an error to route around). If it exists, go straight to the liveness check; do not edit the base repo meanwhile.

## Steps

1. **First snapshot:** `git status --short`. Pick 1-2 modified files and record their mtimes (`ls -la --time-style=full-iso <files>`). Do not hash full `git diff` output: on Windows with `autocrlf` the rendered diff can flicker between identical calls and give false "still volatile" reads.
2. **Wait 40-90 seconds** (one sleep, not a polling loop).
3. **Second snapshot:** repeat the status and mtime check.
4. **Compare.** File list grew or mtimes moved forward: **live**, someone is writing. Unchanged: likely stable; do one more wait-and-check cycle before concluding, since a process may be between tool calls.
5. **If live, classify the diff.**
   - **Same task** (plausibly implements this task's own acceptance criteria): back off. Do not edit, commit, or create a second worktree or branch for the same task id (that guarantees duplicate PRs). Repeat the cycle until two consecutive checks show no change.
   - **Topically unrelated** (files and features with no connection to this task): waiting has no defined endpoint. Leave that path untouched and work from a different, fresh worktree on a distinct branch name.
6. **Once stable (same-task case):** treat the diff as prior work to review and complete. Diff every changed file against the target branch, look for genuine defects (a concurrently written diff can look complete and still break tests), and fill what is missing rather than reimplementing.
7. **Never** create a second worktree or branch for the same task to sidestep a same-task collision.
8. **A thorough verification pass does not freeze the race.** The other session can finish, push and open its PR during your own build and test run. Re-check for new commits and PRs right before staging anything.

## Refinement: use a background monitor instead of a manual sleep loop

If your harness has a background monitor tool, run a poll loop that hashes `git status --porcelain` each interval (not diff content) and also checks `gh pr list --search <taskId>`, emitting a terminal line once either condition holds for 2-3 consecutive checks. This frees you to do other preparation in the gaps and merges the liveness probe with the PR-appearance probe.

## Known nuances

- **Do not judge correctness from a single mid-flight read.** A first snapshot can show a plausible but wrong fix that later evolves into the right one. Decide "this is prior work to complete" only after two consecutive stable checks. Reused repro harnesses can also have coverage gaps; re-validate them against the new symptom.
- **A transient "regression" with no new commits can be the writer's own revert check.** If a committed and pushed file appears reverted while `HEAD` (local and remote) is the same commit you already reviewed, and the PR mentions a revert-checked regression test (temporarily restoring the bug to prove the test fails), you probably read `git status` inside that bracket. Restore with `git checkout -- <path>` instead of re-diagnosing.
- **`git stash` is shared across ALL worktrees of a repo.** `refs/stash` lives in the common `.git` directory. A `git stash` followed by `git stash pop` in any worktree, even a clean one, can pop another session's unrelated work in progress into yours. Never use stash in a repo with multiple active worktrees. For a "set my changes aside" check, use a throwaway commit (undo with `git reset --soft HEAD~1`) or a scratch worktree from a SHA. A conflicted pop does not drop the stash entry; a clean pop silently does.

## Connection to other rules

- Complements the duplicate-PR check (does a PR exist) by covering the earlier stage (is a worktree being written to right now).
- Does not replace worktree cleanup (stale or orphaned worktrees); this protocol is about live ones.

## Known gap

A worktree lock file (task id, session id, PID, timestamp, with staleness timeout) at the harness level would remove the need for every session to rediscover this technique.
