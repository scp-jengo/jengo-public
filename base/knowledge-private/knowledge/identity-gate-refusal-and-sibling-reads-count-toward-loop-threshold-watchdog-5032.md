---
title: A provider-identity-gate refusal still counts toward LoopThreshold - a never-attempted task gets a watchdog (task 5032)
source: watchdog-5032 session (2026-10-07), JengoWork board 6 (Jengo Live Meeting), backlog task "automatic Jengo replies toggle"
type: pattern
date_integrated: 2026-10-07
tags: [watchdog, orchestration, loop-threshold, identity-gate, false-positive, jengo-agi, backlog]
relevance_to_jengo: names a loop-counter false positive with a missing rollback - the same fix shape OnTaskInstantDeath already has for a broken Claude CLI login
---

# A provider-identity-gate refusal still counts toward LoopThreshold

## What happened

Task 5032 (backlog, zero comments, zero PRs) got a watchdog after 3 "processed" passes. None of
the three was a real attempt on the task:

1. 2026-10-07 10:03:58 UTC - dispatch refused by the provider identity gate
   (`agent-identity-audit.jsonl`: `ProviderDisconnected`, identity `default` disconnected from
   `claude`; the gate re-opened 10:15:49 UTC after the Providers page reconnect). task-outcomes.json
   holds exactly one row for the task: `success:false, "Provider identity gate refused this run"`.
   The same burst refused sibling backlog tasks 5033 and 5034.
2. ~11:12 UTC - the session that refined 5033 (agent-cd4543) listed 5032 and read it as a
   sibling, but its job was 5033; nothing was written to 5032.
3. 14:22:48 UTC - third count; `LoopThreshold` reached, `WatchdogDispatched=true` (5034 identical).

## Why the counter fires

`OrchestrationService.RecordTaskProcessed` increments `ProcessCount` at dispatch time. The
identity-gate refusal happens later, inside `AgentCoordinator.ExecuteClaudeCodeSessionAsync`
(`ApplyActiveClaudeAccountEnv` returns false, `agent.ErrorMessage` set, `return false`), and
nothing undoes the increment. The sibling failure mode - Claude CLI "Not logged in" instant death -
IS rolled back by `OnTaskInstantDeath` (clears the cooldown, decrements `ProcessCount`), but that
hook is only invoked after the process has exited, never on the gate-refusal path.

## Diagnostic shortcut (read these three before any log diving)

- `C:\deployed\jengo-agi\task-outcomes.json` - filter by `taskId`; a lone `success:false` row with
  the gate message and no agent log header for the task = never attempted.
- `C:\deployed\jengo-agi\agent-identity-audit.jsonl` - group consecutive rows by
  `(allowed, reason)`; the refusal window is a block of `allowed:false`.
- `C:\deployed\jengo-agi\loop-detection.json` - compare `FirstSeen` across sibling tasks: several
  tasks sharing the exact same `FirstSeen` instant were refused in the same burst.
- Note: the orchestrator state files live in the deploy root, NOT in `logs/`.

## Fix applied this session

Not a code fix: the watchdog did the refinement itself (the real work that never happened), moved
the task to `refined`, posted one comment. Do NOT silent-exit this class - silent-exit extends the
cooldown 30 days and strands a task nobody ever looked at.

## Proposed code fix (not done - needs a jengo-agi PR, deploy needs the owner's go)

In `AgentCoordinator.ExecuteClaudeCodeSessionAsync`, before the `return false` that follows the
gate refusal, call `OnTaskInstantDeath?.Invoke(work.Id)` so the cooldown and the loop increment are
undone, exactly as for the instant-death path. Open consequence to check at the same time:
5034 (same burst, same state) still carries `ProcessCount=3, WatchdogDispatched=true` and will
need its own pass.

## Related

- [[watchdog-blocker-resolved-zero-attempt-loop]] - another zero-attempt loop shape (blocker wait)
- [[jengoagi-instant-death-breaker-and-local-verification-gotchas]] - the instant-death rollback
- [[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]] - the same session also
  reconfirmed that description+value+effort does NOT auto-advance backlog -> refined (status stayed
  `backlog` in the PUT response; the explicit status PUT with `intent_confidence` worked, 200 with
  an empty body, status confirmed by a follow-up GET)
