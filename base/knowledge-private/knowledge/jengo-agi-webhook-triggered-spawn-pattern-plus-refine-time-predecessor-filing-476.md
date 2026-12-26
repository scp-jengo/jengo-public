---
title: jengo-agi has a second reusable "spawn outside the poll loop" pattern (webhook-triggered), and a backlog ticket that names its own missing API should get the predecessor task filed during refinement, not deferred
source: TaskManager JengoWork task 476 refinement, 2026-08-28
type: pattern
date_integrated: 2026-08-28
tags: [jengo-agi, agentcoordinator, spawnagentasync, taskmanager, refinement, hard-predecessors, clickup-refinement-skill]
relevance_to_jengo: closes a gap in the existing AutonomousAgentService.RunSessionAsync spawn-pattern doc (that one only covers scheduled/periodic workers) and generalizes a one-off refinement decision into a reusable procedural rule
---

# Two distinct "spawn outside the poll loop" reference patterns exist in jengo-agi, not one

## Core Claims

1. `[[jengo-agi-external-agent-host-spawn-pattern-autonomousagentservice]]` already documents
   `AutonomousAgentService.RunSessionAsync` as "the" reference pattern for spawning a Claude
   session outside normal ClickUp/JengoWork task dispatch — but that doc's scope is specifically
   **scheduled/periodic** workers (a BackgroundService loop spawning on an interval). It is the
   wrong model to copy for an **ad-hoc, single-request-triggered** spawn (e.g. a UI button that
   says "start working on this task right now").
2. A second, independent reference pattern already exists in the codebase for exactly that
   shape: `Services/WhatsAppOutboundRunner.cs:299-311` builds a `WorkItem` from an inbound
   message and calls `_coordinator.SpawnAgentAsync(work)` directly from
   `HandleWebhookInboundAsync` (`WhatsAppOutboundRunner.cs:68-145`), itself reached via
   `POST /api/whatsapp/inbound` (`Program.cs:1812-1854`). This proves "HTTP request in → build
   WorkItem → SpawnAgentAsync → agent starts within seconds" already works end-to-end in this
   codebase for a webhook-shaped trigger — it just hasn't been generalized into a task-agnostic
   endpoint yet (confirmed: no such generic endpoint exists as of 2026-08-28, grepped `Program.cs`
   for `taskId`/`TaskId` — only hits are the unrelated intake-task response payload).
3. jengo-agi is a **Minimal API** app (no `Controllers/` folder at all — confirmed via grep,
   ~95 endpoints all registered as `app.MapGet`/`app.MapPost` directly in `Program.cs`, 2769
   lines). Any new endpoint goes in `Program.cs`, not a new controller class.
4. The established machine-to-machine auth convention for a new jengo-agi endpoint (distinct
   from the human-facing OIDC/cookie gate) is: add the path prefix to the `unprotectedPaths`
   allowlist (`Program.cs:426`), then check the caller's key inside the handler via
   `ExtractIntakeKey(HttpRequest)` (`Program.cs:2662-2673`, reads `Authorization: Bearer` or
   `X-Api-Key`) + a constant-time compare mirroring `TaskIntakeService.AuthenticateKey`
   (`Services/TaskIntakeService.cs:105-117`, SHA-256 + `CryptographicOperations.FixedTimeEquals`).
   Three existing endpoints already follow this (`/api/intake/task`, `/api/node-agent/enroll`,
   `/api/node-agent/heartbeat`, `/api/test-results`) — a new one should be the fourth/fifth, not
   invent a new auth shape.
5. `TaskManager.Api` (the `<github-org>/taskmanager` backend) has **zero outbound HTTP client
   anywhere** — confirmed by grepping the whole backend for `automat|webhook|agent`; every hit
   was the pre-existing "agent user" access-control concept (`VerifyGateService.cs`,
   `LaneKinds.cs`, `ApiKeyAuthHandler.cs`), not an outbound call. Any TaskManager ticket that
   needs TaskManager to call OUT to another service (jengo-agi or otherwise) is adding this
   capability from scratch, not extending an existing client — worth flagging explicitly in a
   spec's Technical notes rather than assuming a reusable `HttpClient` already exists somewhere.

