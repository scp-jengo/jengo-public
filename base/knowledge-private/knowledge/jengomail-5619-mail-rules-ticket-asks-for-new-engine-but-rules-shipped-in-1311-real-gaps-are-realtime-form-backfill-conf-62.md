---
title: JengoMail 5619 "mail rules engine" ticket describes a feature that shipped in task 1311 - the real delta is real-time apply, a form UI and a full-inbox backfill
source: JengoWork task 5619 (JengoMail board 37), BACKLOG refinement, 2026-10-15
type: refinement-finding
tags: [jengomail, refinement, rules-engine, duplicate-of-shipped, spam-blocklist, stale-local-clone]
---

# 5619: ticket asks for a new rules engine, one already exists

## Core claims
1. The ticket ("generic rule engine: from/subject/domain -> move/label/mark read, UI, backfill + real-time") reads like greenfield work, but `MailRule` + `RulesController` (CRUD + run-now) + `RulesService` + `RuleSweepService` + `RulesView.tsx` have been on develop since task 1311 (done). `olderThanDays` was added by 3234.
2. What is genuinely missing (verified on `origin/develop`, not the stale local clone):
   - **No real-time hook.** `MailSyncService` only calls bounce detector, DMARC guard and spam filter after a sync. `RunRulesAsync` is called only by `RuleSweepService` (now 60 min via `appsettings.json`, so 3234's "disabled by default" finding is outdated) and the manual Run-now button.
   - **UI is raw JSON text inputs** (`RulesView.tsx`), no edit, no folder picker.
   - **Backfill = newest 100 per rule** (`take: 100`, INBOX only).
   - **Cache not updated after a rule move** - `RulesService` has no `MailCacheService`; `MailActionsController` calls `RemoveAsync`, rules do not.
   - **Missing target folder = rule fails** (`GetFolderAsync` throws, rule reports -1); `CreateFolderAsync` exists.
   - `To` and `bodyContains` are documented in the entity comment but never matched.
3. The ticket's "builds on the blocklist task" premise is stale: spam sender allow/block lists, the sync hook that applies them to new INBOX mail, a dry-run/apply backfill scan (`SpamFilterPanel.tsx`, `api.scanSpam`) and MCP `block_sender`/`allow_sender` shipped with 4954/5051/5479. Sibling backlog task 5617 (domain blocklist) therefore looks largely duplicate; flagged in the 5619 comment, not touched.
4. The spam hook in `MailSyncService` (INBOX only, only `insertedUids`, never during `needsBackfill`, best-effort try/catch) plus `SpamSyncHookTests` is the template for the real-time rules hook.

## Decision defaults applied (refined, conf 62)
No regex, no body match, no separate "label" action (IMAP folders are the labels; Split Inbox streams from 1458 cover AI labels). First rule that moves/deletes wins. Sweep stays as a safety net.

## Actionable takeaways
- Before refining any JengoMail "build X" ticket, list board 37 `done` tasks and grep `origin/develop` for the noun first - the board has 100+ shipped tasks and tickets written from memory often re-request them.
- The local clone `<jengo-root>mail` was 92 commits behind `origin/develop`; use `git show origin/develop:<path>` / `git grep ... origin/develop`, never the working tree.
- Description cap trap: a 6-section spec easily lands at 2.6k chars; the 2485 cap needs a trim pass before the PUT, not after a failed one.

## Connections
- [[jengomail-rules-engine-no-age-condition-sweep-disabled-by-default-3234]] (its "sweep off by default" claim is now stale: `Rules:SweepMinutes` = 60)
- [[jengomail-rulesservice-age-condition-reuses-mailkit-test-seam-3234]]
- [[jengomail-spam-filter-4954-domain-authentic-brand-impersonation-spam-dmarc-cannot-catch-explainable-score-calibrated-on-real-inbox]]
