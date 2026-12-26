---
title: jengo-components extraction cluster — a refined task's scope can go stale when the source file triples in size before implementation, plus a dead-dependency and delegate-decoupling pattern
date: 2026-09-30
category: clickup-refinement
status: active
---

## Context

Implementing task 677 ("jengo-components: Extract AgentCoordinator to dotnet/agents"), refined
2026-08-25 (see [[jengo-components-extraction-god-class-partial-core-677]]) and dispatched for
implementation 2026-09-30 — over a month later. `AgentCoordinator.cs` had grown from 6,472 lines
(the refinement's own citation) to 9,441 lines by implementation time, a ~46% increase, almost
entirely inside the already-excluded `Build*Prompt` methods but also adding **real new coupling
inside the reusable core itself** that the refinement never saw.

## The gap

The refined Done-when named four concrete dependencies to replace with interfaces
(`DashboardBroadcaster`, `EmotionChatClient`, `PromptConfigurationService`,
`TaskOutcomeHistoryService`) and five methods/helpers to exclude. By implementation time, the
constructor had grown to **eight** dependencies. Three were never mentioned in the refined spec:

1. **`ProjectConfigurationService` + `SessionActivityStore`** — power a task-1962 file-conflict
   dispatch gate (`ResolveRepoForProject`/`CheckFileConflict`/`FindFileConflict`) added to
   `SpawnAgentAsync` itself, after the refinement session.
2. **`ClaudeAccountPool`** — task-3071 account-rotation, threaded through `ArmRateLimitBreaker`
   and a CLI-spawning `ProbeRateLimitAsync` method, also added after refinement.
3. **A `RunCorrelation`/`BeginRun`/`GetJengoRoot` correlation-stamping feature (task 4119)** —
   `AgentInstance` itself grew a `Run` property for this, and `SpawnAgentAsync`'s dispatch path
   now calls `BeginRun` unconditionally.

None of these were predictable from the refinement session's own snapshot — they were added to
the source in the intervening month by unrelated tasks. A month-old refined Done-when is not
guaranteed to still match the current file for a large, actively-developed god-class source.

## How this was resolved

Applied the SAME judgment the refinement itself used (mode 7: map keyword/dependency hits against
actual method boundaries, don't trust a stale line-range/dependency count) to the CURRENT source
rather than mechanically implementing the stale spec:

1. Re-derived the actual dependency graph by grepping every `_fieldName.` usage within the
   candidate line range, not trusting the refined Done-when's dependency list as exhaustive.
2. Extended the exclusion list to cover the three newly-discovered dependencies, using the exact
   same "small interface, or caller-supplied delegate, or explicit exclusion" toolkit this
   cluster's other 20+ documented modes already established — no new decision-making framework
   needed, just applying it to more surface area than the stale refinement anticipated.
3. Documented every exclusion (old and newly-discovered) explicitly in the component's own
   README, per this cluster's established discipline — a future consumer needing the
   file-conflict gate or account-pool rotation has a clear pointer to what was left out and why,
   rather than discovering the gap by reading jengo-agi's source themselves.

## A dead-dependency finding, generalizable beyond this task

`PromptConfigurationService` was declared as a constructor parameter and private field, but a
`grep -n "_prompts\."` across the ENTIRE 9,441-line file returned zero hits — it is never actually
called anywhere. The refined Done-when had named it as one of the four dependencies needing
interface-decoupling, but the honest fix was simpler: drop it, it's dead code in the source. This
is a distinct failure mode from every "the task's technical claim is fictional" mode already
documented in this cluster (708/709/711/etc: a described CAPABILITY that doesn't exist) — here the
capability (prompt configuration) is real elsewhere in the file, just not wired to THIS class at
all. **Takeaway: before writing an interface to decouple a constructor dependency, grep for
whether it's actually called anywhere in the candidate scope — a declared-but-unused dependency
needs deleting, not decoupling.**

## The delegate-decoupling pattern for a method with hardcoded execution branching

`SpawnAgentAsync`'s dispatch loop hardcoded a branch (`_executionMode == ExecutionMode.API ? ...
EmotionChat... : ...ClaudeCode...`) between two jengo-agi-specific execution paths. Neither path
itself was portable, but the SURROUNDING orchestration (slot claim, batch iteration, outcome
recording, event broadcast, finally-block cleanup) was fully generic. Fix: replace the branch with
a single caller-supplied `Func<AgentInstance, WorkItem, string?, Task<bool>>` delegate matching the
EXACT side-effect contract the two excluded methods already had (mutate `AgentInstance` fields as
side effects, return a success bool) — this required zero changes to the surrounding orchestration
code's shape, only the one call site. Verified this preserves real behavior with a throwaway
console harness (not just a compile check) exercising slot accounting, the duplicate-dispatch
guard, batch execution, both success and failure paths, the rate-limit breaker, and cancel — 24/24
assertions passed against the actual extracted class.

## Reuse

- Before implementing ANY refined task in this cluster whose refinement session is more than a
  few days old, re-verify the dependency list and line-range boundaries against the CURRENT
  source rather than trusting the refined citation — for an actively-developed multi-thousand-line
  god-class source specifically (this cluster's largest files: AgentCoordinator, likely
  OrchestrationService/Program.cs too), staleness compounds fast.
- Grep every declared dependency for actual call-site usage before writing an interface for it —
  an unused dependency should be deleted, not decoupled.
- For a hardcoded execution-mode branch calling two-or-more excluded concrete methods with a
  shared side-effect contract, a single caller-supplied delegate matching that contract is usually
  the right fix, and it's cheap to verify functionally (not just structurally) with a throwaway
  harness before committing.

## Connections

- [[jengo-components-extraction-god-class-partial-core-677]] — the original refinement this task
  implemented; this doc records what changed between refinement and implementation.
- [[jengo-components-extraction-cluster-hard-predecessor-676]] — cluster hub; add this as an
  additional documented mode (stale-refinement-scope, distinct from every wrong-source/
  fictional-capability mode already catalogued there).
- [[jengo-components-extraction-partial-portable-methods-within-shared-state-678]] — same
  "map dependencies against method boundaries, don't trust proximity to already-clean code" family
  of discipline, applied here to "don't trust a month-old dependency list either."
