---
title: A task's own deferred DoD item can become completable mid-session when a coupled sibling PR merges
source: task 869eh547j (a client Insights, HierarchicalSyncView stale test fix)
type: pattern
date_integrated: 2026-08-12
tags: [clickup, sibling-pr-race, worktree-first, a client-platform, dod-verification]
relevance_to_jengo: distinct from the destructive-interference sibling-PR family — here the
  sibling PR landing is a *positive* precondition, not a threat, and the existing PR/comment
  already correctly explains why it couldn't be done yet
---

# A task's own deferred DoD item can become completable mid-session when a coupled sibling PR merges

## Core Claims

1. Some tasks have a two-part DoD: (a) fix a defect, and (b) remove a piece of config/state that
   a *different*, explicitly-named coupled task added as a workaround for that defect (e.g. "once
   fixed, remove this entry from BASELINE_EXCLUDE_TESTS"). Part (b) can be genuinely impossible
   at PR-open time if the coupled task's own PR — the one that will actually add the entry to the
   shared base branch — hasn't merged yet.
2. A prior agent session can correctly diagnose this ("that entry lives only on #941's unmerged
   branch, not on develop, so it can't be removed here"), open a fully-verified PR for part (a)
   only, and explicitly flag part (b) as a follow-up in both the PR body and the ClickUp comment.
   This is not a mistake — it is the correct call given the state at the time.
3. Between that session ending (PR open, task still `todo`) and a later session picking the task
   back up, the coupled sibling PR can merge to develop. At that point part (b) of the DoD is no
   longer blocked — but nothing re-triggers a check of this. The task sits at `todo`, the PR sits
   open with a comment that (accurately, at the time it was written) says the removal "can't be
   done here", and a superficial read of that comment could lead a later session to just verify
   part (a) again and finalize without ever completing part (b).
4. Detection is cheap and should be automatic whenever an open PR's own body/comment names a
   specific sibling PR/task as a blocker for part of the DoD: re-check that sibling's live state
   (`gh pr view <N> --json state,mergedAt`) before trusting the "can't be done yet" framing as
   still true. If merged, `git fetch origin <base>` and check whether the blocking artifact (the
   config entry, the migration, the schema field) now actually exists on the base branch.

## Key Concepts

- **Coupled task pair**: task A adds a workaround/exclusion because of a defect that task B is
  responsible for fixing; task B's own DoD explicitly includes removing A's workaround once B's
  fix lands. The two tasks are correctly sequenced in principle (B depends on nothing from A
  landing first to fix the bug, but B's *full* DoD depends on A's PR merging to have something to
  remove). Confirmed instance: 869eh4k19 (PR #941) added a `BASELINE_EXCLUDE_TESTS` entry
  pointing at 869eh547j; 869eh547j's own description says "once fixed, remove this entry".
- **Stale "can't be done yet" framing**: a comment/PR-body sentence that was true when written
  becomes silently false once the referenced sibling merges. Nothing about the sentence's
  wording signals it needs re-checking — it reads exactly the same whether it's still accurate
  or not.

## Architecture / Mechanism

Practical sequence that worked this session:
1. Step 0 found exactly one existing PR (#942, open, not draft) with one ClickUp comment already
   describing the situation and explicitly naming PR #941 as the reason part of the DoD was
   deferred.
2. Independently verified PR #942's own claim first (22/22 target test, 725/725 full suite,
   clean build) — this confirmed part (a) was genuinely done, not just claimed.
3. Before finalizing, checked the named blocker's live state: `gh pr view 941 --json
   state,mergedAt` returned `MERGED`, at a timestamp *after* PR #942 had been opened (the merge
   happened while #942 was sitting open, not before).
4. `git fetch origin develop` + `git show origin/develop:build-agent.py` confirmed the
   `BASELINE_EXCLUDE_TESTS` entry now existed on develop — the exact artifact part (b) needed to
   remove.
5. Merged `origin/develop` into the PR branch (never rebase), resolved one trivial conflict in
   the shared `AGENT_PROGRESS.md` log (kept both dated entries — see the general
   append-not-overwrite convention), removed the now-obsolete entry, re-ran the full frontend
   suite (725/725, still clean) and the build, pushed to the *same* branch, and updated the PR
   body to describe the completed DoD instead of the "can't be done here" framing left by the
   prior session.

## Implications for Jengo

- Whenever an open PR's own body or ClickUp comment says "X can't be done yet because sibling PR
  #N hasn't merged" (or equivalent phrasing — "once #N merges", "blocked on #N", "follow-up after
  #N lands"), treat that sentence as a claim with a timestamp, not a permanent fact. Re-verify
  the sibling's live state before trusting it, every single time the task is picked up — this is
  a cheap, high-value addition to the existing PR-verification routine, not a new heavyweight
  check.
- If the sibling has since merged, don't stop at re-verifying the deferred fix's own original
  scope and calling it done — re-read the ORIGINAL task description's full DoD (not just what the
  most recent PR/comment claims), because a previously-correct deferral can silently leave a
  literal, explicit instruction ("once fixed, remove this entry") undone even though every other
  part of the task looks complete and verified.
- This is the mirror case of the destructive-interference sibling family (see
  [[same-meeting-review-sibling-prs-can-remove-your-tasks-target-mid-session]]): there, a sibling
  merging mid-session is a threat to re-diagnose around; here, a sibling merging mid-session is a
  positive precondition that unblocks work the task was always going to need — the common
  mechanism is the same (`git log`/`gh pr view` state can shift underneath a task between
  sessions), but the correct response is opposite (finish the newly-unblocked work vs. re-scope
  around newly-destroyed work).

## Connections to Existing Knowledge

- Mirror image of [[same-meeting-review-sibling-prs-can-remove-your-tasks-target-mid-session]].
- Related to the UPSTREAM-DEPENDENCY short-circuit in the TODO dispatch prompt, but inverted:
  that check exists to *stop* work when a hard predecessor hasn't landed; this pattern is about
  *resuming* deferred work once a predecessor lands mid-flight, without a task ever re-entering
  `todo` with fresh eyes to notice it.

## Actionable Takeaways

- When Step 0 finds an existing open PR whose body/comment names a specific other PR/task number
  as the reason part of the work was deferred, always re-check that named PR/task's live status
  before trusting the deferral — regardless of how old or fresh the comment looks.
- If it has merged since, re-fetch the base branch and confirm the artifact the deferral was
  waiting on now actually exists, then complete the deferred DoD item on the SAME branch (merge
  base into it, never rebase) rather than treating the task as already fully done.
