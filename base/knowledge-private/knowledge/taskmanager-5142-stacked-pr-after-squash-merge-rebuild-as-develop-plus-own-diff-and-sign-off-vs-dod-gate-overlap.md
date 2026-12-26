---
title: TaskManager 5142 / PR #287 - a stacked PR whose parent was SQUASH-merged: rebuild as develop + own diff in one merge commit; sign-off gate vs DoD gate overlap in tests
source: JengoWork task 5142 (board 3), TODO dispatch 2026-10-13 after the owner's "go" and the merge of #284
type: pattern
date_integrated: 2026-10-13
tags: [taskmanager, stacked-pr, squash-merge, merge-strategy, dod-gate, human-acceptance, tests, advance-hold]
relevance_to_jengo: any PR stacked on a parent that landed as a squash; any test suite that walks tasks into done on a v2.x board
---

# 1. Squash-merged parent = develop merge conflicts everywhere

#287 was stacked on #284's branch. #284 landed on develop as ONE squash commit, so `git merge origin/develop` re-conflicted every file both PRs touched (15 files, 24 hunks, although the 5142-only diff is 40 files). Merging develop is the hard rule (never rebase), but the content can still be built cleanly:

1. `git diff <merge-base with the parent branch> HEAD > own.patch` (the 5142-only change).
2. `git merge -s ours --no-commit origin/develop` (makes the commit a real merge of develop, no rebase).
3. `git read-tree -u --reset origin/develop` (tree = develop), then `git apply --3way --index own.patch`.
4. Resolve what remains (here 15 files / 24 hunks, almost all "keep both": additive columns, enum members, DTO fields, imports), `git add -A`, commit.

Result: PR diff against develop is exactly the task's own 41 files, mergeable CLEAN. A small diff3-hunk resolver script (keep ours / theirs / both / custom per hunk, asserting hunk count) made the 24 hunks safe to do in one pass.

# 2. The new develop gates change what "walk a task into done" means in tests

- Develop's DoD gate (5256/5268) already lists "A human accepted the result", so on a default v2.x board an unsigned task is refused by `definition_of_done` BEFORE the 5142 `human_acceptance` gate answers. A suite about the sign-off gate must isolate it: demote the seeded DoD items to advisory (PUT `required=false`). DELETING them does not work: the 5268 no-DoD fence then blocks done with `dod_items`.
- Keep one test with the default DoD (all other items satisfied, only the verdict missing) so the two gates are covered together.
- Older tests that move a task to done (DodGate x2, Epic auto-cascade, Analytics) now need a recorded sign-off first (`TestItems.SignOffAsync` / seed `humanAcceptance`). The urgency score gate also needs `urgency` on create payloads.
- Seed helper default: `TerminalWorkflowApiTests.SeedAsync` defaults to a signed-off task; pass `NotReviewed` for unsigned.

# 3. Status mechanics (again)

honest implementation_confidence 74 < 80 -> `[CONFIDENCE]` advance hold at `busy`; agents cannot advance, a human approves in the task panel. See [[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]] and [[taskmanager-5408-board-views-epic-design-picture-sync-4-columns-not-5-strip-not-column-spec-only-held-at-70]]. Related review note: [[taskmanager-review-5142-pr287-guard-on-move-routes-needs-a-creation-twin-and-leftover-reviewer-wip-after-30min-timeout]].
