---
title: A park/resume guard keyed only to an approval/decision id, not current session status, lets an independent kill path be silently un-done
source: JengoWork task 3179 (Sinema, <github-org>/sinema, PR #58)
type: pattern
date_integrated: 2026-09-17
tags: [review, park-resume, race-safety, state-machine, sinema]
relevance_to_jengo: general review check for any "resume/apply the decision" method guarded by
  matching an id rather than re-checking the current state machine position
---

# Resume guard keyed to approval id, not session status, lets an independent kill un-happen

## Core Claims
1. `AgentSessionService.ResumeAfterDecisionAsync` (Sinema, PR #58) parks a session
   (`Status = "awaiting-input"`, `PendingApprovalId = <approval id>`) and later resumes it once a
   human decides the approval, guarded by `session.PendingApprovalId != decided.Id` to stop a
   stale/duplicate decision from firing a second resume.
2. That guard checked identity of the approval, never the session's CURRENT status. A completely
   separate, pre-existing mechanism (`CheckBudgetBreach`, task 3109) kills a parked session on a
   wall-clock/token overrun — and has no reason to know an approval is attached, so it never
   clears `PendingApprovalId`.
3. Result: a decision arriving after that kill still passes the `PendingApprovalId` guard, fires
   a real resume call, and on success flips the session back to `"running"` — silently undoing a
   deliberate safety kill. This is a correctness bug, not a hypothetical: jengo-agi's own agent
   record for a parked session reads "Completed" (the CLI process really did exit), which is
   exactly the state task 1013's `claude --resume` was built to resume from, so the resume call
   was very likely to actually succeed, not just fail loudly.

## Key Concepts
- **Identity guard vs. state guard** — checking "is this the specific decision/request I'm still
  waiting for" (an id match) is necessary but not sufficient when a SEPARATE code path can move
  the underlying resource to a terminal state without clearing that same id. The two invariants
  ("this decision is still the one I'm parked on" and "I am still in the state a decision can
  apply to") are independent and both need checking.
- This is a narrower, more mechanical case of the STATE-ENABLING CHECK pattern already documented
  in the review protocol (a new feature making a previously-impossible state reachable exposes a
  pre-existing, untouched code path's unstated assumption) — here the pre-existing path
  (`CheckBudgetBreach`) assumed "once killed, stays killed," an assumption this PR's own new
  resume path was the first thing capable of violating.

## Implications for Jengo
- When reviewing any "apply a decision to a parked/waiting resource" method, find every OTHER
  code path that can move that resource out of the waiting state (kills, timeouts, cancellations,
  admin overrides) and confirm each one either clears the same guard id/token, or the resume
  method re-checks current status independently rather than trusting the id match alone.
- Fixed by adding `session.Status != "awaiting-input"` to the same early-return guard, plus a
  regression test that kills a parked session via budget breach and then asserts a subsequent
  decision is a no-op (no resume call fired, status stays "killed").
- A SECOND, related finding in the same review: a fire-and-forget async call
  (`_ = sessions.ResumeAfterDecisionAsync(...)`, used specifically so an approver's click returns
  immediately rather than waiting minutes for a resumed agent turn) has no request context to
  surface an exception to. `JengoAgiClient.ResumeAgentAsync`'s `resp.Content.ReadAsStringAsync`
  call sat outside its own `try/catch` (matching two pre-existing sibling methods in the same
  file that ARE awaited synchronously, so an exception there safely surfaces as a 500) — but for
  THIS caller, the same exception would vanish as an unobserved task exception, leaving the
  session stuck parked forever with no `ErrorMessage` and no trace a decision was ever made.
  General rule: converting a synchronous, request-scoped call into fire-and-forget changes the
  safety requirements of everything it calls — an exception-handling pattern that was safe when
  awaited is not automatically safe once detached.

## Connections to Existing Knowledge
- `sinema-3178-review-status-predecessor-not-merged-stricter-bar.md` — same task cluster; that
  doc covers the HARD PREDECESSOR wording question for TODO dispatch, this one is the REVIEW-side
  finding once the predecessor chain (3152 → 3109 → 3179) is still unmerged and the task can only
  land at `blocked`, not `testing`.
- Registry note `jengo-registry-machine/pr-dependencies.md` ("<github-org>/sinema" section) — this
  PR's merge into the shared `task/3109-agent-session-runtime` stacking branch put sibling PRs
  #56/#57 (tasks 3111/3112) into a conflicting mergeable state; documented there for whoever
  reviews those next rather than resolved here (cross-scope caution).

## Actionable Takeaways
- Add "does an id-only guard skip a status re-check" to the mental checklist whenever reviewing a
  decide/resume/apply method for a parked or paused resource.
- Fire-and-forget conversions of a previously-awaited call are a distinct review trigger: check
  every exception path in the whole call chain reaches a place that records state, not just the
  ones already wrapped in try/catch for a different (synchronous, request-scoped) reason.
