---
title: TaskManager 5846 - WaitingLaneApiTests red because PR #480's condition auto-advance carries a resumed task on; quoted the test-only fix (EUR 40), the rule change left as an unpriced option B
source: JengoWork task 5846 (board 3, TaskManager), TODO-labelled dispatch at `quotation backlog`, 2026-10-20
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, quotation, quoted-cost, auto-advance, condition-based-auto-advance, waiting-lane, test-seed, scope-split]
relevance_to_jengo: the session that builds 5846 after approval; any quotation pass where a human's later comment widens a narrow ticket into a product decision
---

# 5846 - what the quote covers and why the scope was split

## Dispatch
TODO-labelled prompt, live status `quotation backlog` (the owner's ChatGPT connector moved it refinement backlog -> refinement ready, the Ready lane hopped it on).
Same trap and same pass as [[taskmanager-quotation-lane-pass-how-to-quote-eur-20-per-effort-point-492-passwordmanager-startup-patches-not-ef-migrations]]
and [[taskmanager-5670-quotation-backlog-dispatch-on-already-shipped-task-requote-after-human-effort-edit-flag-planned-reimplementation-risk]]:
`PUT {"effort":2,"quoted_cost":40}` (quote v1 valid, effort unchanged so nothing went stale), comment first with the `**What I need from you:**` line, then
`PUT status=quotation approval` (200, no err/gate). No worktree, no PR, no code, implementation_confidence untouched.

## The facts a builder needs (taskmanager origin/develop 73fd6199)
- Cause: `ConditionBasedAutoAdvance.EvaluateEntryAsync` (PR #480, task 5453) advances a task entering `todo` whose implementation_confidence is already >= threshold,
  then straight on through `review` to `deployment` when review_confidence is also >= 80. The Waiting resume (`WaitingLane.cs`, PR #441) is correct; it does land in the
  captured pre-waiting lane first. Test symptom `expected 15 / actual 19` is a lane-id delta (todo vs deployment).
- `WaitingLaneApiTests.SeedAsync` (line ~63) seeds every task at intent/implementation/review confidence 90 to pass the score gates, so every seeded task is "already done".
  15 test files seed `implementationConfidence: 90` - that is the wider red cluster (sprint lifecycle/management/timebox, plan-blocked, board mode, workflow action zones).
- Option A (quoted, effort 2): seed the waiting task without implementation/review confidence so it rests in `todo` + one test pinning the carry-on for an already-met task.
  The 5459 back-step guard only protects back-steps; sideways/forward entries (sprint start, waiting resume) are carried on by design of #480.
- Option B (NOT quoted, effort 5-8 suggested): change the rule so a task advances only if its confidence was set after its last entry into that stage. That is the owner's
  19-10 bisect "Beslispunt"; it touches shared code and the ~25-30 other red tests.

## Why the split is worth copying
The task text names two tests; a later human comment (the bisect) widened it to a product decision with a 30-test blast radius. Pricing the literal Done-when and putting the wider
option in the ask line as a separate, differently priced task keeps the quote honest and lets the human choose, instead of silently quoting 5-8 or silently ignoring the comment.
I did not re-run the tests on the current develop head; the estimate rests on the earlier 6/6-green throwaway edit (0195f81, includes the #520 whitelist fix) and the bisect.
Same lesson as 5819: a helper keyed to a shared vocabulary ([[taskmanager-5819-phase3-e2e-red-was-stagelane-vocabulary-reuse-plus-board3-merged-review-ends-in-feedback-deploy-wait]]).
