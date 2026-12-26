---
title: JengoMail x Jengo AGI integration (4281) - the "common event contract" is not a document, it is four AGI-board tickets; JengoMail itself has no event mechanism and an unsafe send/approve path for replays
source: JengoWork task 4281 (board 37, backlog refinement, 2026-09-25)
type: discovery
date_integrated: 2026-09-25
tags: [jengomail, jengo-agi, event-bus, idempotency, approval-gate, refinement, datadrivenai]
relevance_to_jengo: Any "integrate service X with Jengo AGI / the event stream" ticket cites a contract that only exists as sibling tickets. Resolve those first, then check the service for the three replay hazards below before promising "duplicate delivery is safe".
---

# JengoMail <-> AGI integration (4281): where the contract really lives and what JengoMail lacks

## Core Claims

1. The seeded comment on 4281 says "connect to the common event/orchestration contract". No such
   document exists. The contract is spread across open tickets: 4174 (board 7, publish a unified
   event stream on the DataDrivenAI bus; its roadmap comment defines the envelope: event ID, schema
   version, tenant, actor, source, entity refs, occurred/received times, correlation/causation IDs,
   provenance, idempotency key), 4046 (AGI intake core + per-signal decision record, "Mail one-key"
   adapter), 4119 (one correlation set across task/run/session/approval/tool call), 4047 (hermetic
   E2E suite). Bus-side prerequisites 368 (participant auth), 369 (durable push, dedupe by EventId)
   are still todo; 370 (pull/cursor) shows done although its own Done-when says it was blocked on
   366/368/369 - treat that status as unverified.
2. JengoMail (origin/develop bb771fe) has NO outbound event mechanism. HttpClient users are only
   ImageProxy, Calendar, JengoWorkClient, LlmClient, VaultClient. The only "new mail" signal is the
   uid list returned by MailSyncService.UpsertEnvelopesAsync, which feeds nothing but the DMARC check.
3. Check the producer for three generic replay hazards before promising "duplicate delivery creates no duplicate reply/proposal/task": a non-atomic read-then-write on a pending approval (a double approve can enqueue two actions), records without an idempotency key or source-message/correlation columns (a re-run agent creates a duplicate), and task creation that relies only on the downstream system's duplicate-title rejection.
4. Approval-bypass paths matter for any machine key: a scoped send path that creates already-approved records, or an always-approve policy mode, must never be inherited by an automation key. The agent tool handler already has precedent for forcing always-ask on high-stakes runs; an automation-source rule belongs there.
5. Message identity is thinner than it looks: UIDVALIDITY lives on SyncState per (account, folder), not
   per message; Message-ID is only inside EnvelopeJson; a moved message gets a new uid in the target
   folder and would look "new" to UpsertEnvelopesAsync. Emit received for INBOX only and dedupe on Message-ID.
6. AGI side: TaskIntakeService dedupe is an in-memory ConcurrentDictionary with a 10-minute TTL, so an
   intake dedupeKey does not survive a self-deploy restart or a slow replay. Durable idempotency has to
   come from the producer (event log + unique keys) or from JengoWork's title 409.

## How the sibling scan was done

JengoWork has no v2 search endpoint (`/api/v2/team/1/task?search=` returns the SPA HTML with HTTP 200).
Loop `GET /api/v2/list/{1..89}/task?include_closed=true` and regex the names (id > 3200) for
event|envelope|AGI|orchestrat|webhook|idempot. One pass found 4174/4046/4119/4047/368/369/370 across boards 1, 3, 7.

## Key Relations

- [[jengomail-agentrun-proposal-architecture-maturity-1733]] - the proposal/approval pipeline this reuses
- [[jengomail-attachments-mcp-4288-refined-two-mcp-binary-handoff-needs-server-side-handle-pair-4289]] - same
  finding that MCP does not enforce REST scopes, same "new table needs the Program.cs CREATE TABLE IF NOT EXISTS" trap
- [[datadrivenai-bus-already-exists-registry-publish-hook-3260]] - naming convention {source}.{type}.{action}
- [[jengomail-agent-scope-must-thread-through-every-tool-not-just-request-boundary-3379]]

## Reuse

Refining "integrate X with AGI": (1) scan all boards for the four/five contract tickets and name them as
HARD PREDECESSORS for the live E2E only, (2) let the producer side be built and tested against a stub
sink, (3) check the three replay hazards in the producer before writing any "idempotent" Done-when,
(4) never let an AGI-source key inherit auto-approve. Note: the datadrivenai clone's origin now 404s
(repo moved/renamed) - its cached origin refs are frozen, do not treat them as current.
