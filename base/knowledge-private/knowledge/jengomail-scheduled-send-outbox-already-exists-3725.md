---
title: JengoMail already has a scheduled-send mechanism (outbox queue) - drafts are IMAP messages, not a DB table
source: JengoWork task 3725 refinement session
type: discovery
date_integrated: 2026-09-19
tags: [jengomail, architecture, refinement, scheduled-send, outbox]
relevance_to_jengo: prevents re-speccing/re-building a scheduling mechanism JengoMail already has, and corrects a wrong architectural assumption baked into a backlog ticket's own "Technical notes"
---

# JengoMail scheduled-send outbox mechanism already exists

## Core Claims

1. JengoMail has **no `Draft`/`MailDraft` database entity at all**. A "draft" is just a
   normal IMAP message sitting in the mail account's `Drafts` special folder, addressed by
   `Folder` name + IMAP `Uid` — exactly like any other message.
2. JengoMail's backend (`JengoMail.Api`) uses EF Core with SQLite but has **no `Migrations/`
   folder anywhere** — schema is created via `Database.EnsureCreated()` plus hand-written
   idempotent raw SQL (`CREATE TABLE IF NOT EXISTS`, `ALTER TABLE ... ADD COLUMN` wrapped in a
   `TryExec` helper that swallows the "column already exists" exception) run at startup in
   `Program.cs`.
3. A working **scheduled-send / "send later" mechanism already exists**, but only for
   *composing new mail*, not for *editing an existing draft*:
   - `ComposeModal.tsx` (frontend) already has a "Verzending" (send timing) UI: a `<select>`
     with `now | tomorrow8 | monday8 | custom`, and for `custom` a plain
     `<input type="datetime-local">` — no date-picker library, that's the house convention.
   - It posts to `POST api/proposals/compose-send` with an optional `SendAt` (ISO 8601).
   - `ProposalExecutionService` parses `SendAt` (defaults to "in 30s" = the undo window if
     absent, rejects past timestamps) and inserts an `OutboxQueueItem` row
     (`Id, ProposalId, DueAt, Status ("queued"|"sending"|"sent"|"failed"), CreatedAt`).
   - `OutboxService` (a `BackgroundService`, `PeriodicTimer(10s)`) polls for
     `Status == "queued" && DueAt <= now` and calls `SmtpService.SendAsync(...)`.
   - `SendQueueBanner.tsx` already polls `GET api/proposals/outbox` every 4s and generically
     displays "gepland voor {date}" / a countdown / a cancel button for ANY queued item.
   - Cancelling is `POST api/proposals/{id}/cancel-send`, which deletes the `OutboxQueueItem`
     if it's still `"queued"`.
4. **`MailActionsController.SendDraft` (`POST api/accounts/{accountId}/drafts/send`) already
   routes through this same `OutboxQueueItem`/`OutboxService` pipeline** — it builds a
   `send_mail` `Proposal`, marks it pre-approved, and calls `ProposalExecutionService.ExecuteAsync`,
   which queues with the ~30s default delay. It just has no way today to accept a
   caller-chosen future `SendAt`, and `DraftEditor.tsx` (the draft-editing UI, opened from
   `MailView.tsx` when a message in the Drafts folder is opened) has no scheduling UI at all —
   just an immediate "Verstuur" button.
5. There is no Quartz/Hangfire/cron dependency anywhere in the backend. All periodic work
   (`OutboxService`, `RuleSweepService`, `ReminderSweepService`, `MailSyncService`,
   `StreamClassifyService`, `EmbeddingIndexService`, `StyleProfileRefreshService`,
   `BriefingService`) is a hand-rolled `BackgroundService` using `PeriodicTimer`, each spinning
   up its own DI scope per tick via `IServiceScopeFactory`.

## Key Concepts

- **Outbox queue** = JengoMail's one general-purpose "do this later" primitive
  (`OutboxQueueItem` + `OutboxService`). Any future "send/do X automatically at time Y" feature
  in this codebase should be evaluated against reusing this queue before assuming new
  infrastructure is needed.
- **Draft = IMAP message, not a row.** Any spec/ticket that talks about "the Drafts table" for
  JengoMail is working from a wrong mental model — there isn't one.

## Architecture / Mechanism

```
ComposeModal.tsx --(SendAt)--> POST /api/proposals/compose-send
                                      |
                                      v
                         ProposalExecutionService.ParseSendAt
                                      |
                                      v
                          INSERT OutboxQueueItem (DueAt, Status=queued)
                                      |
                    OutboxService (PeriodicTimer 10s) polls DueAt<=now
                                      |
                                      v
                            SmtpService.SendAsync(...)

MailActionsController.SendDraft --(no SendAt param yet)--> same ProposalExecutionService path,
                                                            hardcoded ~30s undo delay
```

## Implications for Jengo

A backlog ticket's own "Technical notes" (or "Problem"/"Solution" prose) describing the
INTENDED implementation is a hypothesis authored without reading the code, not a source of
truth — it can be flatly wrong about what exists. On JengoWork task 3725 ("Scheduled send for
drafts"), the ticket's technical notes said to add a new `ScheduledAt` column to a "Drafts
table" and a new `IHostedService` polling every minute. Both assumptions were false: there is
no Drafts table, and a send-later `IHostedService` (`OutboxService`) already exists and ticks
every 10s. Always dispatch a codebase-exploration pass (Explore agent or direct grep) before
trusting a backlog ticket's own stated technical approach, even when the ticket already
"sounds" concrete and specific — concrete-sounding technical notes are not evidence they were
written by someone who read the code.

## Connections to Existing Knowledge

- See the JengoMail entries already indexed in `MEMORY.md` (e.g.
  `jengomail-3304-blocked-predecessor-1456-fixed-in-place.md`,
  `jengomail-ownership-column-migration-sibling-merge-gaps-3215.md`) for other JengoMail
  schema/migration quirks (raw-SQL self-heal, no EF migrations).
- General pattern this instantiates:
  `refinement-decision-proposal-not-bare-diagnosis-1573.md` — reframing a wrong technical
  approach discovered during refinement doesn't need a needs-input round-trip when the
  investigation itself yields a confident, well-grounded answer (here: reuse the outbox
  queue). A DECISION PROPOSAL / needs-input detour is reserved for genuine either/or calls
  only the owner can make, not for "the ticket's premise was wrong and I know the right premise."

## Actionable Takeaways

- Any future JengoMail ticket that asks for "do X automatically at a scheduled time" should
  default to reusing `OutboxQueueItem`/`OutboxService`, not proposing new scheduling
  infrastructure.
- Any future JengoMail ticket that references "the Drafts table" should be treated as
  suspect until verified — drafts are IMAP messages, not database rows.
- When a refinement investigation overturns a ticket's own named technical approach for
  something both simpler and already-proven in the same codebase, write the corrected
  approach straight into "Technical notes" as a stated correction (with reasoning) and move
  to `refined` — this is normal refinement judgment, not a the owner-only decision.
