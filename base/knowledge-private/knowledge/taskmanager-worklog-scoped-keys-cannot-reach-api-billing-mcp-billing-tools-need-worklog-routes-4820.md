---
title: TaskManager worklog MCP - a worklog-scoped key can never reach /api/billing, so billing tools need /api/worklog routes (plus two latent idempotency bugs)
source: JengoWork task 4820 (<github-org>/taskmanager PR #275), 2026-10-04
type: pattern
date_integrated: 2026-10-04
tags: [taskmanager, worklog, mcp, billing, key-scopes, idempotency, ef-core, transactions]
relevance_to_jengo: Anyone adding an MCP tool or REST route for a worklog-scoped key, or putting another action behind the worklog idempotency filter, hits the same three traps.
---

# Worklog MCP tools for billing periods: three traps

Task 4820 added MCP tools for the evidence-based period summary and for billing-period get/preview/approve. The REST endpoints
already existed (tasks 4372, 4374), but three things were not visible from the ticket.

1. **A key with worklog scopes cannot call `/api/billing` at all.** `IamAuthorization.IsAdmin` is false for any key with
   `KeyScopes`, and a middleware in `Program.cs` answers `key_scope_confined` 403 for every path except `/api/worklog`, `/mcp`
   and `/api/auth/me`. `BillingController` needs `IsAdmin` (and `!IsAgentUser` for decisions). So "approve works for a
   `worklog:billing` key" is impossible against `/api/billing`. Fix: `WorklogBillingController` at
   `/api/worklog/billing-periods/{id}[/preview|/approve]`, behind `WorklogAccessFilter` + `WorklogWriteFilter`, marked
   `[WorklogRequires(WorklogScopes.Billing)]`. The logic moved out of `BillingController` into `BillingService`
   (`GetPeriodAsync`/`PreviewPeriodAsync`/`ApprovePeriodAsync`, returning a status + body) and the JSON shapers into `BillingJson`,
   so both surfaces return byte-identical bodies. Agent accounts are refused in the controller (`IsAgentUser`), because a
   billing-scoped agent key is possible: only a HUMAN admin may mint a `worklog:billing` key, but it can be minted for an agent.
2. **The idempotency fingerprint broke for any action with a `CancellationToken` parameter.** `WorklogWriteFilter.Fingerprint`
   JSON-serialized every `ActionArguments` value; a `CancellationToken` throws `NotSupportedException` (`IntPtr`). Existing
   worklog actions never took one, so it stayed latent. It now skips `CancellationToken` values.
3. **Nested transactions.** The write filter wraps the action in `Database.BeginTransactionAsync`; `BillingService.TryLockAsync`
   opened its own, which EF refuses. It now joins `Database.CurrentTransaction` when present (outer owns commit/rollback; a
   failed lock returns 409, which the filter rolls back whole). Verified live: a real approval with an Idempotency-Key locked
   the period and the replay recorded no second approval.

Also: an agent key cannot mint a `worklog:billing` key (403 "can only be granted by a human admin"), so a verification script run
with an agent key must skip that step or take a human admin key; and the dev-login cookie user in Development has NO admin
role, so a scratch instance needs users and keys seeded in SQLite (`Users`, `ApiKeys.TokenHash` = uppercase hex SHA-256 of the
token, `Scopes` = comma list) before `/api/apikeys` works.

Related: [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]] (scratch instance recipe),
[[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]] (the finish sequence).
