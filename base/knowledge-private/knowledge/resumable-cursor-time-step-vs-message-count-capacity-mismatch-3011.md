---
title: Resumable cursor advancing by a fixed time unit silently skips work when real capacity is bounded by a different unit
source: JengoWork task 3011 (JengoMail, BriefingService catch-up cursor), review round 2, 2026-09-10
type: pattern
date_integrated: 2026-09-10
tags: [cursor-design, batch-processing, rate-limiting, correctness-bug, code-review]
relevance_to_jengo: recurring shape across any Jengo-built resumable batch/backlog-catchup feature (mail triage, content backfills, migration batches) that pairs a calendar/count-based "how far to advance" step with a separate, tighter per-run processing cap
---

# Resumable cursor: time-step advance vs. count-bound processing capacity

## Core Claims

1. A resumable cursor that advances by a FIXED unit per run (e.g. "move back 14 days") is only safe when that unit reliably bounds the actual amount of work done each run.
2. When the real per-run processing capacity is bounded by a DIFFERENT unit (e.g. "process ~30 messages," itself constrained by an unrelated resource like a tool-call budget), the two units can diverge arbitrarily on dense data — and the cursor advance is what actually determines correctness (nothing is permanently skipped), not the processing cap (which only determines throughput).
3. The failure is silent: the cursor moves past work that was never done, and every future "how much is left" count is computed relative to the NEW cursor position, so the skipped mail structurally can never be counted or revisited again. No error, no exception, no log — the backlog just quietly stops shrinking to zero, contradicting the feature's own "empties out eventually" acceptance criterion.

## Key Concepts

- **Time-step cursor**: `BuildCatchUpInfoAsync` in `JengoMail.Api/Services/BriefingService.cs` stored a `Briefing:CatchUpCursor` date in a Settings table and moved it back `Briefing:CatchUp:DaysPerRun` (default 14) days every run, unconditionally, whenever any unread mail remained older than the cursor.
- **Count-bound capacity**: the actual triage work happens inside an LLM agent run capped at `AgentService.MaxToolIterations = 15`; the catch-up prompt section budgeted only 2-3 of those calls, informally capping real throughput at ~30 messages/account/run (`Briefing:CatchUp:MaxPerRun`).
- **The gap**: a 14-day window on a half-year-old backlog can easily hold hundreds of unread messages per account — far more than 30 can be triaged in one run — yet the cursor advanced the full 14 days regardless.

## Key Relations

- Cursor-advance-unit ≠ processing-capacity-unit ⇒ risk of silent permanent skip, proportional to how much the two units' actual magnitudes can diverge on real data.
- "Remaining count" computed strictly relative to the cursor position means once the cursor passes unprocessed data, that data is invisible to every future run — the bug is not just inefficiency, it's a correctness/data-loss-of-visibility bug.
- The fix generalizes: **the cursor should only ever advance as far as the run's real processing capacity was proven (by direct measurement) to cover** — not as far as a static per-run unit conversion assumes.

## Architecture / Mechanism

Fix shipped in PR #18 (`<github-org>/jengomail`): before committing to a cursor advance, measure the actual message COUNT within the candidate time window (one extra count query at the candidate boundary date), and shrink the day-step (halving, floor of 1 day) until that window's count fits within the per-run capacity (`maxPerRun * accounts.Count`). This guarantees:
- On a sparse backlog, behavior is unchanged (the full step still fits, so it still advances the full configured days-per-run — this is the case the original unit tests exercised, which is why they didn't catch the bug).
- On a dense backlog, the step shrinks automatically, all the way down to a 1-day floor if necessary, guaranteeing forward progress every run without ever advancing past a window nobody actually triaged.

The 1-day floor matters: even a worst-case day with more unread mail than the whole per-run cap still advances the cursor by 1 day (accepting that day's mail won't be *fully* covered this run), rather than stalling forever — the alternative (never advance until the window fits) risks the backlog never shrinking at all under sufficiently dense data.

## Implications for Jengo

- **When implementing ANY resumable/catch-up cursor for a rate-limited batch job, explicitly ask: what unit does the cursor advance in, and what unit actually bounds throughput? If they differ, the cursor step must be validated against measured volume in that OTHER unit before committing, not assumed safe from the configured step size alone.**
- This is a class of bug unit tests using a FIXED/constant delegate mock will not catch — a `countUnread` test double returning the same number regardless of the query's date parameter is blind to windowing bugs entirely, because "how many are in this window" and "how many are older than this cutoff" collapse to the same number. A regression test for this class of bug needs a mock whose return value is a genuine function of the query parameter (e.g. a simulated density curve), not a constant.
- Reviewers should look for this pattern anywhere a Settings-table/DB-persisted cursor advances "N days/items per run" next to a SEPARATE, independently-configured per-run processing cap sourced from a different constraint (tool-call budget, API rate limit, page-size limit).

## Connections to Existing Knowledge

- Sibling of the review-flow "REAL-PR-SMALL-GAP EXCEPTION" pattern (fix concrete reviewer-named gaps directly on the existing PR rather than re-implementing or blocking) — this bug was exactly that kind of concrete, file:line-cited, mechanical gap.
- Sibling of `[[copy-review-signoff-gate-merge-first-not-needs-input-3060]]`-class named-human-decision gates: this same task (3011) also carried a task-authored precondition explicitly naming the owner as the decider on whether to build this feature at all (given sibling task 3012's manual "deep sweep" button already merged and in `testing`) — routed to `needs input` rather than auto-merging, per the CRITICAL CORRECTION in the TODO-dispatch prompt (a human-named sign-off is a decision gate, not a risk-sizing exercise, regardless of how reversible or well-engineered the code fix itself is).

## Actionable Takeaways

- Before trusting a batch/cursor unit test suite as covering "does the cursor advance correctly," check whether its fake data-source delegates vary by the actual query parameter (date/offset/cursor) or return a constant — a constant-returning fake structurally cannot exercise a windowing/density bug.
- When two related but functionally overlapping ClickUp/JengoWork tasks exist (e.g. "automatic" vs. "manual" solutions to the same backlog problem), and one is a task-authored precondition naming a human decision-maker, don't let "the code fix is ready and low-risk" override that named decision — ship the fix to the branch/PR so it's ready either way, but route status to `needs input` for the actual go/no-go call once a sibling with overlapping scope has already progressed further (merged/testing) than the current task.
