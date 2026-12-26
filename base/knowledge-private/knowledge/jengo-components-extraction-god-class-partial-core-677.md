---
title: jengo-components extraction cluster — a large god-class can have BOTH a real generic core AND deep entanglement (mode 7)
date: 2026-08-25
category: clickup-refinement
status: active
---

## Context

Refining task 677 ("jengo-components: Extract AgentCoordinator to dotnet/agents"), one of the
14+ sibling tasks in [[jengo-components-extraction-cluster-hard-predecessor-676]]. Source:
`<jengo-root>-agi\Services\AgentCoordinator.cs` (task's stated `E:\` path is the same stale
drive-letter issue already documented for every sibling) — 6,472 lines, the largest source file
in the whole cluster by a wide margin.

## The gap

The six previously-documented failure modes in this cluster split cleanly into "real source,
needed small decoupling" (703, two interfaces) and "no separable generic core exists" (702, 717,
718, 721). AgentCoordinator.cs is neither cleanly — it is a **seventh mode**: a genuine,
large, valuable generic core (slot accounting, dual circuit breakers for rate-limits and broken
CLI auth, a live-log ring buffer, agent registry/lifecycle — roughly lines 1-1178, matching
COMPONENTS.md's own description almost word for word) **welded inside the same class** to
~5,300 lines (82% of the file) of pure ClickUp/JengoWork prompt-template text
(`BuildTodoTaskPrompt`, `BuildReviewTaskPrompt`, `BuildWatchdogPrompt`, `BuildBacklogTaskPrompt`,
`BuildSelfImprovementStep` — these are literally the methods that generate the orchestration
prompt a dispatched agent session receives). `grep -c -i clickup` on the file returns 178 hits
spread across the *entire* line range (buckets of 500 lines each have double-digit hits, not
concentrated at one end), which at first glance looks like the coupling is inseparable — it
isn't; the hits cluster inside the excluded prompt-builder methods once you map them against the
method boundaries, not throughout the reusable core.

Beyond the prompt-builder split, the reusable-looking core itself is NOT dependency-free: its
constructor takes four concrete jengo-agi service types (`DashboardBroadcaster`,
`EmotionChatClient`, `PromptConfigurationService`, `TaskOutcomeHistoryService`), called directly
from inside the "generic" agent-lifecycle methods (`SpawnAgentAsync`,
`RegisterExternalAgentAsync`, `CompleteExternalAgentAsync`, `CancelAgentAsync`) — the same
source-coupling shape as 703's `TokenBalanceService`, just with four dependencies instead of two,
one of which (`EmotionChatClient`) is not a generic SaaS concern at all (a Jengo-specific "emotion
chat" session type) and should be treated as a caller-supplied concern, not something the
extracted class touches directly.

## How this was resolved

Refined directly to `refined` (not `needs input`) — matching the established precedent that a
technical scoping decision inside the codebase is not a the owner judgment call, regardless of how
large the file or how many dependencies need replacing. The Done-when:
1. Extract only the reusable core (~1,178 of 6,472 lines) — the four `Build*Prompt` methods and
   every ClickUp/JengoWork-specific helper (`GetJengoRoot`, the API-key text constants,
   `GetApiRouting`, `GetDefaultPromptTemplate`, `ExecuteClaudeCodeSessionAsync`,
   `ExecuteEmotionChatSessionAsync`) are named explicitly as excluded, not left as an implicit
   assumption.
2. Replace the four concrete dependencies with small interfaces (event/status broadcast, outcome
   recording) plus a caller-supplied delegate for "execute this unit of work" — generalizing
   `ExecuteClaudeCodeSessionAsync`/`ExecuteEmotionChatSessionAsync` into an injection point rather
   than copying either implementation.
3. `dotnet build` succeeding standalone is the only mechanical Done-when check available — no
   live environment or test project exists for this cluster yet.

## Reuse

When a future sibling in this cluster (or any COMPONENTS.md `production`-quality entry describing
a large jengo-agi service) turns out to be several thousand lines: don't let a high raw
ClickUp-keyword count alone decide "no generic core exists" (mode 702's verdict) — map the hits
against actual method boundaries first. A god-class can legitimately contain both a real,
extractable generic core AND a large excluded non-portable remainder; the fix is precise Done-when
exclusion language plus the same small-injected-interface pattern from 703, scaled up to however
many concrete dependencies the core actually touches directly.

## Connections

- [[jengo-components-extraction-cluster-hard-predecessor-676]] — cluster hub; add this as the
  seventh documented failure/complexity mode.
- [[jengo-components-extraction-source-coupling-decoupling-pattern-703]] — the injected-interface
  pattern this task scales up (4 dependencies instead of 2, one of which is product-specific
  rather than infrastructure-specific and is excluded rather than interfaced).
- [[jengo-components-extraction-backlog-mismatched-framing-702-703-717]] — the "verify real
  source + don't trust the description" discipline this task followed, extended: verifying real
  source here meant mapping keyword hits to method boundaries, not just confirming the file exists.
