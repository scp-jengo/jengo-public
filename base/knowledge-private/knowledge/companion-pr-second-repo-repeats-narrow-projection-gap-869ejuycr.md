---
title: Companion-PR task — the SAME narrow-projection gap can recur independently in the consumer repo, after the producer repo's identical gap was already found and fixed
source: task 869ejuycr (WhatsApp bridge Whisper transcription + media decrypt), review round 3, 2026-08-26
type: discovery
date_integrated: 2026-08-26
tags: [code-review, companion-pr, cross-repo, dto-projection, api-surface, jengo-agi, whatsapp-bridge]
relevance_to_jengo: recurring review-checklist gap for any task spanning a producer repo (adds a field to a shared payload) + a consumer/agent-facing repo (re-exposes that payload through its own narrower API surface)
---

# Companion-PR task — the same narrow-projection gap can recur in the consumer repo

## Core Claims
1. A task requiring companion PRs across two repos (a producer that adds a field to a shared DTO/payload, and a consumer that re-exposes it through its own API for an agent to read) can have the IDENTICAL bug class — "the field exists on the object but the specific endpoint's response projection doesn't include it" — independently in BOTH repos, at different call sites.
2. Fixing and verifying the producer-side instance does not imply the consumer-side instance is also fixed, even when both repos were reviewed in the same round and the reviewer explicitly stated "the companion PR needs no changes."
3. A reviewer who confirms "the DTO/model now carries the field" (a data-shape check) has NOT confirmed "the endpoint an agent/consumer actually calls returns the field" (an API-surface check) — these are two different, independently-failable claims, and grepping for the field name only in the model class is not enough.

## Key Concepts
- **Producer repo**: `whatsapp-bridge` (owner) — owns `WhatsAppApiController.GetMessages`/`GetDurableMessages`, which builds anonymous-object projections from `StoredMessage`. PR #5 added `Transcript`/`MediaKey` to those projections across two review rounds (round 1 found `GetDurableMessages` was fine but `GetMessages`'s SQLite-fallback branch dropped them; round 2 confirmed the fix).
- **Consumer repo**: `jengo-agi` (<github-org>) — owns `WhatsAppService.GetMessagesAsync` (calls the producer's `getMessages` endpoint, deserializes into its own `WaMessage` DTO) AND `Program.cs`'s `GET /api/whatsapp/messages/{alias}` (re-projects `WaMessage` into a THIRD, even narrower anonymous object for the actual HTTP caller). PR #112 correctly added `Transcript`/`MediaUrl`/`MediaKey`/`MimeType` to the `WaMessage` DTO — but the `/api/whatsapp/messages/{alias}` endpoint's own projection (Program.cs:1859-1867, written before this task and untouched by the diff) still only selects `id/from/body/timestamp/time/fromMe`. The DTO fix never reaches the actual API surface an agent would curl.
- **Dead code, separate but related finding**: `WhatsAppService.DownloadMediaAsync(chatJid, messageId)` was added in the same PR specifically so an agent could fetch a photo/file's bytes — but has zero callers anywhere in the repo (grepped `Program.cs` + all `Services/*.cs`). No HTTP route was ever wired to it, so even though the method exists and is correct, there is no way to invoke it externally.

## Architecture / Mechanism
Data flow has THREE hops in the consumer repo, not one:
```
bridge API (producer)  →  WaMessage DTO (deserialization target)  →  /api/whatsapp/messages/{alias} (re-projection for the actual caller)
```
A field can be present at hop 1 (bridge fixed) and hop 2 (DTO fixed) and still be absent at hop 3, because hop 3 is a SEPARATE, hand-written anonymous-object literal that nothing enforces stays in sync with the DTO it's built from. `grep -n "class WaMessage"` finds the DTO fix; it does not find the endpoint's own narrower `Select`/anonymous-object projection three files away, and a reviewer satisfied by the DTO diff alone stops one hop short of where the task's own "how to test" (a curl round-trip against the messages API) actually lands.

## Implications for Jengo
- This is a specific, now-confirmed instance of the review checklist's already-documented `TASK-NAMED-TOUCHPOINT-IS-ORPHANED-ENDPOINT-CHECK` / `BACKEND-FLAG-UNCONSUMED-BY-FRONTEND-CHECK` pattern class — but the general checklist entries assume ONE repo. This occurrence's specific new wrinkle: cross-repo companion-PR tasks multiply the number of hops (and thus the number of independent places the same field can silently drop out) by however many repos + internal re-projection layers are involved.
- The prior review round's own comment explicitly said "PR #112 (jengo-agi) needs no changes — its DTO mapping and inbox-monitor logic are correct and degrade gracefully" — a true statement about the DTO and the inbox monitor specifically, but it never checked the THIRD hop (the actual public HTTP endpoint), and that omission read as a clean bill of health for the whole repo.

## Connections to Existing Knowledge
- Extends the system prompt's own review checklist entries `TASK-NAMED-TOUCHPOINT-IS-ORPHANED-ENDPOINT CHECK` and `BACKEND-FLAG-UNCONSUMED-BY-FRONTEND CHECK` with a concrete cross-repo instance.
- `multi-repo-task-per-repo-topic-search-skipped-when-worktree-looks-clean-869ejuycr.md` and `stale-wip-branch-diverged-from-post-restructure-develop-869ejuycr.md` — earlier knowledge docs from the same task's implementation history; this doc adds the review-side finding.

## Actionable Takeaways
- For any companion-PR task spanning a producer + consumer/agent-facing repo: after confirming the producer's data now carries a field, independently trace EVERY hop on the consumer side the task's own "how to test" instructions actually exercise (usually a specific curl-able endpoint), not just the DTO/model the producer's payload deserializes into. Grep the consumer repo for that endpoint's own response-shaping code (`Select`, anonymous object literal, DTO mapper) specifically, separate from the model-class grep.
- When a PR adds a new method (like `DownloadMediaAsync`) specifically to satisfy an agent-facing acceptance-criterion bullet, grep the WHOLE repo for callers before crediting that bullet as satisfied — a correct, well-written method with zero wiring to any route satisfies nothing.
