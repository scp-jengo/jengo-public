---
title: A downstream consumer's own fallback branch can silently undo an upstream single-source-of-truth fix
source: jengo-agi task 1630 (Cycling-links 404 fallback), follow-up to task 1530 / PR #148
type: pattern
date_integrated: 2026-09-06
tags: [code-review, refactoring, fallback-logic, jengo-agi, cycling-resolver]
relevance_to_jengo: jengo-agi's own orchestration code is a repeat offender for this shape of bug — worth a standing review habit, not just a one-off fix.
---

## What happened

PR #148 (task 1530) centralized "what's the clickable URL for a cycling loop-tracking
entry" into one function, `OrchestrationService.ResolveTaskUrl(taskId, storedUrl)`:
stored/dispatch-time URL → derived `app.clickup.com` link for lettered (ClickUp) ids →
`""` for legacy numeric (JengoWork) ids with no backfilled URL yet. `GetCyclingTasks()`
runs every entry through it before building a `CyclingTaskInfo`, so by the time that
record exists, `.Url` is already the final, correct answer — including the deliberate
empty string for the not-yet-resolvable case.

`CyclingResolverService.FormatCyclingTasks` — a *different* consumer of that same
`CyclingTaskInfo.Url` field, written to feed the cycling-resolver prompt — kept its own
independent fallback: `!string.IsNullOrEmpty(t.Url) ? t.Url : $"https://app.clickup.com/t/{t.TaskId}"`.
That one-liner assumed an empty `Url` always means "lettered id nobody bothered to derive
a link for yet" (safe to backfill with the ClickUp pattern) and never considered "numeric
id whose empty `Url` is the CORRECT, deliberate answer" (unsafe — 404s). The two
fallbacks were reasonable in isolation but incompatible once #148 changed what "empty"
means for the shared field. A closed, superseded sibling PR (#123) had chased the exact
same symptom via a different mechanism (unconditionally routing digit ids to the
JengoWork URL rather than resolving through the shared helper) and was correctly
abandoned once #148's more general fix landed — but #148 never grepped for *other* raw
consumers of the field it had just made meaningful-when-empty, so the sibling call site
kept the bug alive under a fresh task number.

## The general pattern

When a fix changes what a **shared field's "unset" value means** (empty string now means
"deliberately not resolved" rather than "not yet computed, apply your own default"), grep
for every other reader of that field, not just the call site the bug report named. A
downstream branch with `!string.IsNullOrEmpty(x) ? x : <default>` is exactly the shape
that silently reverts an upstream fix: it treats the sentinel value as an invitation to
re-derive its own — possibly stale or plain wrong — answer, instead of trusting that the
producer already made the right call.

Concretely, before landing a "resolve this field once, upstream" refactor:
```
grep -rn "\.Url\b" --include=*.cs Services/   # or whatever the shared field's name is
```
and check every hit that isn't the producer for a `IsNullOrEmpty(...) ? ... : <fallback>`
shape. Each one is a candidate for silently re-breaking the exact case the refactor was
meant to fix.

## Reuse

Related to [[jengo-agi-stream-json-stdout-format-change-cross-consumer-check-1013]] (same
underlying principle — a producer-side format/semantics change requires an explicit sweep
of every consumer, not just the one call site that prompted the change). Apply this check
any time a PR's own description says "centralize X" or "resolve Y once" — the review
checklist for that class of PR should include "grep for other readers of the field with
their own fallback logic", not just "does the new helper look correct".
