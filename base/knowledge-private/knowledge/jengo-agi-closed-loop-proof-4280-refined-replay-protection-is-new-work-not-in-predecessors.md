---
name: jengo-agi-closed-loop-proof-4280-refined-replay-protection-is-new-work-not-in-predecessors
description: JengoWork 4280 (prove the production autonomous closed loop on one real task) refined 2026-09-25. Its restart-resume and no-duplicate-execution criteria are covered by NONE of its five predecessors (4046/4047/4119/4174/4176), and jengo-agi has no restart-safe per-step state, so that mechanism is new scope inside 4280 itself.
metadata:
  type: project
---

Task 4280 (board 1, backlog -> refined, value 34 / effort 21 / intent 68). The seeded body was a bare
Goal/Scope/Acceptance/Dependencies list with value/effort 8/8 and a roadmap-import comment reading "Refinement
completed" - the stamp did not mean the description was in Definition-of-Ready shape.

## What jengo-agi has today (origin/develop d22f41b, 2026-09-25)
- No correlation ID, idempotency key or approval object anywhere in `*.cs` (grep of correlationId / idempoten / approval
  returns only prose in review prompts).
- Running agents live in `AgentCoordinator._agents` (ConcurrentDictionary, in memory). A restart drops them.
- Restart-safe state is exactly two files: `task-cooldowns.json` (OrchestrationService, per-task, suppresses re-dispatch
  for a window and resets on a status change) and `task-outcomes.json` (TaskOutcomeHistoryService, one succeeded/failed
  record per finished run, capped 20k). Neither records WHICH side effects a killed run already performed, so a run killed
  after an irreversible step (PR merged, mail sent, deploy) and re-dispatched after cooldown can repeat it.
- `TaskRunsProjection` (4114) already answers "what happened to task X" from live agents + outcomes + logs and says
  explicitly that cross-system chain reconstruction is 4119, not built.

## Predecessor coverage map (all five are `todo`, none built)
- 4046 intake/decision core + per-signal decision record; 4047 hermetic acceptance suite (needs 4046); 4119 correlation
  set + chain query; 4174 DataDrivenAI event feed; 4176 operational observability.
- Nobody owns: per-step idempotency/replay ledger, resume-after-kill, or "failed verification blocks completion and
  escalates". Those Done-when items of 4280 are therefore its own build scope, which is why effort went 8 -> 21.

## Decisions taken in the spec (so the next agent does not re-litigate)
- Predecessor chain = HARD PREDECESSORS first checkbox, status `refined` (sequencing, not a the owner call).
- Restarting PRODUCTION jengo-agi is the owner-gated (orchestration deploy rule); spec says otherwise drill on an isolated
  instance and say so. Not a needs-input: it bites at execution, long after implementation can start.
- Least-privilege: the proof should use a scoped service account or scoped keys rather than a shared key, and record which
  credential ran.
- Approval is proven by an authority case flowing through 4046, not by building an approval system in 4280 (assumption,
  listed as an open point in the score comment).

## Mechanics worth reusing
The CRLF-inflated length of the description (2443 chars raw -> 2461 with CRLF) is what the 2485 cap counts. The first two
drafts measured 2896 and 2645 and were stopped by the assert BEFORE any request went out, because the payload was built
into a shell variable, tested non-empty, live-status re-checked, then printf'd into curl (see the 4077 harness note).
Auto-advance to `refined` did NOT fire with description+value+effort+intent_confidence in one PUT; the explicit
`{"status":"refined"}` PUT worked first time with no score-gate 422.

Related: [[jengo-agi-cross-channel-orchestration-e2e-harness-4047-refined-parent-4046-unbuilt]],
[[jengo-agi-provider-connections-4284-refined-cloud-workspace-login]],
[[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]].
