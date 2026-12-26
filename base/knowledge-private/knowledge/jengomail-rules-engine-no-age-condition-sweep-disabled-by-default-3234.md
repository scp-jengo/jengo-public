---
title: JengoMail filter rules have no age/date condition, and the periodic sweep that would run them ships disabled by default
source: JengoWork task 3234 (backlog refinement), 2026-09-11
type: pattern
date_integrated: 2026-09-11
tags: [jengomail, refinement, rules-engine, background-service, architecture]
relevance_to_jengo: corrects a wrong claim the JengoMail AI assistant itself gave a user in-product, and flags a "feature exists in code but ships inert" trap worth checking before assuming any BackgroundService is actually active in production.
---

# JengoMail rules: no age condition, sweep off by default

## Core Claims

1. `RuleConditions` (`JengoMail.Api/Services/RulesService.cs:8`) only supports `From`, `To`,
   `Subject`, `Folder` - and `Matches()` (`RulesService.cs:85-93`) only actually checks
   From/Subject; `To` is a documented no-op. There is no age/date/since condition anywhere in
   the model, controller, or `frontend/src/views/RulesView.tsx` UI (raw JSON textboxes, no
   dedicated age field either).
2. **The in-product AI assistant told a user rules run "when new mail arrives" - this is
   false.** `grep`-ing the whole repo for callers of `RulesService.RunRulesAsync` /
   `RunSingleRuleAsync` turns up exactly two: `RuleSweepService` (periodic) and
   `RulesController.Run` (manual "Run now" button). `MailSyncService` never calls into rules at
   all. Any future rules-related ticket should not trust the assistant's own prior explanation
   of the trigger model - verify against the actual call sites.
3. `RuleSweepService` (the periodic sweep) is real, working code - `PeriodicTimer` +
   `Rules:SweepMinutes` config - but **defaults to disabled** (`minutes <= 0 => return`) and no
   `appsettings.json` in the repo sets that key. Unless a live deploy's environment/production
   config sets it out-of-band, ALL filter rules - not just age-based ones - are currently only
   evaluated when a user manually clicks "Run now." This is a general instance of "a
   BackgroundService existing and being registered in `Program.cs` does not mean it's doing
   anything live" - always check its own enable-gate's config value, not just whether the class
   exists.
4. The IMAP-layer plumbing for date filtering already exists and is unused by rules:
   `MailboxService.SearchMessagesAsync` (`MailboxService.cs:266`) accepts both `since` and
   `before` `DateTime?` params (mapped to `SearchQuery.DeliveredAfter`/`DeliveredBefore`), but
   `RunSingleRuleAsync` hardcodes `since: null` and never passes `before` at all. Adding an age
   condition to rules is cheap - wire an existing param, no new IMAP code.
5. No timestamp tracks "when a message was moved into its current folder" anywhere in the
   codebase (`CachedMessages` caches by account/folder/uid with no moved-at column,
   `MoveMessageAsync` is a stateless IMAP MOVE). A "keep messages in this folder for 7 days,
   THEN trash them" request is therefore only satisfiable using received-date as a proxy for
   folder-entry-date - correct for auto-filed notification mail (moved promptly on arrival),
   not for manually-filed mail a user drags in later.

## Connections to Existing Knowledge

- [[jengomail-agentrun-proposal-architecture-maturity-1733]] - documents the four registered
  `BackgroundService`s (RuleSweep, EmbeddingIndex, StyleProfileRefresh, PolicySuggestionSweep)
  and that none of them start an `AgentRun`; this note is the detailed follow-up specifically
  on RuleSweep's own enable-gate and the missing condition type.

## Actionable Takeaways

- Before scoping ANY JengoMail rules ticket, re-derive the trigger model from the actual
  `RunRulesAsync` call sites, not from what the assistant previously told the user in a chat
  transcript embedded in the ticket - it has been demonstrably wrong about this once already.
- When a ticket wants a `BackgroundService`-gated feature to "just work," check whether its
  enable-gate config key is set anywhere in the repo's `appsettings*.json` before assuming
  the periodic mechanism is live in production - `grep` the config key, not just the class.
