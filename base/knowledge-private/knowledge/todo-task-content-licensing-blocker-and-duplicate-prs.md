---
title: TODO tasks keep re-firing despite prior NEEDS-INPUT recommendations, and duplicate open PRs accumulate
source: task 869chbht7 — Hogan Development Survey (HDS) personality test, 2026-04-18
type: pattern
date_integrated: 2026-04-18
tags: [orchestration, jengo-agi, todo-loop, licensing, content-copyright, duplicate-prs, personality-test]
relevance_to_jengo: Extends the orchestrator-review-requeue-loop finding to TODO tasks. Content-spec tasks whose description demands copyrighted material (HDS, MMPI, Myers-Briggs authentic items) are structurally blockable on licensing — agents cannot resolve them, yet the orchestrator keeps dispatching fresh sessions. Meanwhile each session tends to open its own PR, creating duplicate-PR drift on the same task.
---

# TODO-loop + duplicate-PR pattern for copyright-blocked content tasks

## Core Claims

1. The orchestrator re-queue loop (`knowledge/orchestrator-review-status-reque-loop.md`)
   is not limited to evaluate-merge tasks at `review`. TODO tasks whose prior agents
   correctly recommended `needs input` also get re-dispatched as fresh TODO work,
   because nothing moved them out of `todo`.
2. When the task description demands authentic content from a commercially-licensed
   instrument (Hogan Development Survey, MMPI, MBTI, 16PF, NEO-PI-R, etc.), agents
   cannot fulfil the quantity target without IP infringement. The correct outcome
   is a licensing decision by the user, not another agent session.
3. Each re-dispatch tends to produce its own PR rather than finding the prior agents'
   PRs, because branch naming is not deterministic across sessions (e.g. PR #31
   `agent-017-hogan-hds-proper-content` vs PR #39 `feature/hogan-development-survey-hds`
   — two competing open PRs on the same task, both attempting the same axis-name fix,
   neither addressing the 168-question gap).
4. Observed on 869chbht7: 3rd session on a task where sessions 1 and 2 each posted
   near-identical "PARTIALLY IMPLEMENTED — recommend NEEDS INPUT" verifications, and
   two prior sessions each opened their own PR (still open, uncoordinated).

## Mechanism

- `BuildTodoTaskPrompt` Step 0.a already has a duplicate-invocation short-circuit for
  "already-shipped" confirmations (evaluate-merge loop fix). It does NOT short-circuit
  on "NEEDS INPUT recommended by prior agents" or "licensing-blocker flagged".
- The task stays in `todo` because no agent took the final action of moving it to
  `needs input` — each just recommended it. The orchestrator re-polls `todo` and fires
  again.
- PR search by task-ID via `gh pr list --search "<task_id>"` fails when branch/PR
  bodies don't contain the task ID. Fallback search by topic keyword
  (e.g. "hogan hds") catches them.

## Implications for Jengo

- TODO-prompt Step 0.a should also short-circuit when ≥2 prior agents recommended
  `needs input` or flagged an external blocker (licensing, legal, pricing) AND the
  task is still at `todo`. In that case: post ONE consolidating comment (not a third
  verification), execute the status change to `needs input`, and exit. This breaks
  the loop at the task level instead of relying on the user to action prior
  recommendations.
- PR-search in Step 0.b should include a **topic-keyword fallback**: if the task-ID
  search returns empty, grep open PRs by the main noun from the task title (first
  non-stopword token, e.g. "hogan") before concluding "no open PR exists".
- Content-licensing pre-flight: when the task description names an instrument by
  proprietary brand (Hogan, MMPI, 16PF, Myers-Briggs, DISC, Predictive Index) and
  demands a specific question count, the prompt should prompt the user for a
  licensing decision in the description itself — not wait for the 3rd agent to
  raise it.

## Related Patterns

- `knowledge/orchestrator-review-status-reque-loop.md` — same mechanism class, applied
  to evaluate-merge tasks at `review`. This doc generalizes the pattern to TODO tasks
  with external blockers.
- Memory `feedback_orchestrator_review_requeue_loop.md` — loop-breaker for
  already-shipped evaluate-merge. This session shows a parallel loop-breaker is needed
  for TODO + licensing-blocker.
- Memory `feedback_audit_tasks_are_findings_plus_backlog.md` — analogous shape: don't
  bundle everything into one PR when the task is structurally not closeable in one pass.

## Concrete Actions Taken This Session

1. Did NOT create a 3rd PR on 869chbht7. Two open competing PRs (#31, #39) already
   address the axis-name subset.
2. Posted ONE synthesizing comment listing both PRs, recommending user pick one, and
   identifying the 168-question gap as explicitly licensing-blocked.
3. Moved task from `todo` to `needs input` — the loop-breaking action prior sessions
   recommended but never executed.

## Open Questions

- Should the orchestrator auto-move tasks to `needs input` when the TODO agent's final
  report explicitly recommends it? Currently these recommendations die on the vine.
- Do the two competing PRs (#31, #39) both need rebase/close? This session leaves them
  in place per "destructive actions on shared state require user confirmation".
- For copyright-constrained instruments, should the refinement stage flag licensing
  up-front as a required custom field on the ClickUp task?
