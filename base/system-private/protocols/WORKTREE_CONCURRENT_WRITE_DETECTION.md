# Protocol: Worktree Concurrent-Write Detection

**Created:** 2026-07-03, from ClickUp task 869dzj5ym orchestration session.
**Purpose:** Prevent an orchestration session from editing a worktree that another live process is actively writing to right now.

## Why this exists

Worktrees are allocated at a path keyed only by task ID (e.g. `C:/projects/<repo>-<taskId>`). Nothing in the path encodes a session ID, PID, or lock. If the orchestrator dispatches a second run for a task while a first run is still in-flight (re-queue racing an in-flight run, a retry after a perceived timeout that hadn't actually failed), both processes open the identical directory. Neither the ClickUp-comment duplicate-PR check nor the open-PR search catches this, because it happens *before* either process has reached PR stage.

## When to activate

The moment you open a pre-allocated worktree (found via `git worktree list`, or handed to you directly) and `git status` shows **uncommitted changes you did not make** — modified files, untracked files, or a dirty index on a branch you haven't touched yet this session.

Do not assume this is leftover from a dead/abandoned prior session. Verify liveness first.

## Step 0 — check for the deterministic path BEFORE touching the base repo at all

Worktree paths are keyed only by task ID (`C:/projects/<repo>-<taskId>`). Every step below assumes you already opened or created a worktree. In practice a session can skip straight to reading/editing files in the **base repo** without ever checking whether that path already exists — confirmed 2026-07-11, task 869e39b68: the collision was only discovered when a later `git worktree add ../a client-platform-<taskId> -b <branch> origin/develop` failed with `fatal: '...' already exists`, by which point the fix had already been written directly in the base repo and had to be `git stash push -u`'d out before moving into the pre-existing worktree.

Before opening any file for editing on a TODO-flow ClickUp task:
1. `git worktree list | grep <taskId>` (or just attempt the deterministic-path `git worktree add`, and treat "already exists" as a signal to investigate, not an error to route around).
2. If it exists, go straight to the liveness check below — do **not** start editing the base repo while you figure out what to do with the pre-existing worktree.

## Steps

1. **First snapshot:** `git status --short`. Note the file list. Pick 1-2 modified files and record their mtimes: `ls -la --time-style=full-iso <file1> <file2>`. **Do not hash full `git diff` content for this comparison** — on a Windows host with `autocrlf`, `git diff`'s rendered output can flicker between identical calls (a "LF will be replaced by CRLF" warning is the tell) even with zero real edits in between, producing a false-positive "still volatile" read. `git status --short`/`--porcelain` (paths + status letters, no content) doesn't have this problem — confirmed 2026-07-10, task 869e33xgf.
2. **Wait 40-90 seconds** (a single `sleep`, not a polling loop).
3. **Second snapshot:** repeat `git status --short` and the mtime check.
4. **Compare:**
   - File list grew, OR mtimes on already-modified files moved forward → **live**. Another process is actively writing. Go to step 5.
   - File list and mtimes unchanged → likely stable. Do one more wait+check cycle (another 40-90s) before concluding stable, since a process may be mid-thought between tool calls.
5. **If live, classify the diff before deciding how to respond — same-task vs. topically-unrelated:**
   - **Same-task** (the diff plausibly implements this task's own acceptance criteria, e.g. touches the files/entities the task describes): back off. Do not edit, do not commit, do not create a second worktree/branch for the same task ID as a workaround (that guarantees a duplicate-PR collision later). Repeat the wait-and-check cycle (this has taken up to ~4 minutes cumulative in observed cases) until two consecutive checks show no change, then go to step 6.
   - **Topically unrelated** (the diff touches files/features with no connection to this task's description — observed 2026-07-04, task 869dzxfq0: a category-parent-sync task's worktree held an in-flight ownership-proposal diff and even showed this session's own edit silently reverted): waiting has no defined endpoint, since finishing the other work is not this task's success condition. Do not wait it out. Leave the contested path completely untouched (no further reads/writes/commits there — you cannot safely tell which of your own edits will survive). First confirm no PR/remote branch already exists for your task (`gh pr list --search <taskId>`, `git ls-remote origin refs/heads/<branch>`) so you know nothing of yours is lost by abandoning the path. Then allocate a **fresh worktree at a different path with a distinct branch name** (do not reuse the contested branch name) off `origin/<base-branch>`, and proceed with your own task there. This is the one case where creating a second worktree/branch for the same task ID is correct — the contested path was never actually a prior attempt at *this* task, so there's no real duplicate to collide with once yours reaches PR stage. Log the abandoned path in `worktrees.pool.md` with a one-line note explaining why it was bypassed, so a future session doesn't waste time reconciling two branches that both claim the same task ID.
6. **Once stable (same-task case only):** treat the existing diff as real prior work to review and complete, not to redo blindly:
   - Diff every changed file against the target branch (`develop`) to understand what was actually done.
   - Look for genuine bugs, not just gaps — a concurrently-written diff can look complete and still contain a real defect (see `ef-inmemory-relational-transaction-rejected.md` for a case where the other process's code built clean but broke every test that exercised it).
   - Fill in what's actually missing (tests, wiring, etc.) rather than reimplementing from scratch.
7. **Never** create a second worktree or branch for the same task ID to sidestep a **same-task** collision. If two branches for one task both reach PR stage, that's a worse outcome than waiting a few extra minutes. (This restriction does not apply to the topically-unrelated case in step 5 — see there for why.)
8. **A thorough verification pass does not freeze the race.** Confirmed 2026-07-11, task 869e39b68: this session diffed the existing worktree's changes against `develop`, read every file, and ran a full `dotnet build` + two test-project suites (607 tests) before staging anything — a much deeper check than the mtime-diff wait in steps 1-4. The concurrent session still finished, committed, pushed, opened its PR, and updated ClickUp entirely within the gap between this session's last test run and its own next `git add` call. Re-run `git status`/`git log --oneline -3` and `gh pr list --search <taskId>` immediately before your own `git add`/`git commit`/PR-create, no matter how much correctness review already happened — the git-mutating step itself is still inside the race window.

## Refinement: use the Monitor tool instead of a manual sleep-and-recheck loop (2026-07-15, task 869e4z13u)

Step 2 says "a single sleep, not a polling loop" to avoid burning a blocking tool call on a busy-wait. In a
harness with a `Monitor` tool (background task, streams one event per check back into the conversation), that
tradeoff no longer applies: launch a `Monitor` running a poll loop that hashes `git status --porcelain` each
interval (not `git diff` content — see the CRLF-flicker false-positive note in step 1) and also checks
`gh pr list --search <taskId>` each pass, emitting a terminal `SETTLED`/`PR_OPENED` line once either condition
holds for 2-3 consecutive checks. This runs the same 40-90s-per-check cadence the manual technique uses, but
frees the agent to do other prep (re-read task context, draft the eventual ClickUp comment) in the gaps instead
of occupying a blocking sleep, and it merges the liveness probe with the PR-appearance probe into one signal
instead of requiring a second manual `gh pr list` after declaring stability. See the 2026-07-15 update in
`concurrent-agent-same-worktree-deterministic-path-race.md` for the full script and outcome.

## Known nuance: don't judge correctness from a single mid-flight read

Confirmed 2026-07-12, task 869e373da (round 4 of an already-3-rounds-shipped task — the collision recurs on
later rounds too, not just first implementations). A first snapshot of the live diff showed a plausible but
actually-wrong fix (`margin-top: 0` with reasoning that didn't hold, since the element it was meant to clear
was `position: fixed` and unaffected by the hero's own margin either way); a second snapshot ~10 minutes
later showed the diff had evolved to the genuinely correct fix. The stabilization wait in steps 2-4 exists to
detect liveness, but it also gates *correctness judgment* — do not decide "this is prior work to complete/ship"
from a read that hasn't been confirmed stable across two consecutive checks. See the 2026-07-12 update in
`concurrent-agent-same-worktree-deterministic-path-race.md` for the full case, including a second finding
that a prior round's saved repro harness can itself have a DOM-coverage gap that hides the exact bug under
investigation — re-validate reused repro harnesses cover every element the new symptom could involve.

## Known nuance: a transient "regression" with no new commits can be the writer's own revert-check, not a race (2026-07-18, task 869e6bj4y)

If a file that's already committed and pushed (confirmed by `git log`/`git log origin/<branch>` showing no new
commit since you last checked) appears to have reverted to older/buggy content, don't treat it as a real
regression or a second competing writer before checking two cheap things: (1) is `HEAD` (local and remote)
still the same single commit you already reviewed, and (2) does the PR body mention writing a "revert-checked"
regression test (temporarily restoring the bug to prove the new test fails, then reapplying the fix). If both
hold, you've simply landed a `git status` read inside that verification bracket. `git checkout -- <path>`
restores the known-good committed content — don't re-diagnose or re-implement. See the 2026-07-18 update in
`concurrent-agent-same-worktree-deterministic-path-race.md` for the full case.

## Known related hazard: `git stash` is shared across ALL worktrees, not per-worktree (2026-07-28, task 869ea1d5j)

This protocol covers concurrent *writes to the working tree*. A related but distinct hazard:
`git stash` / `git stash pop` operate on `refs/stash`, which lives in the repo's shared common
`.git` directory — every worktree of the same repo shares ONE stash list. Running `git stash`
in any worktree (even a clean one, even when your own `git stash` reports "No local changes to
save") followed by `git stash pop` can pop a **different, unrelated concurrent session's** WIP
into your working tree, producing conflicts in files you never touched. Confirmed: a no-op
`git stash` + `git stash pop` in a clean `a client-platform-869ea1d5j` worktree popped
`stash@{0}` — a different session's WIP on an unrelated branch — causing conflicts in
WordPress sync files unrelated to the task at hand.

**Rule:** never use `git stash`/`git stash pop` in a repo with multiple active worktrees
(check `git worktree list` first — on this host, almost always true). For a "temporarily set
aside my changes" isolation check, use a throwaway commit (`git reset --soft HEAD~1` to undo)
or a scratch worktree from a target SHA (`git worktree add <path> <sha>`) instead — both are
worktree-scoped, not repo-shared. If a conflicting `git stash pop` happens by accident, note
that a *conflicted* pop does NOT drop the stash entry — `git reset --hard HEAD` (safe when
your own work is already committed) discards the conflict without losing the other session's
stash. A *clean* pop, however, silently drops it — permanently, with no trace of what was lost.

Full writeup: `jengo-knowledge-private/knowledge/git-stash-shared-across-worktrees-pops-unrelated-session-wip.md`

## Connection to existing rules

- Complements the ClickUp Step 0 duplicate-PR protocol (in the per-task orchestration prompt): that protocol covers "does a PR already exist"; this protocol covers the earlier stage, "is a worktree already being written to right now."
- Does not replace `worktree-cleanup.md` (that skill handles stale/orphaned worktree removal, a different problem — this protocol is about *live* worktrees, not abandoned ones).

## Known gap / follow-up candidate

A worktree lock file (task ID + session ID + PID + timestamp, checked and staleness-timed-out on open) at the harness level would remove the need for every session to independently rediscover this mtime-diffing technique. Not implemented as of this writing — flagged as a `jengo-agi`/`AgentCoordinator.cs` worktree-allocation improvement candidate, out of scope for a single ClickUp task to implement unilaterally.

## Source

Knowledge doc: `jengo-knowledge-private/knowledge/concurrent-agent-same-worktree-deterministic-path-race.md`
