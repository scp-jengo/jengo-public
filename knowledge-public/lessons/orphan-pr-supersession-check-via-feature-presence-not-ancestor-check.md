---
title: Verifying a stale feature branch is superseded: check feature presence on the target, not git ancestry
type: pattern
---

# Verifying a stale feature branch is superseded: check feature presence on the target, not git ancestry

Triage task: two open PRs without a linked task, one a small fix and one a large three-week-old, conflicting feature branch suspected of being superseded.

Trap: `git merge-base --is-ancestor <old-tip> origin/develop` returned no and `git log origin/develop..origin/<old-branch>` listed dozens of "missing" commits. In this workflow a long-lived branch is superseded not by a single literal merge but by many later PRs that re-implement or continue pieces of it, so the content lands under new commit hashes that share no ancestry with the old tip. Ancestry will always say "not merged", correctly but uselessly.

What answers the question: grep the target branch's tree for the files, classes, routes and migrations the old branch introduced, and compare them. Confirm with commit messages (for example later merges of the old branch into task branches). Report per feature: present on target, partially present, or absent. Only the absent parts represent real unmerged work. Do not close PRs on this basis without an explicit instruction from the owner; produce the evidence and a recommendation.
