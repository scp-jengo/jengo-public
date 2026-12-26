---
title: Resumable date-boundary cursor advances past a window regardless of whether the window's backlog was actually cleared
source: JengoMail task 3011, PR #18 review, 2026-09-10
type: discovery
date_integrated: 2026-09-10
tags: [code-review, resumable-cursor, backlog-processing, jengomail]
relevance_to_jengo: review-time pattern to check on any "resumable multi-run catch-up" feature — the exact motivating scenario (a huge backlog) is the case most likely to trigger it
---

# Resumable date-boundary cursor advances past a window regardless of processing completeness

## Core Claims

1. A resumable multi-run "catch-up" design that (a) moves a persisted cursor backward in time by
   a fixed `daysPerRun` window each run, and (b) caps how much work a single run actually performs
   independently (a tool-call budget, a per-account item cap) via a DIFFERENT mechanism, has a
   structural gap: the cursor advances unconditionally whenever the window had ANY backlog, with
   no check that the run's bounded work actually cleared that whole window.
2. The next run's "how much is left" count is computed relative to the NEW cursor position only
   (`CountBefore(newCursor)`), so anything left un-processed inside the window that was just
   skipped past becomes permanently invisible to every future run — not delayed, PERMANENTLY
   excluded, since the boundary that would have surfaced it has already moved further into the past.
3. This is invisible to: (a) unit tests whose mocked "count remaining" delegate returns an
   arbitrary fixed number decoupled from what the bounded per-run work could realistically
   process, and (b) the PR's own doc comment/description, which can plausibly claim "stops once
   the backlog is empty" without ever exercising the case where per-run capacity < window content.
4. The bug is most likely to fire in exactly the scenario the feature was built for: a task whose
   whole premise is "a large backlog" is precisely where a per-run capacity cap (bounded by an
   unrelated resource — an LLM tool-call budget, an API rate limit) is most likely to be smaller
   than what a single date-window actually contains.

## Key Concepts

- **Date-boundary cursor**: state persisted as "everything before this date has been handled",
  advanced by a fixed period per run.
- **Per-run capacity cap**: a SEPARATE, usually smaller limit on how much work one run can
  actually do (here: an LLM agent's 15-tool-call budget, translated into "batch of ~30
  messages/account").
- The bug is the gap between these two: the cursor's semantics promise "before this date = done",
  but the capacity cap only guarantees "up to N items were touched", not "the whole window was
  cleared".

## Architecture / Mechanism

Confirmed instance (JengoMail `BriefingService.BuildCatchUpInfoAsync`):
```
cursor = persisted cursor ?? initialBoundary
remaining = CountUnreadBefore(cursor)      // cumulative count before cursor, current run
if remaining == 0: stop (cursor unchanged)
batchStart = cursor - daysPerRun           // e.g. 14 days further back
// prompt tells the calling LLM agent to touch "up to 30 messages/account" in [batchStart, cursor)
newCursor = batchStart                     // ALWAYS advances, regardless of how many of the
                                            // window's messages were actually touched
persist(newCursor)
```
Next run: `remaining = CountUnreadBefore(newCursor)` — this can no longer see anything in
`[batchStart, cursor)` at all, whether or not it was actually triaged, because the count's own
boundary has moved past it.

## Implications for Jengo

When reviewing (or designing) ANY feature shaped like "resumable cursor + per-run capacity cap
working off a backlog":
- Grep for where the cursor gets persisted/advanced, and check: is that advance conditioned on
  confirmation that the run's capacity actually covered the whole window, or does it advance
  unconditionally whenever the window had *some* backlog?
- Ask specifically: what happens when `window content > per-run capacity`? If the answer is
  "the excess is silently dropped from all future counts", that is a real correctness bug, not
  an edge case — especially when the very reason the feature exists is "there's a big backlog".
- A safer design increments the cursor by however much was actually confirmed processed (or
  re-checks "is remaining now 0 in the OLD window" before moving past it), rather than by a fixed
  time period.
- Also check for a second, cheaper-to-miss sibling bug in the same shape of task: a config key
  explicitly named in the Done-when/Technical notes (here, `Briefing:CatchUp:MaxPerRun`) that
  ends up only living in a doc comment / prompt string as a literal, never actually read from
  config anywhere — `grep` the whole PR branch for the literal key name before trusting a doc
  comment's claim that it's implemented.

## Connections to Existing Knowledge

- Sibling family to the numbered review-checklist items in the review dispatch prompt covering
  "idempotency gate keyed to record not action success" (JengoWork task 474) and "fail-open empty
  value used as ground truth in diff gate" (task 750) — all three are variants of "a persisted
  progress/gate marker advances/latches on a condition weaker than what it's supposed to certify".

## Actionable Takeaways

- Sent PR #18 (task 3011, jengomail) back to `todo` with two file:line findings: the cursor-advance
  gap (`BriefingService.cs:179-197`) and the missing `Briefing:CatchUp:MaxPerRun` config wiring
  (`BriefingService.cs:27,211`).
- For any future "resumable multi-day catch-up over a large backlog" task (in any repo), check
  this pattern proactively during refinement, not just review — it's cheap to design correctly
  (increment by confirmed-processed count, or re-verify the old window is empty before advancing)
  but expensive to fix after the fact since by the time it's noticed, backlog may already be
  silently orphaned in production.
