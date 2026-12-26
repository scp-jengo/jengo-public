---
title: TaskManager 5438 - re-verifying a task whose bundled PR merged at a non-compiling head; prove the task's own code is intact by file identity, and do not announce "testing" before the lane allows it
source: JengoWork task 5438 TODO re-dispatch (plan blocked lane, PR #367 already merged), 2026-10-15
type: pattern
date_integrated: 2026-10-15
tags: [taskmanager, merged-pr, bundled-pr, verification, develop-red, lane-transitions, 5588, 5438]
relevance_to_jengo: any re-dispatch of a task whose PR was bundled with sibling tasks and merged while develop was red - how to say something true about "my part" without a green full suite
---

# Situation
Task 5438 (plan blocked lane) was sent back to `todo` by the owner after approving the review hold. By then PR #367
(bundle of 5415/5438/5448/4599) was already squash-merged (423ac05, 2026-10-14 22:17 UTC) by the agent account.
Nothing was left to build. The open question was what could honestly be claimed about the merged result.

# What did NOT work as evidence
- The fix-round comment's "full API suite 2196/2196" was true for b32b9a4, not for what merged: the PR head
  3c16d33 (a develop merge-up into resolve/5415) and the squash commit 423ac05 both fail to compile
  (WorkItemsController.cs:79, a record closed early). Today's develop compiles but has 105 red API tests and
  21 red vitest cases from OTHER tasks (quotes, auto test dispatch, transition graphs, sprint rename, slide-over).
- So "full suite green" can be neither claimed nor used; and "full suite red" says nothing about this task either.

# What worked (cheap, decisive)
1. Task's own tests on develop HEAD: `dotnet test --filter FullyQualifiedName~PlanBlocked` = 26/26; frontend
   `vitest` on the 3 files carrying 5438 describes: every 5438-labelled case green (9/9).
2. File identity against the last verified head: `git diff b32b9a4 origin/develop --numstat -- <the task's files>`
   printed nothing for PlanBlock.cs, WorkflowStageResolver.cs and PlanBlockedLaneApiTests.cs; only additive hunks
   from other tasks elsewhere (LaneTypes +6, SprintAutoAttach +3, SprintLifecycleService +95). That is the proof the
   merge did not damage the task's code, independent of the red elsewhere.
3. Baseline bisect to place the red: parent-of-squash 949b00c was nearly green on the six affected classes
   (1 known 5448 failure); 423ac05 and 3c16d33 do not build; develop HEAD builds and is red. So the red arrived
   with the merge storm, is owned by task 5588 (still `refined`, not implemented), and develop should not deploy.
   Build with `--no-incremental` in a throwaway detached worktree per commit (about 25 s each).

# Lane mechanics learned (cost me three extra PUTs and one inaccurate comment)
- On the JengoWork TaskManager board 3, `todo -> testing` and `busy -> testing` are NOT allowed transitions
  ("not in the allowed transitions configured for this lane", HTTP 200 with an `err` body). From `todo` the only
  road is todo -> busy -> review; `testing` is reached from `review` by the review dispatch.
- busy -> review needs a fresh comment of your own written AFTER the move into busy (gate `comment`).
- Lesson: I posted the main comment saying "moving the task to testing" BEFORE trying the transition. Comments
  cannot be deleted on JengoWork. Try the status move first (or phrase the comment as "reconciling status") and
  write the comment last, or the thread contradicts itself.
- A silent empty curl response is a failed POST, not a success: use `-w "%{http_code}"` and read back the comment
  count (a plain `-o file` POST of the second comment returned an empty file; the retry returned 200).

# Reuse
Re-dispatch on a merged bundled PR: (1) fetch live PR state, (2) task tests on current develop, (3) identity diff
of the task's files against the last verified head, (4) baseline bisect only if the red could plausibly be yours,
(5) state the red as someone else's with the owning task id, (6) leave outward-facing steps (apply template v2.3 to
board 3, deploy) to a human. Related: [[taskmanager-develop-red-layered-errors-parse-errors-hide-semantic-same-name-call-silently-dropped-5588]],
[[taskmanager-5415-pr367-default-lanes-edited-in-place-never-reach-seeded-template-and-kind-none-lane-has-no-stage]].
