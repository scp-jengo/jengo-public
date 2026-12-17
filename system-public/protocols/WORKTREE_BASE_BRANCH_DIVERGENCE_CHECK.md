# Protocol: Worktree Base-Branch Divergence Pre-Flight Check

**Purpose:** Catch a diverged (not just stale) local base branch BEFORE creating a worktree from it, instead of discovering dozens of unrelated conflicting files at the pre-PR "merge develop into branch" step.

## Why this exists

On a busy multi-agent machine, many sessions merge PRs directly to `origin/<base-branch>`. Nothing runs `git fetch` or `git pull` in the shared base repo between sessions. Its local `develop` (or `main`) can silently fall behind or, worse, **diverge**: local accumulates commits that origin never received (for example an interrupted push of a chore or version-bump commit). A worktree created from the bare branch name then inherits the divergence. It shows zero symptoms (clean checkout, green build, green tests) until the merge step produces 20-40+ conflicts in files your task never touched.

## When to activate

**Every time**, immediately before `git worktree add -b <branch> <path> <base-branch>` in any base repo, not only when something looks wrong.

## Steps

1. **Fetch and measure divergence in both directions** in the base repo:
   ```
   git fetch origin <base-branch>
   git log <base-branch>..origin/<base-branch> --oneline | wc -l   # origin ahead by
   git log origin/<base-branch>..<base-branch> --oneline | wc -l   # local ahead by
   ```
2. **Interpret.** Local count `0`: local is merely behind, safe. Local count non-zero: local has **diverged** (commit content is irrelevant; ancestry decides). Do not branch from it.
3. **If diverged**, create the worktree from the remote ref explicitly:
   ```
   git worktree add -b <branch> <path> origin/<base-branch>
   ```
   Do not force-move the local branch pointer unless you have confirmed that no worktree (including the base repo's own working directory) has it checked out.
4. **If you only discover divergence at the merge-before-PR step**, do not resolve unrelated conflicts by guessing:
   ```
   git merge --abort
   git worktree remove --force <path>      # safe: your commit stays reachable from the branch
   git worktree add -b <new-branch> <path> origin/<base-branch>
   git cherry-pick <original-commit-sha(s)>
   ```
5. **After any cherry-pick recovery, rebuild and rerun the affected tests before pushing.** A clean textual apply does not prove the code still compiles against current `develop` (for example a helper written against an older constructor signature).

## What NOT to do

- Do not resolve many unrelated conflicts by guessing which side is right; you risk reverting another session's merged work.
- Do not skip the check because "the worktree looked fine". It always does; that is why this is a pre-flight check.
- Do not treat a clean cherry-pick as proof of readiness.
- Do not treat this as a one-time gate. Later habitual `Read`/`Grep` calls against the base repo path in the same session read stale content, as do sub-agents prompted with the base repo path. Point every later read and every sub-agent at the worktree, or use `git show origin/<branch>:<path>`.

## Sibling checks (same root cause, other call sites)

- **PR creation time.** If `--base` is omitted, `gh pr create` targets the repository's GitHub-side default branch, which can be wrong. Always pass `--base <intended-branch>` and verify afterwards with `gh pr view <N> --json baseRefName`.
- **Review-time regression baseline.** Asking "is this test failure pre-existing on develop?" by running tests in a diverged local clone gives false verdicts in both directions. Use a throwaway detached worktree on the real remote ref:
  ```
  git fetch origin <branch>
  git worktree add <tmp-path> origin/<branch>
  # run the identical test filter there and compare counts
  git worktree remove --force <tmp-path>
  ```
- **Implementation-time architecture discovery.** Before the worktree exists, do not `Read`/`Glob`/`Grep` the base repo's working tree to learn how a feature is built. Use `git show origin/<branch>:<path>` and `git ls-tree -r --name-only origin/<branch> -- <dir>`. A "not found" from a stale clone can mean the feature landed on commits the local ref never received.
- **Bug-report sanity check.** When a report cites identifiers or line numbers and a grep of the local checkout finds none of them, treat the mismatch as a signal to run steps 1-2 and re-read via `git show origin/<branch>:<path>`, not as proof that the report is wrong.
- **Implementation-time duplicate work.** At the start of an implementation session, fast-forward the base repo (`git fetch origin <base> && git merge --ff-only origin/<base>`) or branch from the remote ref before reading source to plan the fix. A stale clone can hide both an already-merged sibling change and a code path your fix needs. Also search for concurrent PRs that touch the same files, since they may not mention the task id.

## Connections

- This is the pre-flight companion to the rule "always merge develop into the branch, never rebase": it prevents that rule from triggering an unresolvable conflict storm.
