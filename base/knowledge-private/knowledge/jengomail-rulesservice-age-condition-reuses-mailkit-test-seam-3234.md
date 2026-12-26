---
title: JengoMail age-based rule condition — confirms the MailKit virtual-stub test seam generalizes
source: task 3234 (JengoMail, "Add time/age-based conditions to filter rules")
type: pattern
date_integrated: 2026-09-16
tags: [jengomail, mailkit, testing, dotnet, imap, rules]
relevance_to_jengo: Second confirmed application (after task 3468) of the MailKit virtual-stub unit-test seam this codebase established for IMAP/SMTP-adjacent logic. Validates that the pattern generalizes cleanly to a different collaborator (RulesService depending on MailboxService) rather than being a one-off fix for AppendToSentAsync specifically.
---

# JengoMail age-based rule condition — confirms the MailKit test seam generalizes

## Core Claims
1. Adding a new `olderThanDays` condition to `RulesService`/`MailRule` required zero DB migration (conditions are already free-form JSON deserialized into a `record`) and zero new date-filtering logic — the IMAP `SearchQuery.DeliveredBefore` plumbing already existed on `MailboxService.SearchMessagesAsync(before:)` (added for an earlier, unrelated task) but was never wired to anything.
2. The existing "make the network-touching method `virtual`, subclass it in the test project" seam (documented in `jengomail-mailkit-testable-seams-virtual-append-plus-generic-folder-lookup-3468.md`) applied directly to a second, unrelated service (`RulesService` calling `MailboxService.SearchMessagesAsync`/`MoveMessageAsync`) with no new abstraction needed — just marking four existing `MailboxService` methods `virtual`.
3. `RulesService.Matches()` already had a client-side double-check pattern for `from`/`subject` (re-verifying what the IMAP search server-side query already filtered) — extending that same double-check to the new age condition (excluding messages with no known date) was the natural, consistent way to add defense-in-depth for the new field, not a new design decision.

## Key Concepts
- **Plumbing that predates its own feature**: `SearchMessagesAsync(..., DateTime? before = null)` existed in the codebase before any caller passed a non-null `before` — a "wire it up" task rather than a "build it" task. Worth checking for this shape (an optional/unused parameter already on a shared service method) before assuming a feature needs new infrastructure.
- **Virtual-stub seam reused, not re-invented**: the test file for this task (`RulesServiceOlderThanDaysTests.cs`) declares its own `private class StubMailboxService : MailboxService` overriding `SearchMessagesAsync`/`MoveMessageAsync` — same shape as task 3468's `StubMailboxService`, but a fresh, task-local subclass rather than a shared reusable one (each test file's stub only overrides the methods it needs).

## Architecture / Mechanism
`RulesService.RunSingleRuleAsync` computes a UTC cutoff from `RuleConditions.OlderThanDays`, passes it to `MailboxService.SearchMessagesAsync(before:)` (server-side IMAP filter), then re-checks it locally in `Matches()` against each candidate's `MessageSummaryDto.Date` (client-side safety net, consistent with the existing from/subject double-check). Both `SearchMessagesAsync` and `MoveMessageAsync` needed to be `virtual` for the test's `StubMailboxService` to intercept them — `DeleteMessageAsync`/`MarkMessageAsync` were also marked `virtual` for symmetry/future coverage even though this task's own tests didn't need them yet.

## Implications for Jengo
- When a JengoMail task's Done-when list cites an "already supports" parameter on `MailboxService` (or similar service), that's a strong signal the task is a wiring task, not a from-scratch build — check the cited method's real signature before scoping the work as bigger than it is.
- The MailKit virtual-stub pattern from 3468 is now confirmed to generalize across at least two unrelated call sites (`SmtpService`→`AppendToSentAsync`, `RulesService`→`SearchMessagesAsync`/`MoveMessageAsync`). Future JengoMail tasks touching `MailboxService` should keep defaulting to "mark the specific method virtual" over introducing Moq, exactly as the original doc's Actionable Takeaways predicted.

## Connections to Existing Knowledge
- Direct extension of [[jengomail-mailkit-testable-seams-virtual-append-plus-generic-folder-lookup-3468]] — that doc's own "Actionable Takeaways" section predicted this reuse for "any future MailboxService/SmtpService task needing new IMAP/SMTP-adjacent test coverage"; this task confirms the prediction.

## Actionable Takeaways
- Before writing new MailKit-adjacent test infrastructure in JengoMail, grep `MailboxService.cs`/`SmtpService.cs` for existing `virtual` methods — a stub may already be one override away from covering the new surface.
- When a rule/condition-style feature's DoD says "no DB migration needed, conditions are free-form JSON," trust it — no schema change is required, only the C# `record` shape and the code that reads it.
