---
title: A merged, working bugfix can be silently reverted by a LATER, unrelated merge into the same branch — confirmed on jengomail develop
source: task 4562 (JengoWork board 37, JengoMail), PR #54 second review round, 2026-09-30
type: discovery
date_integrated: 2026-09-30
tags: [jengomail, git-merge, regression, develop-drift, review]
relevance_to_jengo: any repo with multiple long-lived feature branches merged back into develop out of order can silently regress an already-fixed bug with zero conflict marker and zero test failure — worth checking whenever a PR's diff includes an unexplained one-line change to a file the task never asked it to touch
---

# jengomail: PR #53's conflict-marker fix was reverted by a later, unrelated merge

## Core Claims
1. PR #53 (`fix/mailactions-conflict-marker`) removed a stray, literal `<<<<<<< HEAD` line
   left in `MailActionsController.cs` (a genuine, compile-breaking leftover from an earlier
   unresolved merge) and merged into `develop` cleanly.
2. `fix/4562-contact-proposals-idor` (this task's own PR #54) branched from `develop` AFTER
   PR #53 merged — its own commit history contains PR #53's merge commit (`bc8a62e`) as an
   ancestor.
3. Independently, a much later merge to `develop` — "a team member's iCloud-inspired desktop
   redesign + develop merge" (commit `3b55975`) — landed on `develop` WITHOUT `bc8a62e` as
   an ancestor (`git merge-base --is-ancestor bc8a62e origin/develop` → false) and its own
   copy of `MailActionsController.cs` had the stray `<<<<<<< HEAD` line back, unchanged from
   before PR #53. The iCloud-redesign branch was evidently based on an older `develop`
   snapshot (pre-PR-#53) and its own merge-back into `develop` didn't reconcile that file
   against PR #53's fix — reintroducing dead, compile-breaking code with zero conflict
   marker and zero error anywhere in the merge.
4. This sat on `develop` HEAD undetected until this review session's `gh pr diff` showed
   PR #54 (whose branch predates the regression) "removing" that same line again, relative
   to current `develop` — which was the tell that something was off, since PR #54 never
   touched that file in its own 3 real commits.

## Architecture / Mechanism
```
develop: ... -> bc8a62e (merge PR #53, fixes MailActionsController.cs) -> ...
                    \
                     fix/4562-contact-proposals-idor (branched here, 3 commits, only touches ContactController.cs)

develop (separately, later): ... -> 3b55975 (merge "iCloud redesign", based on OLDER pre-#53 develop)
                                     -> stray marker is BACK on develop HEAD
```
A 3-way merge only re-derives a deletion when the deleting side's commit is actually an
ancestor relationship the merge algorithm can see. A branch developed in parallel off an
older base, then merged back later, can silently reintroduce content a sibling branch
already fixed, if the merge tooling/human resolving it didn't specifically check that file
against the LATEST develop tip's intent (not just "does it merge without conflict markers").

## Implications for Jengo
- A "stray diff" in a PR — a change to a file the task's own scope never mentions, with no
  commits in the PR's own history touching it — is not automatically scope creep to flag or
  strip out. Check whether it's actually restoring an already-shipped, already-merged fix
  that a LATER sibling merge silently reverted. `git merge-base --is-ancestor <fixing-commit>
  origin/<base>` is the one-line check: if false, the fix is NOT currently on the base branch
  despite having been merged there once.
- When reviewing any PR whose branch is old relative to `develop`'s current tip, don't assume
  "based on develop" means "based on everything currently proven-good on develop" — a
  regression can have crept in via an unrelated sibling merge after this branch was cut.
- This is a variant of the MERGE-DELETION-ORPHANS-SIBLING-FEATURE / STOWAWAY-SEMANTIC-DUPLICATE
  class of bugs already documented for this ecosystem, but inverted: instead of two siblings
  both adding conflicting content, one sibling's merge silently DELETES (reverts) content a
  different, earlier-merged sibling had already fixed, because it was cut from a stale base.

## Connections to Existing Knowledge
Same family as `stowaway-semantic-duplicate` and `merge-deletion-orphans-sibling-feature-and-
stale-comments-869egbchf.md` (both about merge composition dangers when git sees zero
conflict), but this is the first confirmed case of a MERGE reverting an already-fixed BUILD
BREAK specifically (not a feature or a comment). See also `jengomail-two-diverged-repos-
owner-vs-<github-org>-rescue-pr2-merged-4184.md` for this same repo's history of branch/
merge drift problems.

## Actionable Takeaways
- On jengomail specifically: `develop`'s current tip (as of 2026-09-30, pre-this-review) had
  a real compile-breaking stray conflict marker in `MailActionsController.cs` that had already
  been fixed once (PR #53) and reverted once (the iCloud redesign merge). Confirmed fixed again
  by merging PR #54 (which incidentally carried the same one-line removal forward from its own
  older base). Worth a repo-wide grep for `<<<<<<<|=======|>>>>>>>` literals on `develop`
  periodically, since this class of regression leaves no build-CI signal on this repo (no CI
  configured at all — confirmed via `gh pr checks`).
- When a PR's diff contains an unexplained change to an untouched-by-its-own-commits file,
  run `git log --oneline <that-file>` and `git merge-base --is-ancestor <suspected-fixing-
  commit> origin/<base>` before either stripping the change as scope creep or silently
  accepting it — name what actually happened in the merge confirmation comment either way.
