---
title: JengoMail board 37 roadmap foundation task (1455) never implemented while downstream tasks shipped
source: task 1456 (Conversatieweergave/threading), 2026-09-09
type: discovery
date_integrated: 2026-09-09
tags: [jengomail, board-37, dependency-chain, upstream-blocker, roadmap]
relevance_to_jengo: explains why most remaining board-37 tasks will hit the same blocker, and why several already-merged PRs quietly deviated from the roadmap's own architecture
---

# JengoMail board 37 roadmap foundation task never implemented

## Core Claims
1. Commit `19b555d` ("Superhuman-analyse + roadmap, tickets 1455-1470 op bord 37") created a
   sequential roadmap where task 1455 ("Fundament: achtergrond-sync + lokale cache") is the
   explicit shared foundation for 1456 (threading), 1458 (split inbox), 1462 (semantic index),
   1467 (contact panel), and 1468 (unified inbox) — its own description literally lists all of
   them as dependents.
2. As of 2026-09-09, task 1455 has zero implementation anywhere: no branch, no PR, no
   `CachedMessages`/`SyncService`/`threadKey` code in the repo (checked
   `JengoMail.Api/Models/Entities.cs` and `MailController.cs` directly — `GetMessagesAsync`
   still hits IMAP live, no cache layer exists at all).
3. Despite that, tasks 1461 (style profile), 1462 (semantic mail index, PR #4), 1466 (agenda
   instant event, PR #5), and 1467 (contact panel, PR #6) — all downstream of the same roadmap —
   have already been implemented and merged. They necessarily built against live IMAP directly
   rather than the cache foundation the roadmap assumed, since that foundation never existed.
4. Task 1456 (this task) was correctly routed to `blocked` per the standard PROSE-DECLARED
   PREDECESSOR protocol rather than re-implementing 1455's scope or building threading against
   live IMAP.

## Implications for Jengo
- Every remaining board-37 task whose description names 1455 as a hard predecessor (1456, 1458,
  1468, and likely others) will hit the identical block until 1455 actually gets dispatched and
  implemented — this is not a one-off, it's structural for the rest of the roadmap.
- Task 1455 itself should be prioritized/dispatched directly rather than waiting for the
  orchestrator to reach it in normal queue order, since it is the actual bottleneck for multiple
  other tickets.
- The tasks that already shipped (1461, 1462, 1466, 1467) did NOT wait for 1455 and instead
  implemented their own live-IMAP-based versions — this is fine as delivered scope, but means
  if 1455 is later implemented, those features may need a follow-up pass to actually benefit
  from the cache (they won't automatically get faster/cheaper just because 1455 ships later).

## Connections to Existing Knowledge
- Standard protocol: PROSE-DECLARED PREDECESSOR / UPSTREAM-DEPENDENCY SHORT-CIRCUIT (already
  baked into the TODO-dispatch prompt) — this doc is the concrete, board-specific instance of
  that pattern being triggered, not a new protocol.

## Actionable Takeaways
- A future session dispatched to 1455 should treat it as high-value/unblocking multiple tasks,
  not just "another todo."
- A future session dispatched to 1458 or 1468 should check this doc first and expect the same
  `blocked` outcome without needing to re-derive the dependency chain from scratch.

## Update 2026-09-09 — task 1455 implemented (PR #11)
Task 1455 is now implemented: `SyncState`/`CachedMessage` tables, `MailSyncService` background
delta-sync, `MailCacheService` cache-first reads + optimistic writes, wired into
`MailController`/`MailActionsController`. Live-verified against a real mailbox. See
[[sqlite-efcore-datetimeoffset-orderby-and-predicate-translation-1455]] for two real SQLite/EF
bugs caught during that verification.

The "implications" section above still holds for 1456/1458/1468: their predecessor now genuinely
exists, but per this doc's own point 3, tickets 1461/1462/1466/1467 already shipped against live
IMAP directly and will NOT automatically benefit from the cache — a future session picking up
1456/1458/1468 should build against the new cache from the start, and a separate follow-up would
be needed if 1462/1466/1467's live-IMAP paths should be migrated to use it too (not filed as of
this update — flag to a human/backlog triage if it matters before those diverge further).
