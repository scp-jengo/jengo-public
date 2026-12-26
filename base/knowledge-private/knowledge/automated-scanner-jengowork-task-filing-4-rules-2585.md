---
title: Automated JengoWork-filing scanners must file refined+scored, deduped, batched tasks — never bare todo
source: JengoWork task 2585 (jengo-agi)
type: pattern
date_integrated: 2026-09-06
tags: [jengo-agi, jengowork, experiment-gate, seo-visibility, task-scoring, testability-seam]
relevance_to_jengo: Any current or future automated scanner (experiment-gate, SEO-visibility mission, KnowledgeGraphSchedulerService, and whatever comes next) that files JengoWork tasks from its own findings shares this exact failure mode and this exact fix.
---

# Automated scanners must file refined+scored, deduped, batched tasks — never bare todo

## Core Claims

1. `todo` is a human-prioritized queue — a human has already decided this is next. An agent
   *finding* a problem has not made that decision, and filing straight into `todo` skips the
   human entirely.
2. Unscored findings can't be triaged: without `value`/`effort`/`intent_confidence` a human
   (or a later agent) has no signal for whether a task is worth doing at all.
3. One-task-per-occurrence (one per commit, one per URL, one per contradiction) floods the
   board with near-duplicates of the same underlying finding — confirmed concretely: the
   experiment-gate scanner filed 35 near-identical `[experiment-gate]` tasks in a single day
   (task 2538 cleanup), because its per-commit loop had per-sha dedupe but no cross-commit
   batching.
4. The fix generalizes to exactly four rules any automated JengoWork-filing scanner must
   follow: (a) file in `refined`/`backlog`, never `todo`; (b) set value/effort/intent_confidence
   per finding (a fixed constant is only legitimate for a genuinely uniform, mechanical finding
   class); (c) dedupe against the FULL task history (`?include_closed=true`, no status filter)
   before creating anything; (d) batch same-finding-class occurrences into one rolling task,
   appending new evidence as bullets, rather than one task per occurrence.

## Key Concepts

- **Finding vs. decision**: a scanner produces a *finding* (something might be wrong/needed);
  moving it to `todo` is a *decision* (this is next). Conflating the two removes the human from
  the prioritization loop.
- **Finding class**: the granularity at which occurrences should be batched — e.g. "unproposed
  harness commits in repo X this run", not "commit sha Y". Two occurrences of the same finding
  class should become bullets on one task, not two tasks.
- **Fixed-constant scores are only valid for mechanical finding classes.** The experiment-gate's
  harness-commit flag is uniform enough (a missing `experiment_proposed` event is always the
  same tiny fix) to hardcode `value=3, effort=2, intent_confidence=95`. The SEO-visibility
  mission's findings are heterogeneous (a WAF block vs. a missing meta tag vs. a content gap) —
  those must be scored per-finding by the agent's own judgment, never copy-pasted.

## Architecture / Mechanism

`JengoWorkMonitor.CreateTaskAsync` gained three optional params
(`value`/`effort`/`intentConfidence`) that ride along in the same POST only when supplied — a
caller that passes none of them produces the exact same `{name, description, status}` wire
payload as before, so every pre-existing caller (KnowledgeGraphSchedulerService, the
experiment-gate nag loop) is unaffected by construction, not by convention.

The batching decision itself (find-existing-open-task vs. create-new, and what payload/shape
to use in each branch) was extracted into a pure, delegate-injected static method
(`ExperimentGateService.FlagUnproposedHarnessCommitsAsync`) rather than tested against the
live `JengoWorkMonitor`/`HttpClient`. This mirrors an existing seam already in this codebase —
`TaskScoreGateHandler` (task 1570) takes three delegates (status-PUT, score-PUT, comment-POST)
in its constructor for exactly the same reason: `JengoWorkMonitor` hardcodes `new HttpClient()`
internally with no test double, so anything that needs unit coverage of *decision logic*
against it should extract that logic behind delegates rather than trying to mock HTTP.

## Implications for Jengo

- Before wiring ANY new scanner (a future linter, a dependency-audit cron, a broken-link
  checker, whatever comes next) to create JengoWork tasks: check
  `jengo-system-private/skills/experiment-gate.md`'s "Rules for ANY automated scanner filing
  JengoWork tasks" section FIRST. It is written generically, not experiment-gate-specific.
- When a new scheduler service needs unit-testable decision logic against a service that
  wraps a live HTTP client with no injectable seam (JengoWorkMonitor, ClickUpMonitor): extract
  the decision as a pure/static method taking delegates, don't skip the test or try to mock
  HttpClient. `TaskScoreGateHandler` and `ExperimentGateService.FlagUnproposedHarnessCommitsAsync`
  are both reference implementations of this shape now.

## Connections to Existing Knowledge

- [[jengo-agi-testing-status-human-owned-no-dispatch-lane-1570]] (if present) — same underlying
  principle (human-owned lanes exist for a reason, agents must not bypass them) applied to a
  different lane (`testing` there, `todo` here).
- Sibling bug left deliberately unfixed: `KnowledgeGraphSchedulerService.FlagNewContradictionsAsync`
  has the identical one-per-item pattern (files one task per contradiction edge, no batching,
  no scores) — out of scope for task 2585 per its own technical notes, but the next session that
  touches contradiction-flagging should apply these same four rules there too.

## Actionable Takeaways

- Any future scanner PR should be reviewed against the four rules above as a checklist, the
  same way a security PR gets reviewed against OWASP top 10.
- If a review ever finds a scanner filing directly into `todo` with no scores, that is the same
  bug class as task 2585, not a new one — link back to this file rather than re-diagnosing from
  scratch.
