---
title: Batch-mate log-file path can go stale and leak a sibling task's evidence onto the wrong ticket
source: JengoWork task 1522 (jengo-agi PR #149), review round 1, 2026-09-05
type: pattern
date_integrated: 2026-09-05
tags: [jengo-agi, evidence-gate, review-pattern, agent-coordinator, batch-pickup, log-file, cross-task-leak]
relevance_to_jengo: jengo-agi is Jengo's own orchestration substrate; a bug in its evidence-gate
  plumbing silently undermines the machine-verification guarantee ("no evidence, no status
  advance") that every other project's review protocol depends on.
---

# Batch-mate log-file path can go stale and leak a sibling task's evidence onto the wrong ticket

## Core Claims

1. `AgentCoordinator.agent.LogFilePath` is a single mutable field on the shared `AgentInstance`,
   updated only by `WriteAgentLogAsync` at the END of a task's own execution — never reset before
   the NEXT task in a multi-task batch session starts.
2. Two realistic (not hypothetical) failure paths inside `ExecuteClaudeCodeSessionAsync` return
   `false` WITHOUT ever calling `WriteAgentLogAsync`: the 30-minute session timeout
   (`OperationCanceledException` branch) and the generic outer `catch (Exception ex)`.
3. When either fires on a BATCH MATE (task index i>0 in a multi-task session, task 1522's own
   new feature), `agent.LogFilePath` still holds the PREVIOUS batch member's real, on-disk log
   file — not null, not missing, a genuinely existing file.
4. `OnWorkFinished(current, agent.LogFilePath)` is called immediately after in the per-task
   `finally` block, passing that stale-but-real path straight into
   `EnforceMachineEvidenceGateAsync`.
5. The gate's fail-open branch (`string.IsNullOrWhiteSpace(logFilePath) || !File.Exists(logFilePath)`)
   only catches a genuinely MISSING log — it does nothing to catch a log that exists but belongs
   to a DIFFERENT task. The previous task's log gets uploaded as "evidence" onto the CURRENT
   (crashed/timed-out) task's ClickUp/JengoWork ticket, and the gate treats the current task as
   evidence-compliant even though its own session produced nothing.

## Key Concepts

- **Evidence gate (`[EVIDENCE GATE]` / F2.4):** server-side enforcement that a task moved to
  review/testing carries a real attachment (build/test log, curl output) before the status is
  allowed to stick — not just the agent's own textual claim. See
  `jengo-agi-f24-machine-verification-gate-869efw36x-pr87-opened.md` and the harness's own
  extensive `[EVIDENCE GATE] BOUNCE` documentation.
- **Batch pickup (task 1522):** one agent session can now process up to N (default 5) same
  board+lane tasks sequentially instead of one task per session. Each task still gets its own
  `OnWorkPickedUp`/execution/`OnWorkFinished` cycle — the isolation is per-task, but the log-file
  bookkeeping is per-AGENT (shared, mutable), which is where the two conventions collide.
- **Fail-open vs. fail-stale:** the evidence gate is deliberately designed to fail OPEN on a
  genuinely missing log (a crash with no finalized log is not evidence the task itself is
  non-compliant — see the `watchdog-live-implementation-never-posted-to-clickup-869em1mcp.md`
  reasoning baked into that same method). That reasoning assumes "no log path" and "wrong log
  path" are the same case. They are not: a wrong-but-existing path actively defeats the fail-open
  design's own purpose by *appearing* compliant.

## Architecture / Mechanism

```
SpawnAgentAsync(work, batchMates):
  agent = new AgentInstance { LogFilePath = null }   // fresh, per-session
  for i, current in [work, ...batchMates]:
    try:
      success = ExecuteClaudeCodeSessionAsync(agent, current)
        // sets agent.LogFilePath ONLY via WriteAgentLogAsync, called near the
        // END of a normal run — NOT called on: 30-min timeout, generic catch
      if i == 0: primaryLogFilePath = agent.LogFilePath   // safe: agent is fresh, null if unset
    finally:
      if i > 0: OnWorkFinished(current, agent.LogFilePath)  // UNSAFE: may be task i-1's path
  // primary's own OnWorkFinished runs in the OUTER finally, using primaryLogFilePath ?? agent.LogFilePath
```

The i==0 (primary) case is safe by construction: a freshly-created `AgentInstance` starts with
`LogFilePath = null`, so a stale-log leak there degenerates to the already-handled "no log"
fail-open case. The vulnerability is specific to batch mates (i>0), because by the time mate i
runs, `agent.LogFilePath` already holds a REAL file from task i-1 (assuming i-1 completed
normally).

## Implications for Jengo

- Any future field added to `AgentInstance` that is (a) mutated once per sub-task inside a
  multi-task loop and (b) read by an OUTER per-task finally/cleanup block needs the SAME
  scrutiny: does the value get reset/scoped per-iteration, or does it silently carry over from
  the previous iteration on an early-return path that skips the normal "set it" step?
- This is a narrower, more concrete instance of the FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS review
  check already documented for other repos (a fail-open path is only safe when "no signal" and
  "wrong/stale signal" are truly indistinguishable states — here they are trivially
  distinguishable by resetting the field before it can go stale).
- Reviewing a "handles N tasks in one session" PR must specifically ask: which per-agent fields
  are read by a per-task callback, and are ALL of that field's write paths (including early
  returns / exception branches) accounted for on every iteration, not just the happy path?

## Connections to Existing Knowledge

- `jengo-agi-f24-machine-verification-gate-869efw36x-pr87-opened.md` — the evidence gate this
  bug undermines.
- `jengo-agi-session-scoped-gate-anchor-must-persist-across-sessions-750.md` — a sibling
  per-session-state-that-must-not-leak-across-tasks concern in the same codebase area.
- General pattern family: "FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS CHECK" and "STATE-ENABLING
  CHECK" in the standing review checklist (jengowork review dispatch prompt) — this finding is
  a concrete new instance of both: a previously-impossible state (a stale-but-real file handle
  surviving across task boundaries) only becomes reachable once multi-task batching exists.

## Actionable Takeaways

- Fix shipped as a CHANGES REQUESTED review comment on PR #149 rather than a merge: reset
  `agent.LogFilePath = null` immediately before each per-task execution call, and capture the
  CURRENT task's own log path right after its own execution call returns (not by re-reading the
  shared mutable field later) so a mate whose own log was never written correctly passes `null`
  to `OnWorkFinished`, which the gate already handles safely.
- When re-reviewing the fix: confirm the reset happens for EVERY iteration (including i==0, for
  defensive symmetry) and that a live/harness test actually forces the timeout or generic-catch
  path on a batch mate to prove the previous task's log is no longer reachable.
