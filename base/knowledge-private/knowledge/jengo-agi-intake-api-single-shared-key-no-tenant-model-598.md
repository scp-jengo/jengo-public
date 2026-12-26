---
title: jengo-agi's intake API is a single shared static key with no tenant model — not drop-in reusable for a client-facing product
date: 2026-08-27
task: JengoWork 598 (board 3, TaskManager) — "AI-Programmeerteam klant-takenbord middleware"
---

## Finding

A backlog ticket asked to reuse jengo-agi's "existing fail-closed task-intake API" (`POST /api/intake/task`)
as the on-ramp for a NEW client-facing product: external customers submitting paid tasks through their
own isolated board, each with their own price/bundle accounting and isolated execution.

Investigation (`TaskIntakeService.cs`, `Program.cs:1704-1724`) confirmed the endpoint is real and genuinely
fail-closed (503 if disabled/unconfigured, per `IsOperational`), but its auth model is **one shared static
API key for the entire endpoint** — `Authorization: Bearer`/`X-Api-Key` compared constant-time against a
single configured secret. There is no per-caller identity at all: every request looks identical to the
service, so it structurally cannot distinguish "client A" from "client B." Every intake task lands on the
same shared ClickUp list, is picked up by the same shared `ClickUpMonitor`/`AgentCoordinator` poll loop,
and executes on the same shared the dev server — there is no per-tenant isolation boundary of
any kind, only per-*task* git-worktree isolation for a single shared agent pool.

A ticket that cites this endpoint as an already-solved building block for a multi-tenant/client-facing
product is significantly overselling what exists — the endpoint would need a full auth redesign (per-client
key or OIDC identity, tenant-scoped dispatch, tenant-scoped execution target) before it's safe to expose to
paying external customers. This is the same "sub-claim overselling prior state" class as pitfall #97/#101
in `clickup-refinement.md`, but specific enough (and reusable enough across future "expose an internal
Jengo API to clients" tickets) to warrant its own pitfall entry — see clickup-refinement.md #207.

## Secondary finding — same task

Also confirmed in the same investigation: `taskmanager`'s `LaneKind.HumanOnly = {Done, Closed}` +
`VerifyGateService.cs` (agents structurally blocked, 403, from moving/creating a `WorkItem` directly into
those lanes) is a strong, directly reusable existing primitive for "hide the deliverable from the client
until a human approves" — a supervision gate for external-facing work doesn't need to be built from
scratch, it needs the existing agent/human lane-kind boundary generalized to an agent/human-reviewer
boundary in a client-facing context.

## Tertiary finding — process pattern

The ticket's own description already contained the line "Open punten voor the owner: zie comment" while the
comment thread was completely empty (0 comments) and status was still `backlog`. This is the signature of
an earlier session's *incomplete* refinement attempt — someone (or some agent) drafted a description
intending to add a clarifying comment, then never posted it and never advanced status. Treat a dangling
"zie comment"/"see comment" reference with zero actual comments as a signal to investigate and *complete*
the abandoned refinement (verify the real open decisions, post the comment, set the correct status) rather
than assuming the ticket is untouched fresh backlog.

## Disposition

Refined the spec fully (Problem/Solution/Done-when/How to test/How to review/Technical notes), but named
three genuine open decisions in a comment (execution-machine/infra + budget for per-client isolation, which
payment provider/invoicing entity for bundle+per-hour billing since zero billing integration exists
anywhere in either repo, and whether TaskManager — today a single-maintainer internal tool committing
straight to `main` — is even the right host for a paid external-customer product) and moved the task to
`needs input` instead of `refined`, per the PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE.

See also: `jengo-agi-forwardedheaders-auth-bypass-869ejxa11-critical.md` (a different jengo-agi auth gap,
same lesson that jengo-agi's own auth surfaces need direct verification before being cited as solved).
