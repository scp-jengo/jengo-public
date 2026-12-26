---
title: Sibling ticket fixed the symptom, not the root architecture — not a duplicate
source: ClickUp task 869eapyh3 refinement session, 2026-07-28
type: pattern
date_integrated: 2026-07-28
tags: [clickup-refinement, jengo-agi, sibling-detection, rate-limiting, caching]
relevance_to_jengo: Jengo runs the clickup-refinement skill autonomously on every backlog ticket; this is a recurring sibling-overlap edge case the existing pitfall taxonomy (#10, #14, #15, #16) didn't quite cover.
---

# Sibling ticket fixed the symptom, not the root architecture

## Core Claims

1. Two ClickUp tickets can describe the exact same observable bug and still both be genuinely worth doing, because one fixes the symptom and the other asks for the underlying mechanism to change.
2. The sibling-scan check already mandatory in `clickup-refinement.md` (pitfall #10) correctly surfaces the sibling, but a shallow read of its title alone ("Fix task counts showing garbled character") can wrongly suggest the current ticket ("cache + periodically refresh counts") is now redundant.
3. The disambiguator is reading the sibling's own Done-when/Technical notes for what mechanism it actually shipped, then asking: does the current ticket's ask require a DIFFERENT mechanism the sibling never touched?

## Key Concepts

- **Symptom-level fix**: makes an existing failure mode less likely or more visibly distinct (retry/backoff, distinguishing a "failed fetch" from "zero" in the UI).
- **Root-architecture ask**: changes what triggers the request pattern in the first place (e.g., stop live-fetching on every page load; cache + background-refresh instead).
- A symptom-level fix reduces the frequency/visibility of a problem; a root-architecture fix removes the underlying cause. Both can be real, non-overlapping work items against the same reported bug.

## Key Relations

- Sibling ticket 869e8t1rw (PR #49, `testing`) added a `SemaphoreSlim`-based concurrency cap and 429-aware retry/backoff to `ClickUpMonitor.FetchStatusCountWithRetryAsync` in `jengo-agi`.
- That fix reduces (does not eliminate) the ~120-130-request live burst per Pipeline-tab load, and makes a genuine failure visually distinct from a zero count.
- Current ticket 869eapyh3 asks for a cache + periodic `BackgroundService` refresh (matching the reusable per-project-managed-feature template already documented in pitfall #174) — a different mechanism, confirmed genuinely unbuilt (no `IMemoryCache`/cache dictionary anywhere in `ClickUpMonitor.cs`).

## Architecture / Mechanism

Detection procedure used this session:
1. Run the standard sibling scan (list-level `GET`, filter by domain keyword).
2. When a sibling surfaces, don't stop at title-level overlap — `GET` the sibling's own description and read its Done-when + Technical notes.
3. Compare the SPECIFIC mechanism the sibling shipped against the SPECIFIC mechanism the current ticket asks for.
4. If they're different mechanisms addressing the same root symptom, the current ticket is not a duplicate — cite the sibling as already-shipped foundation in the current ticket's Technical notes (what it already handles), and scope the current ticket to the genuine remaining gap only.

## Implications for Jengo

- Future refinement sessions on any repeat-bug-report ticket should read a surfaced sibling's Done-when, not just its title, before concluding duplicate/overlap/no-overlap.
- This is now pitfall #180 in `clickup-refinement.md`, positioned as an extension of #174 (JengoAGI per-project managed-feature template) and distinct from #14/#15 (same-scope partial overlap).

## Connections to Existing Knowledge

- [[jengoagi-per-project-managed-feature-pattern-and-self-versioning-gap]] (pitfall #174) — the cache+BackgroundService shape this ticket was refined against is the same reusable template documented there (backups: `MonitoredProject` config field → `IsConfigured` check → throttled periodic `BackgroundService` → dashboard tab).
- Distinct from pitfall #14/#15 (partial-overlap sibling at advanced/refined status, same feature scope) — those assume the SAME mechanism is being asked for twice; this pattern assumes two DIFFERENT mechanisms against the same root symptom.

## Actionable Takeaways

- When a sibling-scan hit looks like it might make the current ticket redundant, always fetch the sibling's full description before concluding duplicate — a title match is not sufficient evidence of mechanism overlap.
- Cite the sibling explicitly in Technical notes as "already shipped: X" rather than silently ignoring it or treating it as a blocking predecessor — it's neither; it's already-merged context the implementer should know about.
