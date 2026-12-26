---
name: taskmanager-resumed-wip-pr-head-has-crlf-working-tree-lf-grep-cr-false-negative-4376
description: Resuming a prior session's TaskManager worktree - the pushed PR commit carried CRLF in 14 files (12k-line diff) while the working tree was already fixed to LF but uncommitted; and `grep -c $'\r'` in the Bash tool silently reports 0 on CRLF files
metadata:
  type: pattern
---

# Resumed WIP: the PR head can be CRLF while the working tree is already LF

Task 4376 (Worklog API/MCP, <github-org>/taskmanager PR #270) had cycled 17 times on a dead PAT. When it was
re-dispatched, a worktree and a draft PR already existed from a session that died mid-work: one pushed
commit plus a large uncommitted diff (last mtime 35 min old, no process of any kind touching that path).

## The tell that two different diffs disagree

- `git diff HEAD --stat` (working tree vs the pushed commit): **14 files, 6190+/6094-** - whole-file rewrites.
- `git diff origin/develop --stat` (working tree vs develop): **1872+/32-** - the real change.
- `git diff origin/develop..HEAD --stat` (what the PR actually showed): **7160+/5416-**.

Cause: the earlier session's file writes produced CRLF; it committed them (develop is LF), noticed, rewrote the
working tree back to LF, and died before committing. So the PR on GitHub was an unreviewable 12k-line diff while
the local tree looked fine. Fix = commit the normalized files as the next commit (net diff vs develop becomes
clean; say "squash-merge recommended" in the PR body since the history keeps the noisy commit).

When a resumed worktree shows full-file rewrites in `git diff HEAD` but a small `git diff origin/<base>`, suspect
line endings of the pushed commit, not real churn. Same family as
[[taskmanager-worktree-crlf-vs-lf-index-makes-diff-vs-branch-lie-and-suite-flake-baseline-3714]].

## Trap: `grep -c $'\r' file` returns 0 for CRLF files in this Bash tool

`grep -c $'\r'` printed `0` for files that Python counted at 1717 / 1896 CRLF lines - the `$'\r'` never reaches
grep as a CR. A "clean" result from it is a false negative that would have hidden exactly this problem. Count
bytes instead, on BOTH sides:

```python
import subprocess
head = subprocess.run(['git','show','HEAD:'+f], capture_output=True).stdout
print(head.count(b'\r\n'), open(f,'rb').read().count(b'\r\n'))   # HEAD vs working tree
```

Run it over `git diff --name-only origin/develop` before every commit/push in a TaskManager worktree.

## Also learned this session

- Predecessor PRs can be stubs: `gh pr view 268 --json files` showed only AGENT_PROGRESS.md, i.e. the "billing
  endpoints on task 4374" the spec leans on do not exist. Check the file list of a predecessor PR before deciding
  to build against it; with no code, ship the unblocked part and file the rest as a follow-up task (the JengoWork
  `POST /task/{id}/dependency` endpoint 405s, so name hard predecessors in the description).
- End-to-end check of an API+MCP surface without credentials: start the built DLL on a scratch SQLite DB
  (`ConnectionStrings__Default`), seed an agent user + `tm_` key row with Python (WAL mode: seeding while the
  server is up works), run the stdio MCP script against it, kill only the recorded PID. Recipe details in
  [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]] and
  [[taskmanager-dev-bypass-admin-mismatch-seed-agent-key-3732]]. The dev-bypass cookie user is a NON-admin human,
  which is what made it a useful second identity (it got 403 on the admin-gated invoice-ready read).
- JengoWork lane order is `todo -> busy -> review` plus a comment posted AFTER the busy move; see
  [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].
- The 4 baseline failures of the TaskManager API suite (MoveBoard DoR + 3 WorkflowPolicyEngine) reproduce on plain
  develop 4e26e7a (902 pass / 4 fail with the PR); confirm with a throwaway detached worktree and remove it after.