## Architecture / Mechanism

```
Two spawn-outside-poll-loop patterns in jengo-agi, by trigger shape:

  SCHEDULED / PERIODIC            AD-HOC / REQUEST-TRIGGERED
  AutonomousAgentService              WhatsAppOutboundRunner.cs:299-311
  .RunSessionAsync                    (HandleWebhookInboundAsync)
       │                                   │
       ▼                                   ▼
  AgentCoordinator.SpawnAgentAsync(WorkItem)   ◄── single chokepoint, both patterns
       │  - duplicate check (IsTaskAlreadyRunning)
       │  - rate-limit / auth circuit breaker check
       │  - concurrency slot (shared across ALL boards)
       │  - spawns Claude Code session in background
```

A new "start this task now, with a custom instruction" HTTP endpoint (needed for TaskManager
JengoWork task 476's "Start Jengo now" button, filed as its own predecessor ticket, task 888 on
the jengo-agi board) is structurally the ad-hoc/request-triggered case — copy
`WhatsAppOutboundRunner.cs`'s shape, not `AutonomousAgentService`'s.

## Implications for Jengo

- Before reaching for `AutonomousAgentService.RunSessionAsync` as "the" spawn-outside-poll
  reference, check whether the new ticket is actually periodic (copy that) or single-request
  triggered (copy `WhatsAppOutboundRunner.cs:299-311` instead). Both funnel into the same
  `AgentCoordinator.SpawnAgentAsync` chokepoint either way — the difference is only in what
  calls it and when.
- Adding this endpoint touches the **shared, single, process-wide** orchestrator/concurrency
  pool used by every board (a client, SEO God, TaskManager itself, etc.) — not an isolated
  per-project change. Any ticket in this space should say so explicitly in its review checklist.

## Second, separate finding: refine-time predecessor-task filing

Task 476's own backlog text explicitly said: "if the api function does not yet exist in
jengo-agi then it should be made, tasks for that need then be made in the jengo-agi board and
refered to from this task." This is a variant of the existing `HARD PREDECESSORS` refinement
rule ([[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]]) but with
a twist: normally a HARD PREDECESSOR is a pre-existing sibling ticket discovered during
investigation and merely *cited*; here the backlog ticket's own text is instructing the refiner
to *create* the predecessor ticket as part of refinement, not defer that to whoever picks up the
implementation later.

**Rule applied:** when a backlog ticket's own description asks for a companion ticket to be
filed in another board/repo (rather than just implying a dependency the refiner discovers), file
that companion ticket DURING the refinement pass itself — fully spec'd (Problem/Solution/Done
when/How to test/How to review/Technical notes), status `refined` (not `todo`, since a machine
hasn't verified it end-to-end yet; not `backlog`, since it doesn't need its own separate
refinement pass) — then reference its real task ID as a `HARD PREDECESSOR` line in the original
ticket's Done-when list, and cross-link both directions (the new ticket's Technical notes should
name the original ticket's ID too). Doing this inline avoids a wasted TODO-dispatch cycle where
an implementer discovers the missing API mid-implementation and has to stop and go file it anyway
— the exact gap the existing "todo-task-own-dod-requires-pre-implementation-human-goahead" family
of docs warns about, just one step earlier in the pipeline (a machine-discoverable gap, not a
human judgment call, so it does NOT trigger `needs input` — it stays `refined`).

## Connections to Existing Knowledge

- [[jengo-agi-external-agent-host-spawn-pattern-autonomousagentservice]] — the periodic-worker
  sibling of this doc's ad-hoc/webhook pattern; read both together when scoping any new
  "spawn a Claude session outside the poll loop" jengo-agi ticket.
- [[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]] — the general
  HARD PREDECESSORS rule this doc's second finding extends to the "ticket asks for its own
  predecessor to be filed" case.
- [[cross-tracker-duplicate-jengo-agi-board-exists-on-both-clickup-and-jengowork]] — relevant
  caveat for the new task 888: it was filed on the JengoWork-side jengo-agi board (list id 1,
  matching where task 476 itself lives) — worth a quick title-search on the ClickUp-side Jengo
  AGI list before anyone implements it, in case an equivalent ticket already exists there too.
