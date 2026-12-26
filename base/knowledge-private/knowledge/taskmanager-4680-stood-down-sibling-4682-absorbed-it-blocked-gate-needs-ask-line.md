---
title: Task 4680 stood down - the umbrella E2E task (4682) was told to absorb it, and `blocked` still needs the one-line ask
source: Task 4680 (TaskManager board 3, TODO dispatch, run-5d2ae9028091), 2026-10-14
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, jengowork, duplicate-ticket, umbrella-task, blocked-gate, input-summary, phase3, quotation]
relevance_to_jengo: extends the DIFFERENT-ID DUPLICATE TICKET / ACTIVE-WIP rule (item 4f of the TODO prompt) with the case where the duplicate is a human-directed absorption by an umbrella task, and records that moving to `blocked` is itself a gated move.
---

# 4680 was dispatched while 4682 was already told to build it

## What happened

- 4680 (quote validity + versioning, Phase 3) sat `blocked` on 4365/4367. the owner unblocked it ("you handle it in the way you see best fit", comment 24437) and the orchestrator dispatched a TODO session.
- 63 seconds earlier, on 4682 (the Phase 3 end-to-end gate), the owner had written "please resolve these other tasks as part of this task" (comment 24434). That session opened draft PR #368 whose body says it resolves 4680 as part of itself, and was writing the same design within minutes (quote basis stored with the quote, `RefinementResultExit` for the 4679 gap).
- Neither task's comment list mentioned the other until the 4682 session posted "Started". My own Step 0 checks (own-ID PR search, own-ID worktree grep, topic-keyword PR search) found nothing; what exposed it was `git worktree list` showing a `feature/4682-phase3-e2e-quotation-validity` branch whose NAME carried the topic word, then `gh pr view` on the sibling PR and `git diff HEAD` in its worktree (uncommitted Entities.cs / Program.cs edits = live work).

## Decision

Stood down instead of racing: closed my own draft PR (#369, plan commit only), removed the worktree and local branch, left a hand-over note on #368, commented on 4680, set `blocked`. A second implementation of the same schema change would have collided on `Entities.cs`, `Program.cs`, `RefinementReuse.cs` and the test suites, and the human had already said which task should deliver it.

## The gate the prompt does not mention

Moving to `blocked` returned HTTP 200 with a body `{"gate":"input_summary","missing":["input_summary"],...}` and the status did NOT change: the server treats `blocked` as a human-input lane (task 5426), so the newest comment must start with `**What I need from you:** <one sentence, max 120 chars>`. Rule 4f says "set status to `blocked` (not `needs input`) - nothing is needed from a human", which reads as if no ask is needed. Write the ask as a confirmation ("Confirm 4682's PR #368 should deliver this task; I stood down to avoid two builds."), post it as its own comment, then retry the PUT once; read the body, not the status code (the first PUT looked like silence because the body had no `status` key).

## Landscape facts worth keeping (valid 2026-10-14)

- 4365 (commercial refinement) is `obsolete`; its unmerged draft PR #269 / worktree `C:\projects\taskmanager-4365` holds a ~3.5k-line estimate/quote model (`CommercialEstimate`, `Quote` with `SpecHash`, supersede lifecycle, `QuoteEvent`). Decision comment 22394 on 4365: the lane/gate half is live via #5257, the estimate/versioning half is 4680's scope, built on `WorkItem.QuotedCost`.
- 4367 (pricing engine) is `done` but lives in jengo-commerce (PR #15); nothing in TaskManager calls it. The only pricing input on develop is `BillingEstimate` (4374 bridge).
- Canonical quote order = #5257 (`refined -> quotation backlog -> quotation approval -> planned`, `quotation approval -> planned` is human_only); the Phase 3 `quotation` lane is the opt-in alternative and no template carries it.
- `RefinementTransitionGraph.EnterFence` forbids entering `needs input` from any lane outside its five, so the 5257 quotation lanes cannot request Needs Input on a board that also has a `refinement` lane until they are exempted (AC5 of 4680).
- `AppDbContext.SaveChanges` already hooks `EffortRevision`; it is the one place every write path ends, so event-driven staleness belongs there, with a computed check on read for `ExecuteUpdate` writes.

## How to apply

1. When a task is the BLOCKER of an umbrella/E2E task, read the umbrella's newest comments and `gh pr list --state open --json number,title,headRefName,body` (body text, not just title) before allocating a worktree; "resolve these other tasks as part of this task" means the umbrella owns the blocker's scope.
2. A sibling's worktree with uncommitted `Models/Entities.cs` edits is live work; do not start a parallel schema change.
3. If you stand down, leave the sibling the findings (PR comment, not a task comment) so the analysis is not lost.

Related: [[duplicate-ticket-different-id-active-wip-worktree-full-listing-scan]], [[duplicate-ticket-different-id-race-14s-apart-1674-1675]], [[taskmanager-5415-pr367-default-lanes-edited-in-place-never-reach-seeded-template-and-kind-none-lane-has-no-stage]]
