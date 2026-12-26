---
name: taskmanager-notification-service-5121-refined-extends-routing-core-alexa-proactive-events-fixed-schemas
description: JengoWork 5121 (central notification service + Alexa adapter) refined 2026-10-08 - extend the 4968 routing core, DataDrivenAI bus is an optional input, Alexa proactive events cannot carry free text; sibling Alexa tickets 5120/5123/4206
metadata:
  type: project
---

Task 5121 (board 3, TaskManager) asked for a reusable, event-driven Notification Service with an
Alexa delivery adapter ("integrate with the existing event bus if suitable, do not duplicate").
Refined to `refined` on 2026-10-08 as three stages in one ticket: A core service (no external
prerequisite), B Alexa adapter (needs Amazon developer account + Echo Dot + the 5120 skill),
C Home Assistant risk assessment. value 13 / effort 21 / intent_confidence 70 / risk 40.

**What already exists (verified on `origin/develop`, local checkout is stale):**
- Task 4968 "who needs to know" routing core: `WhoNeedsToKnowRouter`, `RoutingEvent` (one input
  contract, `Source` field already meant for meet/mail/customer), `RoutingDelivery` (inbox row +
  push status), `WebPushSender`, `/api/routing/events|notices`, Inbox UI. Dedupe is a 1-hour hash
  window guarded by an in-process semaphore - not a database unique constraint, so it is not
  enough for "exactly once" across instances or restarts. Only one producer exists (a move into a
  feedback-kind lane). No MCP tool for routing, no user timezone/quiet-hours/consent fields.
- DataDrivenAI event bus (board 7): 369 retries + dead-letter + HMAC push, 368 participants,
  370 pull API and 373 approval gate are done; 4174 unified event stream is PR #39 in review;
  367 (deploy to the dev server) is still planned, so the bus is not running as a service.
  374 (per-subscription caps) and 371 (the owner.inbox -> WhatsApp) are open. Decision: the bus is an
  optional event INPUT (HMAC subscriber endpoint), never a dependency.
- Siblings created in the same second as 5121 with an identical default 8/5 estimate: 5120 (Alexa
  adapter on the Assistant Gateway, board 78 - owns the skill, account linking, nl-NL spike), 5123
  (Alexa starts a Jengo Meet). 4206 (older Alexa adapter) was parked as someday because no Amazon
  developer account exists. Voice query of the inbox is therefore an intent on the 5120 skill.

**Alexa facts checked against developer.amazon.com (2026-10-08):**
- Proactive Events API supports exactly 8 fixed schemas (WeatherAlert, SportsEvent, MessageAlert,
  OrderStatus, Occasion, TrashCollectionAlert, MediaContent, SocialGameInvite). No free text; the
  closest generic fit is `AMAZON.MessageAlert.Activated` ("You have N <fresh> <status> messages
  from <creator name>").
- Manifest permission `alexa::devices:all:notifications:write`, token scope
  `alexa::proactive_events`, `referenceId` is idempotent per (skill, customer), `expiryTime`
  exists, per-customer 24h cap exists but its number is undisclosed, separate development
  endpoint, EU base `api.eu.amazonalexa.com`. nl-NL is not mentioned anywhere (WeatherAlert,
  OrderStatus, SocialGameInvite are en-US only) - treat Dutch support as unconfirmed.
- Reminders API (`alexa::alerts:reminders:skill:readwrite`) can speak custom text at a scheduled
  time - an alternative, but its policy fit for system notifications is unchecked; not in the spec.
- Home Assistant: core "Alexa Devices" integration (Platinum, cloud polling, Amazon login + mandatory
  app-based 2FA) offers Speak and Announce notify entities; the unofficial Alexa Media Player is
  the other route. Both depend on an Amazon consumer login - the maintenance/security risk to write up.

**Why:** the ticket text sounds greenfield, but three of its asks (recipient resolution, dedupe,
inbox, push) are already shipped, and its "spoken playback" ask cannot be met with arbitrary text
on the official route.

**How to apply:** for any further notification/Alexa/voice ticket, start from the 4968 routing
core and the 5120 skill, check board 7 status for the bus, and never promise free-text push-TTS.
Enforce idempotency with a unique constraint on (recipient, channel, idempotency key). Description
cap lesson: this ticket needed six trims (3342 -> 2475 chars) - draft multi-stage specs terse from
the start. Related: [[datadrivenai-bus-already-exists-registry-publish-hook-3260]],
[[datadrivenai-eventbus-board-repo-and-subsystem-map]].
