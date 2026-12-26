---
title: Refining a "pause/resume an agent session" ticket found an existing jengo-agi resume primitive built for a different trigger
task: 3179
date: 2026-09-14
---

# Finding

Task 3179 (Sinema, board 27) asked for agent production sessions to park on a pending
approval and resume automatically once decided, instead of holding a process open for hours
or timing out and losing work. Sinema itself has no session runtime yet (task 3109, its own
hard predecessor, is still backlog) - but Jengo AGI, which is where these sessions are
designed to run (`docs/agent-sessions.md`, PR <github-org>/sinema#43, "Decided 2026-09-10:
dispatched to Jengo AGI"), already has the core mechanism this needs, just wired to a
different trigger.

Task 1013's session-resume chat captures a dispatched CLI agent's real Claude Code session id
off a completed run (`AgentCoordinator.ExtractResultSessionId`, `AgentCoordinator.cs` ~L1197)
and resumes it later via `claude --print --resume {sessionId} --output-format json
--dangerously-skip-permissions` (`AgentCoordinator.cs` ~L1484, `POST /api/agents/{id}/chat`) -
replaying the full transcript for free. Today that path only fires when a human types a
follow-up chat message to an agent that has already *completed* its dispatched task
(`SessionId` field comment: "resumable via POST /api/agents/{id}/chat once the agent has
completed"). Nothing today triggers it automatically, mid-task, from a system event.

That is exactly the shape task 3179 needs: reuse the same `claude --resume {sessionId}` call,
but fire it from an approval-decide API call instead of a human chat message, and let the
agent voluntarily end its own turn (not hang) when it parks on a blocking decision, rather
than only ending after normal task completion.

# Reusable pattern

Before speccing "the session needs to pause and resume with full context" as green-field
work, check whether jengo-agi already has a resume-by-session-id primitive for a *different*
purpose (human chat, in this case) - the underlying mechanism (`claude --resume`) is often
already solved; what's missing is usually just the trigger and the state that decides when to
fire it. This is the same class of "check for an adjacent existing primitive before assuming
a rebuild" pattern documented repeatedly for headless verification techniques, generalized
here to feature design/refinement rather than test verification.

# Secondary note: verify a description's character count BEFORE the PUT, not in parallel with it

Refinement's hard cap on description length (2485 chars) is easy to blow past when drafting a
full Problem/Solution/Done-when/How-to-test/How-to-review/Technical-notes spec with concrete
file:line citations - a first draft here came in at 4316 chars, more than 1.7x the cap. The
mistake was checking the length with a Python one-liner in the *same* tool-call batch as the
PUT itself, so the oversized description landed live for one round trip before being caught
and replaced. Gate the PUT on the length check completing first (sequential, not parallel) -
`python -c "print(len(open(...).read()))"` against the drafted JSON file, confirm it's under
cap, only then PUT.

# Connections

- `sinema-board27-repo-mapping-and-phase-ticket-status-drift.md` - same board's Phase-ticket
  tracker-status drift pattern; task 3151 (named as a predecessor in 3179's original raw
  description) turned out to already be merged (PR #44) by the time this session ran, one more
  case of "check git log, don't trust a stale-looking predecessor status."
- `sinema-3180-approvals-inbox-hardcoded-to-vault-single-source.md` - same review-of-PR-#43
  origin; that task found the approvals-inbox needs generalizing before Sinema can reuse it.
  3179 deliberately decoupled its own resume trigger from that inbox (the decide API call
  triggers resume regardless of which UI made it), so the two tasks don't block each other.
