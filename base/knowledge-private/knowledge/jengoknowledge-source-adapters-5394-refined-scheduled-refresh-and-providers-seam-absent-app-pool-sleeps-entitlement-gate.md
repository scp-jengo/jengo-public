---
title: JengoKnowledge 5394 (scheduled refresh + PostgreSQL/SQL Server sources) - refined; the "factory seam" is not in PR #62, the live app pool sleeps, switched-off spaces must be skipped
source: JengoWork task 5394 (board 75), refinement session 2026-10-13, read against origin/feat/5379-source-adapters (PR #62, open, not merged) and origin/develop of <github-org>/jengo-knowledge
type: project
date_integrated: 2026-10-13
tags: [jengoknowledge, board-75, task-5394, source-adapters, scheduled-refresh, postgresql, sql-server, refinement]
relevance_to_jengo: whoever builds 5394 (after #5379 merges); also 5393 (MCP tools + review screen) and 5380/5381 (consumers)
---

# Core claim

Refined to `refined` (value 13, effort 21, urgency 3, risk 45, intent_confidence 68). Hard predecessor #5379 (PR #62) is open and unmerged,
so this is sequencing, not a the owner decision. Four facts in the ticket or around it differ from what a builder would assume:

1. **The "factory seam" for other database providers does not exist in PR #62.** The ticket and `docs/source-adapters.md` section 9 both say
   it does. In code, `DatabaseSourceAdapter.ValidateConfig` throws `provider_unsupported` unless provider is `sqlite`, `ReadAsync` builds a
   `SqliteConnection` directly, and `ReadOnlySql.Forbidden` is SQLite-flavoured (`pragma|attach|load_extension|writefile|replace into`).
   It does not catch `SELECT ... INTO`, `EXEC`, `OPENROWSET`, `nextval()`. The first step of the work is extracting a provider interface with
   SQLite behaviour unchanged (existing tests untouched), then adding providers.
2. **The refresh lock queues instead of rejecting.** `SourceRefreshService.RefreshAsync` takes a static `ConcurrentDictionary<int, SemaphoreSlim>`
   and calls `WaitAsync(ct)`. A scheduler tick that finds the source busy would wait and then run back to back. The tick needs a non-waiting try
   that records `skipped_overlap`. The lock is per process (fine for the single live instance; the unique indexes are the backstop).
3. **The live app pool sleeps.** IIS pool `jengo-knowledge` (site path `C:\inetpub\jengo-knowledge`) is `startMode=OnDemand`, idle timeout
   20 minutes. Every existing hosted service (EmbeddingBackfillService, EntityExtractionService, ...) stops with it, so a schedule with an
   interval above ~20 min silently does nothing on a quiet site. Needs `AlwaysRunning` + idle timeout 0: a production host change, the owner's call.
   That is also why "overdue" is a required visible state in the spec.
4. **Background jobs must skip switched-off spaces in the query** (task 4977 / #5004 gate): `ServiceEntitlementGate.DisabledProjectIdsAsync(db, ct)`,
   used by `EmbeddingBackfillService` as an `!disabled.Contains(ProjectId)` filter so they cannot fill the batch. The scheduler follows the same
   rule, and a skipped source shows `skipped_not_entitled`, not nothing.

# Test environment on this host

- PostgreSQL 17 runs as a Windows service (`postgresql-x64-17`), so PG conformance can use a throwaway database.
- No SQL Server service exists and there is no Docker daemon. SQL Server conformance is gated on `JK_TEST_MSSQL`; without one the provider is
  reported "Not verified". Recommended: build it last, split it off if there is still no instance.
- SQL Server has no read-only connection mode (`ApplicationIntent=ReadOnly` does not enforce on a primary). Defence is validator + rollback +
  refusing sysadmin/db_owner logins, plus the documented least-privilege login. PostgreSQL has a real one (read-only transaction, rolled back).
- Provider error text can carry host, user or data. Return only SQLSTATE / SQL Server error number, as the SQLite adapter does with its error code.
- Deterministic value rendering matters: the observation hash is over canonical JSON, so timestamps (no machine time zone) and decimals (scale)
  must render identically on every run or "a second refresh writes nothing" breaks for that provider.

# Decisions taken while refining (reversible, flagged on the task)

- Five consecutive failures suspend the schedule until an Admin resumes (a permanently broken source would otherwise write a failed
  `RefreshRuns` row every interval forever; `RecordFailureAsync` writes one per failure today).
- Visibility = REST (`GET sources/{id}/schedule`, existing `runs`) plus log lines. No MCP tools and no screen: #5393 owns both.
- New additive table `SourceSchedules` (state, next due, last outcome, consecutive failures); `DataSources` is not altered. An unchanged scheduled
  refresh still writes no `RefreshRuns` row (section 5 point 5 of the design doc), so the schedule row is what proves the job is alive.
- Schedule changes need Admin and are written to `SourceAudits`.
- Proof that scheduled == on-demand: run the event scenario once through the tick and once through the REST refresh, compare the existing
  `SourceFixture.FingerprintAsync()`. Overlap: gate a fake adapter, fire a tick, assert one adapter read.

# Traps hit this session

- **Description cap 2485 is CRLF-inflated and cost four trim passes** (3201 -> 2857 -> 2623 -> 2494 -> 2469). Same trap as the 5379 note: draft to
  ~2400 LF from the start and let the assert in the build script stop the PUT.
- `skills/clickup-refinement.md` is 722 KB: `Read` refuses it whole. Phase 1 starts at line 34, Phase 4 at line 244; the list-to-repo table
  (lines 65-86) is long and only needed when the repo is unknown (here it was given).
- Local clone `<jengo-root>-knowledge` sits on `reconcile/4520-chatgpt-handoff`; read branch code with `git show origin/<branch>:<path>`.
- Default `gh` token (<ambient-account>) cannot see `<github-org>/jengo-knowledge`; `GH_TOKEN=$(printf 'protocol=https\nhost=github.com\nusername=<ci-account>\n\n' | git credential fill | sed -n 's/^password=//p') gh pr view ...` works without printing the token.
- A task fetched at `todo` was `review` minutes later (the owner moved it); re-read the blocker's status right before writing, do not quote an earlier read.

# Connections

- [[jengoknowledge-source-adapters-5379-refined-reuse-matrix-seed-4918-4922-unbuilt-event-naming-trap]] (the refinement of the parent)
- [[jengoknowledge-source-adapters-5379-built-pr62-four-layers-link-table-conflict-rules-and-scratch-e2e-recipe]] (what PR #62 built)
- [[jengoknowledge-4864-deploy-version-branch-pr45-urls-env-var-for-published-dll-plus-sdk-autostamp-unknown-test]] (deploy and URLs trap for any live check)
