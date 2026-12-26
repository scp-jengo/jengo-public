---
title: Duplicate ClickUp ticket under an entirely different task ID, caught only by scanning the full worktree list (not grepping for this task's own ID)
source: Task 869ehcz96 (a client-platform, "test adding modifying and removing ownerships"), 2026-08-12
type: pattern
date_integrated: 2026-08-12
tags: [clickup, duplicate-ticket, worktree, structural-cross-check, a client-platform, todo-flow]
relevance_to_jengo: extends the Step 0 STRUCTURAL CROSS-CHECK (item 4 in BuildTodoTaskPrompt) — that check tells the agent to grep `git worktree list` for its OWN task ID, which structurally cannot find a duplicate ticket that shares no ID substring, no branch-name convention, and no PR at all with the task being worked
---

# Duplicate ticket, different ID, caught only by an unfiltered worktree scan

## Core Claim
A ClickUp task can be a near-duplicate of another task that exists under a **completely unrelated ID string** — not a near-identical ID (contrast [[duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task]], where the IDs differ by a couple of characters and a substring grep still catches it). When the duplicate has zero comments, zero PRs (open or merged, any state), and its sibling's branch name embeds only the *sibling's* task ID, every existing Step 0 duplicate-detection source — comment scan, `gh pr list --search <thisTaskId>`, topic-keyword PR search, and the STRUCTURAL CROSS-CHECK's own documented method ("grep for the task ID in the path/branch name") — returns empty. The only thing that surfaces it is reading the **full, unfiltered** `git worktree list` output and recognizing a topically-matching branch name by eye.

## Concrete Case (2026-08-12)
- Task `869ehcz96` ("test adding modifying and removing ownerships"), a client Insights, created by the owner at `1786559301255`, plain prose, no `[MANUAL TEST]` marker, assigned to three human teammates.
- Task `869ehd33b` ("[MANUAL TEST + FIX] Ownership tab: change proposals must clearly list added/modified/removed owners"), created by the **same author 21 minutes later** (`1786560526780`), unassigned, far more detailed — explicit "Requirements (as dictated in the meeting 2026-08-12)", "Done when" checklist, and the same example change link (`d1b005ae-...`) that both tasks implicitly describe.
- All of Step 0's sources 1–3 (comment scan, `gh pr list --search 869ehcz96`, topic search for "ownership") returned empty/nothing — because the real work was happening on branch `fix/869ehd33b-ownership-change-diff`, a task ID with zero textual overlap with `869ehcz96`.
- `git worktree list` (unfiltered, eyeballing all ~9 entries) showed `C:/projects/a client-platform-869ehd33b [fix/869ehd33b-ownership-change-diff]` — recognizable only by the topic word "ownership" in the branch name, not by any ID match.
- The worktree was **live**: two consecutive `git status` calls a few minutes apart showed different states (first: 7 commits behind + 1 uncommitted file; second: 2 commits ahead + clean, then a `version.js` build artifact dirtying again) — direct evidence of a concurrent session actively committing (`wip: ownership/event/maintenance change-diff rendering fixes [869ehd33b]`) in real time, not a stale abandoned branch.
- Resolution: did not touch the sibling's worktree, did not implement a competing fix. Posted one comment on `869ehcz96` naming the duplicate, its more-detailed sibling, and the in-progress branch; set status to `blocked` (the closest fit — not `needs input`, since no info is needed from a human to unblock, and not a silent exit, since a human should eventually confirm/close the duplicate).

## Why the Existing Check Structurally Misses This
The STRUCTURAL CROSS-CHECK (`Services/AgentCoordinator.cs`, item 4 of the Step 0 protocol) instructs: *"run `git worktree list` ... and grep for the task ID in the path/branch name."* That instruction is correct for its designed case (the SAME task's own prior-session work, whose worktree/branch was named for the SAME task ID). It is silent on the case where the duplicate lives under a **different** ClickUp ticket entirely — grepping for `869ehcz96` against a worktree list containing only `869ehd33b`-named entries returns nothing, by construction. The only way to catch it is to abandon the grep-by-ID shortcut and read the raw, full listing for a topically-recognizable branch name — cheap (one command, already run), but easy to skip if the agent trusts the documented "grep for the task ID" method literally and stops there.

## Distinguishing Signal: Bulk-Created Near-Duplicate Tickets From the Same Meeting
Both tickets referenced "the meeting 2026-08-12" and the same example change. This is the same root cause as [[refinement-identical-twin-duplicate-tickets]] (bulk-imported backlog twins) but surfacing at TODO/implementation time instead of refinement time, and with a materially different body (the later ticket added structure, a checklist, and named a concrete example) rather than a byte-identical twin. **Same creator, short time gap (minutes to low tens of minutes), overlapping requirements language** is the signal to check for this even when the ID strings share nothing.

## Implications for Jengo
- When Step 0's ID-scoped duplicate checks (comment scan, `gh pr list --search <taskId>`, topic-keyword PR search, and the STRUCTURAL CROSS-CHECK's grep-by-ID) all return empty, **do not conclude "genuinely untouched."** Read the full `git worktree list` output once, unfiltered, and scan branch names for the task's own topic words (not its ID) before allocating a new worktree — especially on a task framed as a broad "test X" / "audit X" ask, since those are exactly the shape the owner re-creates with more detail shortly after the first pass.
- Two consecutive `git status` calls on the SAME worktree returning different ahead/behind or dirty/clean states, seconds to minutes apart, is itself diagnostic: it means a concurrent session is mid-flight right now. Treat that as a hard stop on touching that worktree — do not check it out, do not push to it, do not read its uncommitted diff as "final."
- For the routing decision once a same-scope, different-ID, in-progress sibling is found: `blocked` (not `needs input`) is the right status when nothing is actually required *from a human* to unblock progress — the blocker is "another task already covers this and is being actively worked," which resolves on its own once the sibling ships. Reserve `needs input` for genuine human-decision blockers.

## Connections to Existing Knowledge
- [[gh-pr-list-open-state-false-empty-crosscheck-worktree]] — the original STRUCTURAL CROSS-CHECK case this extends (same task ID, PR search silently empty).
- [[duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task]] — sibling failure mode where the IDs differ by only a couple characters and a substring grep still works; this doc's case has zero ID overlap at all.
- [[refinement-identical-twin-duplicate-tickets]] — the refinement-phase version of the same "bulk/rapid duplicate ticket creation" root cause.
- [[wip-branch-duplicates-not-yet-merged-sibling-pr-mechanism]] — adjacent: a sibling's *prerequisite mechanism* gets independently reimplemented; this doc's case is the sibling's *entire task* being independently reimplemented under a second ticket.

## Actionable Takeaways
1. Update `BuildTodoTaskPrompt`'s STRUCTURAL CROSS-CHECK (item 4) to instruct reading the full unfiltered `git worktree list` output for topically-matching branch names, not only grepping for the current task's own ID.
2. When a same-scope sibling worktree is found with no PR and active/changing git state, do not touch it — post a duplicate-notice comment on the current (usually earlier-created, less-detailed) ticket and set status to `blocked`, citing the sibling task ID and branch name as the blocker.
