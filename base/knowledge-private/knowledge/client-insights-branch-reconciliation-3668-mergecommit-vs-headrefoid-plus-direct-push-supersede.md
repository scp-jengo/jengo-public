---
name: a client-insights-branch-reconciliation-3668-mergecommit-vs-headrefoid-plus-direct-push-supersede
description: Verified-safe branch cleanup (pitfall #218) needs BOTH mergeCommit and headRefOid checked for ancestry, not just mergeCommit; and a scanner "N ahead" flag can be resolved by a single direct ancestry check on the branch tip before any diffing.
---

# Task 3668 (a client Insights, JengoWork board 2) - branch reconciliation, two new gotchas on pitfall #218

## Context

162 branches total: 161 listed by the scanner as "already merged, safe to delete", 1 flagged
as genuinely "1 commit ahead of develop, unmerged" needing a real merge/supersede/abandon
decision, plus 9 closed-PR branches needing no action. Followed the existing clickup-refinement
skill pitfall #218 procedure (verify via `gh pr view` + `git merge-base --is-ancestor
<mergeCommit> origin/<base>` before trusting the scanner's classification).

## Gotcha 1 - mergeCommit ancestry check alone produced a false BAD on a genuinely safe branch

To scale pitfall #218's per-branch `gh pr view` check to 161 branches, batched the lookup into
a handful of GitHub GraphQL calls with aliased `pullRequest(number: N)` fields (up to 40 per
query) instead of 161 sequential REST calls - much faster, same data.

One branch (`fix/869e37hb7-timeline-anon-price-leak`, PR #431) failed the documented check:
its `mergeCommit.oid` was NOT an ancestor of `origin/develop`, even though the PR's `state` was
`MERGED`. Investigating further: the PR's `headRefOid` (the branch's own actual tip commit) WAS
a confirmed ancestor of `origin/develop`. The content was genuinely, fully merged - GitHub's
`mergeCommit` field for this PR just doesn't point at a commit that ended up reachable from the
base branch's current history (most likely a stale/test-merge SHA GitHub computed at some point,
distinct from whatever commit(s) actually landed on `develop`).

**Fix to the pitfall #218 procedure:** treat a branch as verified-safe if EITHER `mergeCommit.oid`
OR `headRefOid` is a confirmed ancestor of the base branch - not `mergeCommit` alone. Re-ran all
161 branches with this OR-check: 161/161 passed (previously 160/161 with the `mergeCommit`-only
check).

## Gotcha 2 - a scanner "N commits ahead, unmerged" flag can already be false by the time you look

The one branch requiring a real decision, `fix/869e373da-hero-edge-vignette-round5`, was flagged
as "1 ahead / 0 behind" with one commit (`f16ed998`, a CSS cascade-order fix) never merged. Before
diffing content or reasoning about the fix's correctness, ran the one-line check pitfall #218
already recommends for the "already merged" case, just applied to the FLAGGED commit itself:
`git merge-base --is-ancestor f16ed998... origin/develop`. It returned true - the exact commit,
same SHA, was already an ancestor of `develop`. `git log --oneline origin/develop` confirmed it:
the commit sits directly in develop's linear history, pushed straight there ~22 seconds after the
related PR (#506) merged - evidently an out-of-band direct push (bypassing a PR) to ship a fast
follow-up fix, with the working branch simply never deleted afterward.

**Takeaway:** before doing any diff-based "does develop already have equivalent content" analysis
on a scanner-flagged "ahead" branch (the heavier verification pitfall #218 describes for the
non-identical-commit case), first check the cheap case - is the flagged branch's tip commit
(or the specific extra commit) already a literal ancestor of the base branch by SHA? If yes, the
scanner's "ahead" claim is simply stale (the direct push happened after the scan's `git log`
snapshot, or the scan compared against a merge-base that predates the direct push) and the
decision is Supersede, no further investigation needed.

## Reusable pattern for future large-batch branch reconciliation tickets

1. Parse the ticket's branch/PR lists with regex from the raw description (don't hand-transcribe
   150+ entries).
2. Batch-fetch PR state via GraphQL aliases (up to ~40 per query) instead of one `gh pr view`
   call per branch.
3. For each: verified-safe if `state == MERGED` AND (`mergeCommit.oid` is ancestor of base OR
   `headRefOid` is ancestor of base).
4. For any branch NOT covered by an "already merged" scanner entry (the genuine "still ahead"
   list): first try the cheap direct-ancestor check on its own tip/flagged commit before any
   content diffing - it may already be a Supersede case for the same reason as #2.
5. Cross-check the remote branch list (`git ls-remote --heads origin`) both before (branches
   still exist) and after (only intended targets are gone, `main`/`develop` untouched - see
   pitfall #220) deleting.
6. `git -C 'C:/path'` (forward-slash Windows path) works fine from a native-Windows-Python
   `subprocess.run(['git', '-C', ...])` call; `git -C '/c/path'` (MSYS-mount-style path) does
   NOT - native git.exe doesn't consult Bash/MSYS's mount table any more than native Python's
   `open()` does (same family as the already-documented `/tmp`/`/c/...` trap in
   `write-tool-tmp-vs-bash-tmp-divergence.md`, just hitting a different consumer this time).

See skill pitfall #222 (clickup-refinement.md) for the procedural update.
