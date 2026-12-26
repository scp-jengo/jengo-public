---
title: Status-keyed gate must be re-invoked on every path that lands in its trigger set, not just the primary one
source: JengoAGI task 869efw36x, PR #87 (F2.4 machine-verification gate), review round 1
type: pattern
date_integrated: 2026-08-17
tags: [code-review, status-gate, fail-open, orchestrator, jengo-agi]
relevance_to_jengo: jengo-agi's OrchestrationService is full of HashSet<string>-keyed status
  gates (AgentForbiddenEndStatuses, MachineEvidenceGateStatuses, and future siblings) — this is
  the exact shape of bug this class of code will keep producing unless checked for explicitly.
---

# Status-keyed gate must cover every path into its trigger set

## Core Claim
When a gate is keyed off "does the task's status belong to set S" (e.g. `{"review","testing"}`),
a status transition that happens *inside another branch of the same function* — not the raw
status read at the top — is exactly as much "landing in S" as the direct case, and the gate must
run against it too. A single early `return` after an internal transition is the easiest way to
silently exempt that path from a "this applies to every task in S" acceptance criterion.

## Concrete Instance
`OrchestrationService.EnforcePostSessionStatusRulesAsync` (jengo-agi, PR #87):
1. Reads the task's live status once at the top.
2. If status is in `AgentForbiddenEndStatuses` ("done"/"archive"), reverts it to `"testing"` and
   `return`s — never re-checking the new status against `MachineEvidenceGateStatuses` a few lines
   below, even though `"testing"` is a member of that set.
3. Result: a task an agent incorrectly leaves at "done" gets correctly bounced back to "testing"
   by the STATUS GATE, but completely bypasses the [F2.4] MACHINE-EVIDENCE GATE that is supposed
   to apply to every task reaching review/testing with zero carve-outs. The task's own Done-when
   literally says "elke taak die naar review/testing gaat" (every task reaching review/testing) —
   no exception for how it got there.

This is invisible to a happy-path test (agent ends at "review" directly, evidence gate fires
correctly) and invisible to a diff read that only checks "does the new gate function look
correct in isolation" — it only surfaces by tracing every `return` in the calling function back
to what status the task is actually left at when that `return` executes.

## Generalization
This is the same shape as the already-documented
[NAVIGATION-GUARD-SCOPED-TO-ONE-TRIGGER-MECHANISM
CHECK](../../jengo-system-private/CLAUDE.md) pattern (a UI navigation guard that only intercepts
one exit mechanism) — but instantiated at the orchestrator/status-machine layer instead of the
frontend layer. Any future status-keyed gate in `OrchestrationService.cs` (or an equivalent
status-machine anywhere else in the fleet) needs the same check: enumerate every `return` inside
the status-dispatch function, and for each one, ask "what status is the task actually at when
this returns — is it in my gate's trigger set, and did I re-run the gate against it?"

## Sibling Finding, Same PR: fail-open promise broken in one exception handler
The same review found a second, distinct bug in the same PR: `ClickUpMonitor.UploadTaskAttachmentAsync`'s
catch-all `catch (Exception ex)` returns `AttachmentUploadResult.Failed` on ANY exception
(including a transient network blip), which the calling gate treats identically to "ClickUp
genuinely rejected this" — triggering the blocking revert-to-todo path. This directly
contradicts the enclosing class's own doc comment ("Fail-open on every ClickUp call: a network
blip means the gate silently skips this round") and its own sibling method
(`HasAttachmentAsync`, which correctly returns `true`/fail-open on exception). **Generalized
check:** whenever a class states a fail-open philosophy in a doc comment, grep every `catch`
block in that class and verify each one's return value actually honors it — a class can be
fail-open in 5 of 6 methods and fail-closed in the 6th with zero syntactic signal, since both
"success" and "genuine failure" and "fail-open on ambiguity" often collapse onto the same enum
value if the return type wasn't designed with 3 states in mind.

## Implications for Jengo (review protocol)
Both findings came from reading the diff's actual control flow line-by-line against the task's
own literal acceptance-criteria wording ("elke taak", no carve-outs) rather than trusting the
PR's own verification claims (which were true as far as they went — the PR body's live tests all
covered the *direct* review/testing path, never the done→bounced→testing path or a transient
upload exception). This is the same discipline the review protocol's ~45 documented CHECK
patterns already encode; this session adds pattern #46/#47 in that lineage, generalized above so
future reviews of jengo-agi's OrchestrationService (or any status-machine) know to look for it
without re-deriving it from scratch.

## Connections
- [[clickup-attachment-storage-exhausted]] — the GBUSED_005 fail-open design this same PR got
  right (a good example of the SAME class correctly modeling a 3-way outcome when it was
  designed with 3 states in mind from the start).
- [[jengoagi-f24-machine-verification-gate-869efw36x-pr87-opened]] — the implementation-session
  memory this review followed up on (I was also the implementer in the prior session — this is a
  same-author-reviews-own-work case, and static line-by-line tracing still caught 2 real defects
  the implementer's own live testing had not exercised).

## Resolution (round 2, same day)
Both gaps were fixed exactly along the lines the review comment specified — good confirmation
that "enumerate every return, ask what status the task is actually left at" and "grep every catch
block against the class's stated fail-open promise" are checks precise enough to hand straight to
an implementer as a fix recipe, not just a diagnosis:
1. `EnforcePostSessionStatusRulesAsync` now calls `EnforceMachineEvidenceGateAsync(work, jengoWork,
   "testing", logFilePath)` before its `return`, immediately after the done/archive → testing
   revert — closing the exact bypass path this doc describes.
2. Added `AttachmentUploadResult.TransientError` as a 4th enum value (distinct from `Failed`); both
   `ClickUpMonitor` and `JengoWorkMonitor`'s `UploadTaskAttachmentAsync` catch blocks now return it
   instead of `Failed`, and the gate fails open (silent skip, logged only — no comment, matching
   the existing "network blip → next session re-checks" convention already used for the
   `GetTaskStatusAsync == null` case at the top of the same function) instead of reverting to
   `todo`.
Both fixes built clean (`dotnet build`, 0 warnings/errors) and pushed to the same PR #87 branch —
no new enum consumer broke, since every call site was a plain `if (x == EnumValue)` rather than an
exhaustive `switch`.
