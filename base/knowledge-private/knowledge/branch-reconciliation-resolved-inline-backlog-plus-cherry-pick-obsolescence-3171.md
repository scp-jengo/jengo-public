---
title: Branch-reconciliation BACKLOG task (jengo-agi, 7 branches) — review-lane score gate detail + a follow-up commit going obsolete under a cherry-pick
task: 3171 (jengo-agi, 2026-09-10)
---

Task 3171 (jengo-agi's own branch-reconciliation scanner, 7 stale branches) confirms the
general pattern already documented in
[[backlog-reconcile-ticket-vs-code-execute-directly-not-spec-3004]] and the verification
recipe in [[jengo-desktop-squash-merge-branch-reconciliation-false-positive-3173]]: all 7
branches resolved to Supersede via `git merge-base --is-ancestor <mergeSha> origin/develop`
plus the PRs' own close comments (several already stated "develop already contains this
PR's full content" from an earlier sweep) — zero needed a genuine merge. Resolved directly
in the BACKLOG session (delete + one consolidating comment), moved straight to `review`,
same as the precedent. Two things not already covered by those docs:

## New: the review-lane score gate wants `implementation_confidence`, not just `intent_confidence`

Moving `backlog` → `review` directly (skipping `refined`) still hit a score gate: PUTting
`{"value":3,"effort":5,"intent_confidence":95,"status":"review"}` returned
`{"gate":"implementation_confidence","missing":["implementation_confidence"],...,"reason":
"implementation_confidence must be set before a task can enter a review lane"}`. The
SCORE-GATE 422 HANDLING repair-then-retry-once procedure applies here exactly as documented
for the `refined` transition — just with a different field name, because a different lane
gate is firing. Don't assume `intent_confidence` alone covers every non-`refined` shortcut
exit from backlog; read the gate's own `missing` list and repair with the named field(s).

## New: a stale branch's own unmerged follow-up commit can go obsolete out from under it

One of the 7 branches (`feature/branch-reconciliation-scanner`) had its main content already
merged (PR #159), but was still 4 commits ahead: a real, never-PR'd round-2 review fix (task
2182 — "wire ClickUpMonitor status check … the dedup check only queried JengoWorkMonitor,
hardcoding null for TaskSource=clickup projects") plus its own progress-log commit, on top of
a now-stale "merge develop into branch" commit.

This isn't the squash-merge case from 3173 (nothing about it had landed elsewhere) — it's
genuinely unmerged work. Cherry-picking the fix commit onto a fresh branch off current
develop conflicted, and NOT from ordinary drift: `git log --oneline -- <file>` on develop
showed task 3073 (PR #181, "remove the ClickUp worker, JengoWork is the only task source")
deleted the entire `ClickUpMonitor` class and the `_clickUp` field this fix depended on,
*after* the round-2 fix was written but *before* this session ran. The fix's whole premise —
routing between two task-tracker backends — stopped existing (confirmed: zero `_clickUp`
hits, `Services/ClickUpMonitor.cs` absent from develop).

**Generalizable lesson:** a cherry-pick conflict on a stale branch's unmerged follow-up
commit is not automatically "resolve and merge." Check the target file's `git log` on the
base branch since the branch diverged before resolving conflict markers by hand — if a
LATER, unrelated PR removed the subsystem the follow-up commit was patching, the conflict is
telling you the fix is now moot, not that it needs a merge resolution. Abort the cherry-pick,
treat the branch as Supersede like the rest, and name which PR made it obsolete (and how you
confirmed it — the now-absent class/field) in the reconciliation comment, rather than
silently dropping it or forcing a merge that would reintroduce a dead code path.
