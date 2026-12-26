---
title: Remote-branch-diff as a fast pre-filter for worktree-prune candidates
source: JengoWork task 1100 (board 1, Jengo AGI) - refinement session, 2026-08-31
type: pattern
date_integrated: 2026-08-31
tags: [git, worktree, disk-space, ops-infra, refinement]
relevance_to_jengo: worktree-cleanup.md's per-branch gh pr list check is the correct final
  proof, but sweeping it across dozens of stale worktrees (e.g. 74 seo-god-* worktrees found
  on this host) is slow and GitHub-rate-limit-sensitive. This finds a much cheaper first-pass
  filter to shrink the candidate set before paying that cost.
---

# Remote-branch-diff as a fast pre-filter for worktree-prune candidates

## Core Claims
1. `git branch -r --merged origin/<default>` badly undercounts merge candidates when a repo's
   PRs are squash-merged (GitHub's default) - a squash commit is never an ancestor of the
   original feature branch tip, so true git-merge-detection only caught 7 of 74 candidate
   branches on a real host (seo-god, task 1100).
2. Diffing the set of LOCAL worktree branches against the CURRENT set of remote branches
   (`git ls-remote --heads origin`) is a much stronger, nearly-free signal: a branch with no
   matching remote entry almost always means the remote branch was deleted, which on most
   repos happens automatically when its PR merges (GitHub's "delete branch on merge") or
   manually when a PR is closed without merging. On the same 74-worktree set this filter
   flagged 51 candidates - a 7x wider net than merge-detection, for the cost of two `git`
   calls total (not one call per branch).

## Key Concepts
- **Merge-detection filter** (`git branch --merged`): true ancestry check, cheap, but blind to
  squash/rebase merges - the dominant merge strategy on GitHub.
- **Remote-existence filter** (`git ls-remote --heads` diffed against `git worktree list
  --porcelain`'s branch list): not proof of merge state by itself (a branch can be deleted
  without merging, e.g. an abandoned draft PR closed unmerged) - it is a fast triage step,
  not a verdict.

## Key Relations
- Remote-existence filter ⊂ candidates needing verification; still run `gh pr list --head
  <branch> --state all` (per `worktree-cleanup.md` Step 2) on every flagged candidate before
  removing it - the filter only decides ORDER/PRIORITY of checking, never substitutes for the
  actual PR-state check.
- Branches that still have a live remote counterpart are the ones most likely to represent
  live/open work - skip those in a first pass entirely rather than spending `gh` calls on them.

## Architecture / Mechanism
```bash
git worktree list --porcelain | grep "^branch" | sed 's#branch refs/heads/##' > local.txt
git ls-remote --heads origin | sed 's#.*refs/heads/##' > remote.txt
comm -23 <(sort local.txt) <(sort remote.txt) | grep -v "^<default-branch>$"
# => branches with no remote counterpart: prioritize these for the real gh pr list check
```

## Implications for Jengo
When triaging a large stale-worktree backlog (dozens, not a handful), run this diff FIRST to
rank/split the candidate list before the per-branch `gh pr list` sweep in
`worktree-cleanup.md` Step 2 - it turns an O(n) rate-limited API sweep into a fast local
pre-filter plus a much smaller confirmed-candidate sweep.

## Connections to Existing Knowledge
- [[sparse-checkout-worktree-workaround-for-disk-full-host-1097]] - the disk-full symptom this
  pruning work is meant to relieve.
- `jengo-system-private/skills/worktree-cleanup.md` Step 2 - the canonical triage protocol,
  updated with this pre-filter tip.

## Actionable Takeaways
- Before a bulk worktree-prune pass on any repo with >20 worktrees, run the remote-branch-diff
  first and treat "no remote counterpart" as the priority queue for the real PR-state check,
  rather than sweeping every worktree with `gh pr list` in worktree-list order.
