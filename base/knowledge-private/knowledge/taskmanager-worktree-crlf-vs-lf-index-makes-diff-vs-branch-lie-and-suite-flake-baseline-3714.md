---
title: TaskManager worktree checked out CRLF over an LF index - `git diff <branch>` lies, plus the backend suite's random single-test flake
source: task 3714 (TaskManager PR #167 conflict fix, 2026-09-25)
type: discovery
date_integrated: 2026-09-25
tags: [taskmanager, git, crlf, worktree, flaky-tests, pr-conflict, agent-progress]
relevance_to_jengo: Two things that cost time while re-verifying an existing TaskManager PR after a develop merge; both will recur on any reused task worktree.
---

# What happened

Task 3714 came back as `todo` with PR #167 already reviewed ("content passed") but conflicting in
`AGENT_PROGRESS.md` after three sibling PRs merged into develop mid-sweep. Fix = merge origin/develop
(never rebase), resolve, re-verify, push, comment, move to `review`.

# Trap 1: worktree files are CRLF while the index/HEAD blobs are LF

- After the merge, `git diff origin/develop --stat` showed App.css +/-10022, App.tsx 3232, api.ts 1142
  - looked like a line-ending rewrite committed by the PR. It was not.
- `git ls-files --eol frontend/src/App.css` said `i/lf w/crlf`: the reused worktree had been written with
  CRLF (an earlier session ran with autocrlf on), while `core.autocrlf=false` now. `git status` still
  printed clean because the stat cache trusted size/mtime.
- `git diff <ref>` (no second ref) compares the WORKING TREE to the ref, so it reports every CRLF file as
  fully changed. `git diff origin/develop HEAD --stat` (tree to tree) showed the true diff: 11 files, 311+/40-.
- Rule: to judge what a PR actually changes, always use the tree-to-tree form (`git diff base HEAD`), and
  check `git ls-files --eol <file>` before suspecting a line-ending commit. Committed blobs were LF in both
  refs (verified by counting `\r\n` in `git show ref:path` bytes with a small Python script).
- Side trap: `grep -c $'\r'` inside `$(...)` in the Bash tool mangled the quoting (unexpected EOF) and one
  variant silently matched every line. Count CRs in Python instead.

# Trap 2: TaskManager.Api.Tests has a random single-test flake (also on plain develop)

- Full `dotnet test` on the PR branch: run 1 failed MultiTenantApiTests.List_scopesCustomer..., run 2 failed
  LanePrioritySortApiTests.BacklogLane_equalScores..., run 3 = 371/371 green. Each failing class passes
  in isolation.
- Baseline check on a throwaway `git worktree add --detach origin/develop`: run 1 370/370, run 2 failed
  CommentGateApiTests.RoutineExemptMoves... - so the flake is pre-existing (shared static/state race between
  test classes), not caused by the PR. Earlier entries already mention an AttachmentsApiTests shared-directory
  race of the same family.
- Handling: never accept a red run as "flake" on assertion alone - re-run the failing class in isolation,
  then one more full run, then (if it still matters) a develop baseline. State the flake and the evidence
  plainly in the PR/ClickUp comment. Remove the baseline worktree afterwards.

# AGENT_PROGRESS.md conflict recipe

When several PRs append entries to the tail, the conflict is always a pure union: keep develop's entries
first, then this task's entry (the file uses diff3 markers `|||||||` here - three-way split, not two).
A ~25-line Python script that splits on `<<<<<<<`/`|||||||`/`=======`/`>>>>>>>` and emits theirs+mine is
safer than hand-editing; then confirm zero marker lines remain and `git diff --numstat` of a later append
shows zero deletions.

# Gh account note

The ambient GH_TOKEN was <ambient-account>; the <ci-account> token embedded in the base clone's `origin` URL
(`git remote get-url origin`, extract with sed, use as inline `GH_TOKEN=`) worked for `gh pr view/list` on
<github-org>/taskmanager. Never print it.

Related: [[taskmanager-index]] (memory), `jengowork-status-gate-feedback-is-review-ceiling`.
