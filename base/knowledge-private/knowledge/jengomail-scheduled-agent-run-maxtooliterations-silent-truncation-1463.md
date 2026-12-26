---
name: jengomail-scheduled-agent-run-maxtooliterations-silent-truncation-1463
description: JengoMail AgentService.RunLoopAsync has a hard 15-tool-call-iteration cap that silently truncates an unattended/scheduled run with no user-visible signal - relevant to any scheduled-agent (briefing, digest, sweep) design in this repo.
metadata:
  type: project
---

Task 1463 (JengoWork board 37, JengoMail) asked to add a scheduled 07:30 "morning
briefing + inbox-zero" agent run driven by a fixed triage prompt over
`AgentService`. the owner's own comment on the task raised a sharp scope question:
what happens if the mailbox has hundreds/thousands of items from half a year
back (first run ever, or the agent was off for a long stretch)?

Investigation confirmed the concern is real and structural, not hypothetical:
`AgentService.RunLoopAsync` (`JengoMail.Api/Services/AgentService.cs:19,226`) caps
every run at `MaxToolIterations = 15` tool-call round trips. When the loop runs
out of iterations it just falls through to `run.Status = "waiting_user"` - the
exact same terminal status a normal, fully-finished run ends in. There is no
distinct "truncated" status and nothing in the conversation flags that the
triage stopped early. `search_messages`/`semantic_search_mail` also each take
their own `take` limit, compounding the risk of an unattended run silently
covering only part of a large backlog while looking complete.

**Why this matters beyond task 1463:** any future scheduled/unattended
`AgentService`-driven feature in this repo (digests, sweeps, batch triage) that
lets its own prompt decide how much historical data to touch inherits this same
trap - a big-enough input silently truncates against the shared 15-iteration
budget with a "looks done" status. This is a system-level constraint of
`AgentService`, not a one-off bug in one prompt.

**Recommended pattern (proposed to the owner as Decision option A on 1463, not yet
confirmed):** any scheduled/prompt-driven run over a variable-size mailbox
backlog should hard-bound its own data window (e.g. a fixed max-lookback-days
config, independent of how stale the last-run timestamp is) rather than trusting
the prompt/loop to self-limit, and should explicitly surface in its own output
how much data was left out of scope - never rely on the iteration cap as the
truncation signal.

See [[jengomail-agentrun-proposal-architecture-maturity-1733]] for the general
AgentRun/Proposal architecture this scheduled feature builds on.

## Update 2026-09-09 - implemented, PR #13

the owner approved option A verbatim ("A and make new tasks for the followup").
`BriefingService` (new `BackgroundService`) implements the bound as:
`windowStart = Max(now - Briefing:LookbackDays, LastBriefingAt ?? MinValue)` - i.e.
the window is capped at `LookbackDays` (default 7) no matter how stale
`LastBriefingAt` is, but shrinks to "since the last run" on a normal daily
cadence so a healthy run doesn't re-triage mail it already covered. Confirmed
follow-up tasks filed for the deferred options: 3011 (B, multi-day catch-up)
and 3012 (C, manual deep sweep).

**A second, more direct mitigation for the same root cause, not just the
window bound:** the bound reduces the CHANCE of hitting the 15-iteration cap,
it doesn't eliminate it (a single account with an unusually chatty week can
still exhaust it) - and the original risk here was never really "the cap gets
hit", it was "the cap gets hit *silently*, indistinguishable from a clean
finish". That second half is independently fixable at the loop-output level:
`AgentRun.ConversationJson`'s LAST entry's `role` tells you whether the loop
ended on a real assistant text answer or got cut off mid-tool-call - `"tool"`
as the last role means the cap was hit before a wrap-up could be written,
`"assistant"` (or the loop breaking early with no tool_calls) means it finished
normally. `BriefingService.LastMessageIsUnfinishedToolResult` checks exactly
this, and on a true positive fires ONE bounded follow-up turn instructing the
agent to answer in plain text with no new tool calls - forcing a real summary
of partial progress instead of a silent `waiting_user` that looks identical to
"done". This check is cheap (one JSON parse, no LLM call) and is the reusable
piece for future scheduled/unattended `AgentService` callers: it works
regardless of whether the caller also bounds its own input window, so it's
worth applying even to features that don't have a natural lookback-day knob.

Verified live (no OpenAI key in the orchestration sandbox, so the LLM call
itself failed before ever reaching the loop - the wrap-up-nudge branch itself
was NOT exercised end-to-end this session): the scheduler fired at the exact
configured local time, created and correctly named the run, and persisted
`LastBriefingAt`. See `AGENT_PROGRESS.md` on the `feature/1463-morning-briefing`
branch for the full verification log.
