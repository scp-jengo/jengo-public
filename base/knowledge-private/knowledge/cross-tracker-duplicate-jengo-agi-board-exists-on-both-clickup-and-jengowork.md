---
title: Jengo AGI's own board exists on BOTH ClickUp and JengoWork — cross-tracker duplicate tickets for the identical feature
source: JengoWork task 584 / ClickUp task 869eh4k39, 2026-08-22
type: discovery
date_integrated: 2026-08-22
tags: [clickup, jengowork, duplicate-ticket, jengo-agi, orchestration]
relevance_to_jengo: prevents a wasted from-scratch re-implementation of an already-in-review feature when the same request gets filed independently on two different task trackers
---

# Cross-tracker duplicate: Jengo AGI board exists on both ClickUp and JengoWork

## Core Claims

1. The Jengo AGI project is tracked on TWO separate systems simultaneously: a ClickUp list
   ("Jengo AGI", list id `901216714958`, alphanumeric task IDs like `869eh4k39`) and a
   JengoWork board (`<internal-url>`, plain numeric task IDs like
   `584`). This is NOT a migration — both are live, both get real work items created on them
   independently, seemingly by the owner filing the same request twice without realizing a
   ticket already existed on the other system.
2. JengoWork task 584 ("Publish unit test results on a page in jengo-agi dashboard") and
   ClickUp task 869eh4k39 (identical title, word-for-word identical description) were the
   same feature request. 869eh4k39 was already deep into implementation — PR #81 merged
   the original dashboard, PR #102 fixed a reported bug, round 2 review found one more
   real gap (a redirect trailing-slash bug) — while 584 sat at `todo` with zero comments,
   looking completely untouched.
3. None of the existing SIBLING-DUPLICATE detection heuristics in the TODO dispatch prompt
   (comment scan, `gh pr list --search <taskId>`, topic-keyword PR search, `git worktree
   list` grep, even the cross-tracker board scan in item 5f) check the OTHER TRACKER at all
   — they all operate within a single system (either ClickUp OR JengoWork), assuming a task's
   siblings live on the same board/tracker it does. A task dispatched from JengoWork never
   gets checked against ClickUp, and vice versa.

## Key Concepts

- **Cross-tracker duplicate**: a request filed as a genuinely new ticket on tracker B when
  an active (possibly deep-in-review) ticket for the identical feature already exists on
  tracker A. Distinct from a same-tracker duplicate (covered by 5d/5f) because none of the
  ID/keyword/worktree searches that catch same-tracker duplicates ever fire across trackers
  — the search space itself is wrong, not just the search terms.
- **Detection signal that worked here**: persistent memory (`MEMORY.md`) already held an
  entry for the ClickUp-side task (`jengo-agi-test-results-869eh4k39-pr102-review.md`)
  whose title matched the JengoWork task's title closely enough to recognize on sight. This
  is currently the ONLY mechanism that catches this class of duplicate — there is no
  structural cross-tracker search step in the dispatch prompt itself.

## Key Relations

- JengoWork task ID format (plain numeric, e.g. `584`) vs ClickUp task ID format
  (alphanumeric, e.g. `869eh4k39`) is a reliable tracker fingerprint — no lookup needed to
  tell which system a given ID string belongs to.
- A `GET /api/v2/task/<id>` call against the WRONG tracker's API host returns an HTML SPA
  shell (200 OK, not a JSON 404) rather than an error — this is the same
  "silent-wrong-response" trap documented elsewhere for other API mismatches; always check
  the JSON `id`/`status` fields exist before trusting a fetch answered the question asked.

## Architecture / Mechanism

Given a TODO task with zero comments and no worktree/PR match found through all the
same-tracker checks: before concluding the work is genuinely untouched, do ONE title-search
against the OTHER tracker for the exact task title (or its most distinctive noun phrase):
- If dispatched from JengoWork (numeric ID): search ClickUp
  (`GET https://api.clickup.com/api/v2/team/<team_id>/task?...` or search the specific
  project's list if known) for a task with a matching or near-identical title.
- If dispatched from ClickUp (alphanumeric ID): search JengoWork
  (`GET <internal-url><listId>/task`) the same way.
This is cheap (one extra list-scan call) relative to the cost of a full duplicate
implementation pass, and the "Jengo AGI" project is the highest-risk case since it is the
one project actually tracked on both systems today.

## Implications for Jengo

When a TODO dispatch lands on a jengo-agi task (or any project later found to be tracked on
both systems) with zero comments and no local evidence of prior work, add a cross-tracker
title search as a cheap extra check before treating the task as a fresh, from-scratch
implementation — this is exactly the situation the existing SIBLING-DUPLICATE detection
family (items 5d-5f in `BuildTodoTaskPrompt`) was designed to prevent, just missing this one
axis (tracker identity) that none of them check.

## Connections to Existing Knowledge

- [[cross-task-tracker-sibling-duplicate]] — same family of bug (a duplicate ticket whose
  sibling's resolution never propagates back), one dimension wider (tracker, not just board).
- Relates to the JengoWork status-gate and comment/description mojibake gotchas already
  documented for this tracker — JengoWork and ClickUp are increasingly interchangeable
  surfaces for the same underlying work, which is exactly why a duplicate across them is
  easy to create and easy to miss.

## Actionable Takeaways

1. Before implementing a from-scratch-looking jengo-agi TODO task, do one title-search
   against the other tracker.
2. When such a duplicate is found and the sibling ticket already has real work in flight,
   do NOT re-implement — fix whatever the sibling's live review state still needs (in this
   case, one flagged review comment), then route BOTH tickets' status to match the sibling's
   resulting state and cross-link them in a comment on each.
3. Consider proposing to the owner that jengo-agi's own work be tracked on exactly one system
   going forward, to remove this failure mode at the source rather than just detecting it.

## Update 2026-08-22 (same day, REVIEW dispatch on 584 itself) — takeaway #2's "route to the sibling's state" hits the JengoWork lane gate

A later REVIEW-dispatch session landed on JengoWork task 584 itself (still sitting at `review`,
the TODO session's own "closing this out as a duplicate" comment never actually changed status).
Re-verified live: ClickUp 869eh4k39 is still at `review` (PR #102 open/mergeable, PR #104 merged
separately for the wider-scope follow-up), so "match the sibling's resulting state" doesn't even
apply cleanly here — the sibling itself hasn't reached a terminal state yet. Semantically the
correct terminal status for the JengoWork-side ticket, being a bare duplicate with no PR of its
own, is `obsolete` — but `PUT status=obsolete` is rejected by the same human-owned lane gate as
`done`/`closed` (see [[jengowork-agent-testing-lane-gate-blocks-status-put-globally]]'s
2026-08-22 update — `obsolete`/`archive` map to `LaneKind.Done`/`LaneKind.Closed` in
`BoardsController.cs`'s swimlane template, confirmed via source + a live rejected PUT). Fell back
to `feedback` (agent-reachable, genuinely transitions the task off `review`) and named the exact
blocker in the comment so a human can promote it to `obsolete` directly.

**Refined takeaway #2:** "route BOTH tickets' status to match the sibling's resulting state" only
holds when that resulting state is itself agent-reachable on the ticket being closed. For a
JengoWork-side duplicate of a still-open ClickUp ticket, the two currently only ever converge at
`feedback`/`review` (both `LaneKind.Review`) — reaching a true `obsolete`/`done`/`closed` mirror
requires a human step on the JengoWork side regardless of the ClickUp sibling's own state.
