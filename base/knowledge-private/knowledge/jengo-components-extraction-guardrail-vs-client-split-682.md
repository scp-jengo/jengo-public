---
title: jengo-components extraction cluster — a same-folder sibling with overlapping subject matter can be a deliberate scope split, not a duplicate or a predecessor
date: 2026-08-26
category: clickup-refinement
status: active
---

## Context

Refining task 682 ("jengo-components: Extract WhatsAppService (outbound + allow-list) to
dotnet/notifications"), another sibling in the
[[jengo-components-extraction-cluster-hard-predecessor-676]] cluster. Task 721 ("Extract
WhatsApp bridge client (send/receive/media) to dotnet/notifications") was already refined
earlier the same cluster, targets the exact same folder, and covers the same source file
(`jengo-agi/Services/WhatsAppService.cs`) that 682 also cites.

## The gap

On the surface this looks like a duplicate: same folder, same source file, overlapping subject
(WhatsApp). The four previously-documented flavors of "sibling task problem" in this cluster
(stale E:-drive path, source-coupling to a project DbContext, catalog-category mismatch,
file-only-on-feature-branch) don't fit here — the fix isn't correcting a wrong fact, it's
determining whether 682 is redundant with 721.

Reading 721's already-refined Done-when settled it: 721 explicitly says "SendAsync ...
config-driven (ApiUrl + Token only), **contacts.json/allow-list logic left out**" and "with no
dependency on jengo-agi's own contacts/allow-list logic." That's not an oversight — it's a
deliberate scope boundary drawn by whoever refined 721, leaving the allow-list/guardrail half of
the same source file as a free-standing gap. Task 682's own title ("outbound + **allow-list**")
names exactly that leftover half. Cross-checking `COMPONENTS.md`'s own catalog row confirmed a
third data point: it lists "WhatsAppService (outbound with allow-list)" as one entry (matching
682) and, separately, `whatsappbridge`'s own `OutboundGuardrailService` (allow-list + quiet
hours) as a completely different file/row — so there are three adjacent-but-distinct WhatsApp
safety components in this codebase, not one.

## What was done

Scoped 682 to the guardrail half only (`GetOutboundBlockReason`, `LoadContacts`/`GetContacts`/
`ToggleContact`/`ResolvePhone`, the fail-closed-by-default contract), explicitly excluding
`SendAsync`'s raw HTTP transport (721's job) and named 721 in Technical notes as a companion,
not a duplicate or a hard predecessor — designed the guardrail to take a generic send delegate
so it has no build-order dependency on 721 landing first. Also named the bridge's
`OutboundGuardrailService` as an adjacent, explicitly out-of-scope component so a future reader
doesn't conflate three similarly-named things.

## Principle

When a new sibling task in an extraction cluster targets the same folder/file as an
already-refined sibling, don't default to "duplicate" or "predecessor" — read the existing
sibling's Done-when for an explicit exclusion clause first. A refined task that says "X logic
left out" is a signal marking exactly the scope the next sibling should cover, not a suggestion
that the leftover work isn't real. Confirm with a second source (here, `COMPONENTS.md`'s catalog
listing the excluded piece as its own separate row) before committing to the split, and design
the new task to avoid a hard build-order dependency on the sibling it complements.

## Connections

- [[jengo-components-extraction-cluster-hard-predecessor-676]] — parent cluster doc, index of
  all documented sibling-task gap flavors.
- [[jengo-components-extraction-whatsapp-premise-wrong-721]] — the same task 721 referenced here,
  from the session that refined it: that doc covers correcting 721's wrong "Cloud API" framing;
  this doc covers what 721 deliberately left for a later sibling to pick up.
- [[jengo-components-extraction-source-coupling-decoupling-pattern-703]] — a different flavor of
  keeping an extracted component portable (interface-based decoupling from a DbContext, vs. this
  doc's interface-based decoupling from a sibling's not-yet-existing send transport).
