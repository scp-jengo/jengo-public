---
title: "Sync-deployed-state task premise goes stale while sibling tasks land independently"
task: 870
repo: <github-org>/jengo-live-meeting
date: 2026-08-28
---

## Pattern

A task shaped "the deployed code on the server is far ahead of git, commit the deployed state"
carries an implicit timestamp: "far ahead" and "git only has N commits" describe the repo state
*when the task was filed*, not when it's reviewed. If the task sits in the queue and OTHER,
unrelated tasks on the same repo get their own PRs merged in the meantime (ordinary feature work,
not stacked on this branch at all), the sync PR's own diff silently becomes mostly redundant —
not because of a stacked-base relationship (no `baseRefName` points at another open PR, `gh pr
list --state open` shows nothing else), but because master moved forward on its own while this
branch sat open from an old fork point.

This is a *different* trigger from the existing `stacked-pr-on-merged-predecessor-stale-diff`
pattern (which is about phased A1→A2→A3 chains where one PR explicitly bases on another PR's
branch). Here there's no stacking declaration at all — just an ordinary `master`-based PR that
happened to fork before 8 unrelated sibling PRs merged.

## Confirmed instance (task 870, PR #10)

Task 870 was filed against a snapshot where `jengo-live-meeting`'s repo had "only 3 commits."
By review time, master had 13 commits — tasks 401, 404, 405, 471, 604, 605 had each shipped their
own reviewed PR in the interim (several explicitly verifying "live deploy to C:\meeting
confirmed" in their own commit messages). PR #10's branch had forked at the OLD 3-commit point,
then captured the C:\meeting deployed state as of 2026-08-28 — which by then already matched
master byte-for-byte for every app file (`server.js`, `lib/drafts.js`, `lib/command-guard.js`,
`public/index.html`, `package.json`) because those sibling tasks had already deployed exactly that
code. `gh pr view` reported `additions: 1764, deletions: 60, mergeable: CONFLICTING` — a diff size
consistent with the task's own premise, and totally misleading.

## Detection

Don't trust `gh pr diff`/`gh pr view`'s additions/deletions for this task shape. Instead:
```
git diff origin/<base> origin/<pr-branch> --stat
```
run in a real local clone (not the GitHub API) — this is a plain two-tree diff, so any file
that's byte-identical between the branch and current base drops out of the stat entirely,
regardless of how large the branch's own commit history is or how old its fork point is. In this
case that stat came back to just `.gitignore` (6 lines) + `deploy_update.py` (95 lines, new) —
the entire real, non-redundant content of a PR whose `gh pr view` reported ~1800 changed lines.

## Fix

Standard local-merge-and-reverify flow (same mechanism as the stacked-PR doc, different
trigger): `git worktree add`, `git merge origin/<base> --no-edit`, resolve whatever conflicts
survive (here: one `.gitignore` hunk, combine both sides' entries rather than pick one — the base
had added `test-results/`/`playwright-report/` since the branch's fork point, the branch added
`deploy.secrets.json`/`_old_deploys/`/`_*.py` etc.), run the actual test suite on the merged
head (not the PR's own stale pre-merge claim), push, merge.

## Generalization

Any "capture what's actually deployed" / "sync tool state back to git" task on a repo that gets
iterated via one-off deploy scripts (this project's own `deployNN.py` history is exactly that
anti-pattern) is structurally prone to this: the longer such a task sits unreviewed, the more
likely *other* tasks on the same tool independently deploy overlapping content first, since the
whole reason the sync task exists is that deploys don't naturally show up in git otherwise. Check
this BEFORE assuming a large diff needs deep line-by-line review — a local `--stat` diff against
current base answers "how much of this is actually still real" in one command.

See also: [[stacked-pr-on-merged-predecessor-stale-diff-plus-concurrent-merge-gap-657]] (the
stacked-chain variant of the same underlying "gh pr diff doesn't reflect real incremental scope"
problem).
