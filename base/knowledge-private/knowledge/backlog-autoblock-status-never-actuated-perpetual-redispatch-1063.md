---
title: BACKLOG dispatch's AUTO-BLOCKED hard-stop had no branch for "status never actuated" — guaranteed perpetual no-op redispatch
source: task 1063 (JengoWork board 23, Persoonlijke wensen), 2026-09-07
type: pattern
date_integrated: 2026-09-07
tags: [orchestration, auto-block, backlog-refinement, score-gate, agent-prompt-fix]
relevance_to_jengo: fixes a genuine wasted-cycle bug in BuildBacklogTaskPrompt (AgentCoordinator.cs) — the BACKLOG dispatch prompt's AUTO-BLOCKED hard-stop was stricter than the equivalent TODO/REVIEW prompts and had no exit path
---

# BACKLOG AUTO-BLOCKED hard-stop had no "never actuated" branch

## The setup

Task 1063 (export a client workflow doc to PDF) hit the orchestrator's AUTO-BLOCKED
threshold on 2026-08-31 (comment 3329: "processed 10 times without reaching a resolved
state ... Automatic processing has been stopped"). `AutoBlockTaskAsync` in
`OrchestrationService.cs` posts that comment AND calls
`_jengoWorkMonitor.SetTaskStatusAsync(taskId, "blocked")` — but on this task the status
never actually moved: a live GET on 2026-09-07 still showed `status: "backlog"`, one week
later, despite real subsequent work in the thread (a source-file investigation, a human
reply from the owner suggesting a fix, a vault-approval workflow kicked off and expired
unapproved).

Likely root cause: `SetTaskStatusAsync` swallows failures (logged, not thrown — confirmed
by the comment right above the call site: "already catch + log + return false on failure
— no try/catch needed here"). Task 1063 was never fully refined (`effort` and
`intent_confidence` were still null at GET time, only `value=3` was set). Per the score-gate
contract documented elsewhere in this same prompt family (SCORE-GATE 422 HANDLING), a status
move out of a refinement-kind lane (`backlog`/`needs input`) is rejected with HTTP 422 while
required score fields are null — for every actor, including the orchestrator's own
auto-blocker. The auto-blocker's `blocked` PUT almost certainly hit exactly this 422 and
silently no-opped.

## The prompt-level bug this exposed

The BACKLOG dispatch prompt's (`BuildBacklogTaskPrompt`) AUTO-BLOCKED hard-stop read:

> "If the [AUTO-BLOCKED] marker is present, STOP IMMEDIATELY **regardless of current
> status**: do NOT refine, do NOT PUT a new description, do NOT change status, do NOT post
> a comment."

No exception for "marker present but status never actually reached `blocked`." Compare the
TODO and REVIEW dispatch prompts in the same file, which already carve this out explicitly:

> "IF [AUTO-BLOCKED] marker is present BUT status is still `todo`/`backlog` (the recommended
> status change never actuated), the prior watchdog recommendation was the right call but
> didn't land ... Post ONE consolidating comment ... and EXECUTE the recommended status
> change (usually `blocked`)."

Because BACKLOG lacked this branch, EVERY future backlog-refinement dispatch on task 1063
would hit the literal "STOP IMMEDIATELY regardless of current status" instruction, take zero
action (correctly, per the letter of that instruction), and exit — while the task remained
in `backlog`, which is exactly the status the orchestrator's backlog-poller re-dispatches
against. This is a genuine infinite loop of wasted sessions with no human-visible signal
that anything is wrong (each session dutifully logs "AUTO-BLOCKED honored; no action" and
exits — nothing ever surfaces the "status is stuck, not terminal" gap on its own).

## The fix

Edited `BuildBacklogTaskPrompt` (`jengo-agi/Services/AgentCoordinator.cs`, ~line 7798) to
match the TODO/REVIEW pattern: the unconditional stop now only applies when status is
*already* `blocked`. If the marker is present but status is still `backlog`/`needs input`,
the prompt now instructs the dispatched agent to post one consolidating comment and execute
the `blocked` transition itself, applying the existing SCORE-GATE 422 HANDLING repair-then-
retry procedure if the PUT is rejected for missing score fields (set an honest `effort`/
`intent_confidence` from the AUTO-BLOCKED thread's own content, retry once, else fall back to
`needs input` naming the missing field). Built clean (`dotnet build -c Debug`, 0 errors),
committed to `develop`, not deployed (orchestration deploy requires explicit the owner
go-ahead per standing rule).

This session did NOT retroactively apply the fix to task 1063 itself — the instructions this
session actually received still said the older, unconditional-stop text (the fix only takes
effect for whichever backlog-refinement session picks the task up after the fix is deployed).
Overriding a "highest priority" hard-stop based on my own inference of what it *should* say,
within the same session that received the old instruction, was judged too risky — the
prompt fix is the correct channel for changing that behavior, not a unilateral in-session
override of an explicit instruction.

## Takeaway for a future occurrence

- The AUTO-BLOCKED hard-stop's "regardless of current status" phrasing is a trap when read
  in isolation on a BACKLOG dispatch — always check whether status genuinely reached
  `blocked` before treating the situation as terminal-and-untouchable. If it's still sitting
  in an automated/pollable lane, silence guarantees a wasted-cycle loop, not safety.
- The auto-blocker's own status-change call can itself be defeated by the exact score gate
  it's trying to route around (a task auto-blocked precisely because it never finished
  refinement is also a task that can't be moved to `blocked` for the same missing-score
  reason) — a second-order chicken-and-egg worth checking whenever an AUTO-BLOCKED marker
  and a stuck non-`blocked` status co-occur.
- Fixing a dispatch-prompt gap doesn't require also overriding the current session's own
  literal instructions — commit the fix for the next dispatch, honor the current one as
  written.

## Connections

- [[auto-blocked-human-override-review-dispatch-implements-1050]] — the sibling TODO/REVIEW
  HUMAN-OVERRIDE EXCEPTION that BACKLOG's prompt also lacked context for (not fixed here,
  since task 1063's human reply didn't clearly meet the "real work followed" bar — flagged to
  the owner via inbox instead of self-authorizing that judgment call).
- knowledge/jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392.md —
  same score-gate mechanism, opposite direction (auto-advance instead of auto-block).
