---
title: Abandoned WIP branch duplicates a sibling task's not-yet-merged shared mechanism
source: Task 869ecwbd7 (a client-platform, "Revert fase 2"), PR #813 vs sibling PR #816 (869ecwbcy)
type: pattern
date_integrated: 2026-08-03
tags: [git, worktree, sibling-tasks, merge-conflict, duplicate-implementation, a client-platform]
relevance_to_jengo: orchestration sessions routinely resume abandoned worktrees (see worktree-pending-diff-prior-session.md); this documents the specific sub-case where the resumed WIP silently reinvented a mechanism a SIBLING task/PR had already built and gotten reviewed independently, and how to reconcile without shipping two parallel implementations
---

# Abandoned WIP branch duplicates a sibling task's not-yet-merged shared mechanism

## Core Claims
1. Two ClickUp tasks can be explicitly coupled ("depends on / together with" in the prose description) yet still get dispatched to two independent sessions that each build the shared prerequisite mechanism from scratch, because neither PR had merged yet when the other started.
2. The abandoned-WIP-resume protocols (worktree-pending-diff-prior-session.md, stale-scope-vs-rewritten-description) check for staleness against `develop`, but not for a *sibling, still-open branch* implementing the same feature — that requires an explicit sibling-PR diff check, not just a `develop` diff.
3. When both implementations are functionally equivalent, prefer the one that is already reviewed/tested (has its own PR, its own passing test suite) over the one still sitting as uncommitted WIP, even if the WIP version is textually different — don't average or "keep whichever came first" by default.
4. The reconciliation is a normal 3-way git merge (`git fetch` the sibling branch, `git merge origin/<sibling-branch>`), not a rebase, not a manual copy-paste — git's own conflict markers land exactly on the diverged logic, and the rest of a large file auto-merges cleanly if the two branches otherwise touched disjoint regions.

## Key Concepts
- **Prose-declared companion task**: a ClickUp task description saying "Afhankelijk van/samen met de X-taak" (dependent on/together with task X) without X appearing in the formal `dependencies` array. The existing PROSE-DECLARED PREDECESSOR check in the orchestration prompt catches hard blocking dependencies; this is the softer "built together, may race" variant, which isn't currently a named check.
- **Redundant test file**: when two independent implementations of the same mechanism each ship their own test suite covering the identical behavior (same entity types, same scenarios, different seed data), keeping both after reconciliation means the codebase carries two parallel test files asserting the same thing forever. Delete the one whose docstring names the *other* task as its own scope.

## Key Relations
- A sibling task/PR builds a prerequisite mechanism (X) that this task's own WIP also builds → merging the sibling's branch into this one is preferable to reimplementing X once it's independently reviewed and tested, because it avoids two-PRs-touching-the-same-lines merge-conflict risk on `develop` later.
- A resumed WIP worktree is not automatically the "current" implementation just because it was found first — its content must be diffed against what a sibling branch already shipped for the same mechanism, not just against `develop`.

## Architecture / Mechanism
Concretely, in this case:
1. Task 869ecwbcy (PR #816) added `CreateChangeCoreAsync`'s OriginalData-snapshot capture for 9 sub-entity types, fully tested (14 unit tests), already at ClickUp status `review`.
2. Task 869ecwbd7 (PR #813, this task) needed that exact snapshot to build delete-revert on top of it. A prior session had already built PR #813's WIP — including its OWN independent reimplementation of the same snapshot-capture logic (`LoadSubEntityForSnapshotAsync`, inline in `CreateChangeCoreAsync`), uncommitted, before #816 existed as a separate reviewed PR.
3. Resolution: `git fetch origin fix/869ecwbcy-originaldata-snapshot:refs/remotes/origin/fix/869ecwbcy-originaldata-snapshot`, then `git merge origin/fix/869ecwbcy-originaldata-snapshot --no-edit` into the 813 branch. Two real conflicts landed (the duplicated `CreateChangeCoreAsync` else-branch, and the duplicated helper method) — resolved by keeping #816's version (`FindSubEntitySnapshotAsync`, generic + already tested) and deleting the WIP's own `LoadSubEntityForSnapshotAsync`. A third file (`ChangeTrackingServiceTests.cs`) had additions from both branches land in *different* regions and auto-merged with no conflict at all.
4. A duplicate test file (`OriginalDataSnapshotCaptureTests.cs`, added by the WIP, re-testing #816's own scope under different test names) was deleted entirely rather than kept as "extra coverage."

## Implications for Jengo
- When resuming an abandoned WIP worktree (per `worktree-pending-diff-prior-session.md`), if the task description names a companion/dependency task, check that companion's OWN branch/PR for overlapping changes to the same files/methods BEFORE building further on the WIP — not just check `develop` for staleness.
- Prefer git's own 3-way merge over manual reconciliation when two branches build the same feature independently — it correctly auto-merges disjoint regions and only surfaces true logic conflicts.
- After reconciling, actively hunt for and remove duplicate test coverage the WIP added for the sibling's own scope — don't just leave it as "extra safety," since it reads to a future reviewer as two parallel, silently-drifting test suites for one behavior.
- Fix any code comment in the merged result that still describes the pre-merge state as a "known gap" — a stale comment from the WIP claiming a feature is unsupported, after the merge just wired it up, actively misleads the next reader.

## Connections to Existing Knowledge
- [[worktree-pending-diff-prior-session]] — the general "resume abandoned WIP" protocol this extends with a sibling-branch check.
- [[a client-owned-page-readers-sequential-sibling-merge]] — a related but different sibling-conflict shape (N parallel PRs against the same shared array, merged sequentially).
- [[abandoned-worktree-reuse-reintroduces-cut-scope]] — another abandoned-WIP failure mode (stale scope vs. rewritten description), same root cause class (resumed WIP isn't automatically current) but a different symptom.

## Actionable Takeaways
- Before building on a resumed WIP for a task whose description names a companion task, run `gh pr list --search <companion-task-id>` and diff the companion's PR against the WIP's own changes to the same files.
- When reconciling, merge the sibling's tested/reviewed implementation into the WIP branch (not vice versa) and delete the WIP's own duplicate of that logic.
- Delete duplicate test files for the sibling's own scope after reconciliation; don't keep them as redundant coverage.
- Fix stale "not yet supported" comments the merge just made incorrect.
