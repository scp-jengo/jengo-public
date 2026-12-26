---
title: jengo-agi's shared CreateTaskAsync has no score fields (3 call sites affected); backlog-to-refined auto-advance on description+value+effort PUT is not reliable
source: refinement session, task 2585, 2026-09-06
type: discovery
date_integrated: 2026-09-06
tags: [jengo-agi, jengowork, clickup-refinement, experiment-gate, task-creation]
relevance_to_jengo: root-cause detail for a recurring class of bug (autonomous agents flooding the todo lane with unscored tasks) plus a correction to a previously-assumed-reliable JengoWork server behavior
---

# CreateTaskAsync has no score fields; auto-advance is inconsistent

## Core Claims

1. `JengoWorkMonitor.CreateTaskAsync` (jengo-agi/Services/JengoWorkMonitor.cs:96-128) hardcodes `status = "todo"` as its default parameter and posts only `{name, description, status}` — it has never had value/effort/intent_confidence fields, for any caller.
2. There are exactly THREE call sites, all with the identical bug (one task per finding, no scores, status=todo, no dedupe beyond a persisted "already flagged" set that only prevents re-flagging the identical item twice):
   - `ExperimentGateSchedulerService.RunDueGateAsync` (Services/ExperimentGateSchedulerService.cs:144-169, :186) — one task per unproposed harness commit, and one per stale proposal nag.
   - `KnowledgeGraphSchedulerService.FlagNewContradictionsAsync` (Services/KnowledgeGraphSchedulerService.cs:161-187) — one task per contradiction. This third instance was not named in the original incident (task 1819/2538) or in task 2585's acceptance criteria, which only named the experiment-gate scanner and the SEO-visibility mission.
3. The JengoWork "PUT description+value+effort while status=backlog auto-advances to refined with no status field needed" behavior (documented from task 392, referenced in the standard refinement dispatch prompt) did NOT occur on task 2585 (2026-09-06): after PUTting description+value=8+effort=5+intent_confidence=90 in one call, a re-GET showed status still `backlog`. A separate explicit `PUT {"status":"refined"}` was required and worked immediately. This is the same server, same API shape, roughly 6 weeks after the 392 observation — the auto-advance is not a dependable mechanism and every refinement pass must re-GET and explicitly PUT status rather than assuming the combined PUT already moved it.

## Implications for Jengo

- A future fix to `CreateTaskAsync`'s signature (adding optional value/effort/intentConfidence params) should update all three call sites, not just the two named in task 2585 — or at minimum, a follow-up task should be filed for `KnowledgeGraphSchedulerService` once the shared helper exists, since the fix cost is then near-zero.
- Refinement sessions should not skip the explicit status PUT + re-GET verification step on the assumption that the combined description+value+effort PUT already advanced the task — that assumption is unreliable, not just theoretically fallible.

## Connections to Existing Knowledge

- `jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392.md` — the original (positive) observation this note partially contradicts; the two together show the behavior is inconsistent, not simply "confirmed working."
- Sibling incident write-up: `experiment-gate-task-races-own-bulk-consolidation-1819.md`.

## Actionable Takeaways

- Do not rely on auto-advance; always re-GET after any description/value/effort PUT during refinement and issue an explicit status PUT if still not at the target lane.
- When jengo-agi's `CreateTaskAsync` gets its scoring-params fix (task 2585), grep for all callers before closing the task — a fix scoped to only the two originally-reported call sites will leave a known-identical third bug in place.
