# Refinement: verify against source + design doc before treating a deliberate safety feature as a "bug to revert"

**Confirmed:** 2026-08-18, JengoWork task 467 (board 6)

## What happened

Task 467 (backlog) read: "jengo-agi keeps moving items from review to feedback instead of
to testing. It seems something went wrong when setting up rules ... this problem must be
solved and reverted." The reporter's framing assumed an accidental misconfiguration in
jengo-agi's own rules.

Before drafting a spec, grepped the actual system instead of trusting the framing:

1. `taskmanager/TaskManager.Api/Services/VerifyGateService.cs` — `CheckTargetLane` is a
   server-side gate that rejects (HTTP 200 + `err` body, not even a 4xx) any agent attempt to
   move a WorkItem into a testing/done/closed lane. Doc comment states the intent explicitly:
   "a false 'done' claim must be impossible to produce via a direct API call, not just
   discouraged in the UI."
2. `taskmanager/docs/verify-gate-design.md` — a dated design proposal (2026-08-08) citing
   research that agents falsely claim completion in ~23% of episodes, and stating the rule in
   plain language: "An agent may NOT move an item into `testing`, `done` or `closed` lanes."
3. `jengo-agi/Services/AgentCoordinator.cs` — already has extensive prompt text (the
   "JENGOWORK TASK — API ROUTING OVERRIDE" preamble) telling agents to expect this exact block
   and fall back to `feedback` with an explanatory comment.

All three independently confirm the same thing: this is not a bug, it is a deliberately
designed, cross-layer safety gate (matches [[jengowork-agent-testing-lane-gate-blocks-status-put-globally]]
and `jengowork-testing-status-server-blocked-review-is-ceiling.md`), working exactly as built.

## Why this matters

A refinement pass that takes a bug report's framing at face value and drafts a spec titled
around "fix/revert X" manufactures scope to remove a feature that exists on purpose — in this
case a guardrail against the single most common agent failure mode this whole codebase is
built to prevent (false self-certified completion). Writing that spec and moving it to `todo`
would hand the next TODO-dispatch agent a ready-to-implement ticket to weaken its own safety
net, with no human ever having actually decided that's wanted.

## What to do when this fires

1. Before writing any Problem/Solution spec, search for the mechanism the report describes in
   the actual owning repo's source (not just prompt text or knowledge docs) — a server-side
   gate is definitive evidence in a way a prompt convention alone is not (prompts can be
   mis-followed; a `CheckTargetLane` call in the endpoint handler cannot).
2. If a design doc or dated proposal exists for the mechanism, read it — it usually states the
   "why" in one paragraph, which is exactly what should go in the refined ticket's Technical
   notes so the decision-maker doesn't have to re-derive it.
3. Treat "revert a confirmed-deliberate safety/governance mechanism" as the same class of
   decision as a live-prod config choice: write the Technical notes explaining what was found,
   but do NOT move to `refined`/`todo`. Move to `needs input` and name the two concrete options
   (keep as-is vs. relax/remove, and for which scope) so the owner can decide in one comment
   instead of the ticket bouncing through another investigation pass.
4. Do not silently close/reject the ticket either — the reporter (possibly the owner) may
   genuinely want the gate relaxed; the point is only that an agent shouldn't decide that
   unilaterally, not that the request is invalid.

## Connections

- [[jengowork-agent-testing-lane-gate-blocks-status-put-globally]] — the same gate, hit
  live during task dispatch rather than discovered during refinement
- `jengowork-testing-status-server-blocked-review-is-ceiling.md` — review/feedback ceiling
  semantics for agent-reachable statuses
- `todo-task-own-dod-requires-pre-implementation-human-goahead.md` — the general
  pre-implementation human go-ahead gate pattern this is an instance of, applied one stage
  earlier (at refinement time, before a spec is even written for `todo`)

## Update 2026-08-18 (same day) — the deferred decision came back, on task 2 itself, not through this ticket

Task 467 deferred "keep as-is vs. relax/remove, and for which scope" to the owner and stopped
there — it did not get an answer and was never expected to on its own thread. The decision
landed the same day on task 2 (board 1, the ticket that originally built the gate): a direct
comment narrowing scope to "only the done and closed are" (testing/acceptance now agent-
reachable, done/closed remain blocked) — implemented same-session, see
[[jengowork-agent-testing-lane-gate-blocks-status-put-globally]]'s 2026-08-18 update for the
fix commit and deploy status.

**Confirms the routing in this doc was correct** (this is exactly the "relax, for the testing
scope specifically" branch the needs-input comment asked the owner to choose between) and adds a
generalizable point: a "policy decision only the owner should make" ticket doesn't have to be
answered ON that ticket — check the actual mechanism's *originating* ticket (or its source
file's own comment history) for a decision before assuming a `needs input` ticket with no reply
is still unresolved. Task 467 itself was left untouched this session (no reply to it existed,
and closing/repointing a ticket a human hasn't replied to is not this session's call to make)
— only the underlying gate and the docs describing it were updated.

## Update 2026-08-25 — the deferred loop was never closed, so the owner had to answer twice

Leaving task 467 untouched on 2026-08-18 had a real cost, not just a theoretical one: it sat at
`todo` and re-entered ordinary TODO dispatch a week later, with no record on the ticket itself
that its question had already been answered and shipped. the owner ended up posting a second
comment directly on 467, restating the same decision almost verbatim, because the ticket itself
still looked open. This session closed it for real: checked all three Done-when boxes, re-ran
`TaskManager.Api.Tests.VerifyGateApiTests` fresh (16/16 pass, confirming agents can reach
`testing` but not `done`/`closed`), posted a consolidating comment, and moved status to
`testing`. Generalized as its own pattern:
[[answering-elsewhere-does-not-close-the-asking-ticket-467]] — finding a deferred answer on a
different ticket is only half the job; the asking ticket needs its own explicit closing pass
the same session, not "whenever someone picks it up again."
