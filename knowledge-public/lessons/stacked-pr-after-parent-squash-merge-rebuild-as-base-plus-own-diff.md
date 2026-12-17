---
title: A PR stacked on a parent that was squash-merged: rebuild it as base plus its own diff
type: lesson
tags: [engineering, review, process]
---

# A PR stacked on a parent that was squash-merged: rebuild it as base plus its own diff

A PR was stacked on a parent branch that landed on the base branch as one squash commit. Merging the base into the PR re-conflicted every file both touched (15 files, 24 hunks), although the PR's own change was about 40 files. If the policy forbids rebasing, the content can still be built cleanly:
1. `git diff <merge-base-with-parent> HEAD > own.patch` (the PR's own change).
2. `git merge -s ours --no-commit origin/<base>` (makes the commit a real merge of the base).
3. `git read-tree -u --reset origin/<base>` (tree equals the base), then `git apply --3way --index own.patch`.
4. Resolve what remains (mostly "keep both" for additive changes), add and commit.

The result is a PR whose diff against the base is exactly its own change and is mergeable. A small hunk-resolver script that asserts the hunk count makes the manual pass safe.

Related test lesson: when the base gains an additional completion gate, a test suite about a different gate must isolate it (for example by making the other gate's items advisory), since the new gate may refuse the transition first.
