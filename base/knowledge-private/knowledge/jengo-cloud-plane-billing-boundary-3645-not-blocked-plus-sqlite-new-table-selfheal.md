---
name: jengo-cloud-plane-billing-boundary-3645-not-blocked-plus-sqlite-new-table-selfheal
description: Task P/3645 (billing-provider-boundary) shipped despite a dependency map saying "P na M" — Charge already existed from a merged predecessor; plus a simpler SQLite self-heal pattern for a whole new table (not just a new column)
metadata:
  type: project
---

Task 3645 ([Besturingsvlak] P: billing-provider-boundary, provider-neutraal, JengoWork board
31, jengo-cloud-plane) shipped PR #10: `Charge -> SettlementIntent -> IBillingProviderAdapter`,
testmode-only, admin-gated settle endpoint. Two things worth keeping for future sessions on
this task family (and the SQLite pattern for any similarly-structured repo).

## Not actually blocked despite the epic's own dependency map

The epic's single dependency comment (posted identically on every letter-task 3629-3647) reads
"P na M" — task P depends on task M (configureerbare pricing-engine / rate cards, 3642), which
was still `todo` when 3645 was dispatched. Per the PROSE-DECLARED PREDECESSOR check in the TODO
dispatch prompt, a `todo` upstream normally means route straight to `blocked`.

Two pieces of evidence overrode the literal dependency-map reading before implementing:

1. **The consumed entity already existed.** `Charge` (with exactly the `Status` values
   `estimated|finalized|invoiced|settled` this boundary needed) was already modeled — not just
   planned — in B/3631's initial bootstrap commit, reviewed and merged to `testing`. M's actual
   job is computing REAL charge amounts from usage+rate-cards; P only needed a `Charge` ROW to
   exist, which the domain model already supported (synthetic/seeded rows are enough to prove
   the E2E chain works with a testmode adapter — that's the literal Done-when).
2. **The live codebase already named this task as the unblock mechanism.** `Program.cs`'s
   onboarding endpoint (`/api/onboarding`) has a standing comment: paid-plan subscriptions are
   created as `pending-activation` and "activering loopt via de billing-boundary (taak P) of
   een platform-admin" — i.e. a DIFFERENT part of the same codebase was already waiting on this
   exact task, which is the opposite of "structurally blocked".

**How to apply:** on any epic-style dependency map (a single comment listing `X na Y` pairs
across a whole task tree), don't stop at "is Y in a terminal-success status" — check whether the
CONSUMING task actually needs Y's full deliverable, or just needs the SHAPE/SCHEMA Y's
predecessor already produced. Grep the live codebase for the blocked task's own name/letter (a
prior task often leaves a breadcrumb comment naming exactly what it's waiting on, as here) before
accepting a stated dependency at face value. This is the same "a citation is a claim to verify,
not a fact to inherit" principle as [[jengo-cloud-workspace-3630-architecture-doc-review-stale-task-id-crossref]],
applied to a dependency claim instead of a task-ID citation.

Wiring the onboarding `pending-activation` flow to actually CALL this new boundary is still
real, deferred work — left for once M lands, noted in the PR and AGENT_PROGRESS.md rather than
attempted here (would have meant guessing at real charge amounts, M's actual job).

## SQLite self-heal for a whole NEW TABLE is simpler than the existing column pattern

This repo (and several sibling `.NET 8 + SQLite` repos in the JCW/taskmanager family) already
has an established self-heal pattern for a new COLUMN on an EXISTING table, because
`Database.EnsureCreated()` does nothing once a database file already exists (it only builds the
full schema from scratch on a genuinely brand-new file) — confirmed via `pragma_table_info`
check + `ALTER TABLE ADD COLUMN`, guarded because SQLite has no `ADD COLUMN IF NOT EXISTS`.

For a whole NEW TABLE added after the first deploy, that ALTER-COLUMN dance is unnecessary
overkill — SQLite supports `CREATE TABLE IF NOT EXISTS` and `CREATE INDEX IF NOT EXISTS`
natively. A single raw-SQL block using `IF NOT EXISTS` is simultaneously: a no-op on a fresh dev
DB where `EnsureCreated()` already built the table from the current EF model, AND the actual
table-creation mechanism on an already-existing production DB where `EnsureCreated()` skipped
it entirely. No `pragma_table_info`-style existence check needed first — `IF NOT EXISTS` already
handles it.

**Verification method used (worth reusing):** don't trust this self-heal path from
`WebApplicationFactory` tests alone — those always start from a genuinely fresh `:memory:`
SQLite DB where `EnsureCreated()` builds everything regardless, so they never actually exercise
the `IF NOT EXISTS` fallback branch. To prove it really works against a pre-existing DB: check
out the OLD commit (pre-change) in a second detached worktree, run its compiled binary once
against a scratch file-backed SQLite DB (`Data Source=C:/temp/.../cloudplane.db` — note the
MSYS-path trap, `/c/temp/...` silently fails to open on Windows .NET, use `C:/...` form) to get
the pre-change schema, kill it by its specific listening PID (`netstat -ano | grep <port>`,
never a broad image-name kill on this shared host), then run THIS branch's binary against that
same file and confirm via `python -c "import sqlite3; ..."` that the new table now exists with
the expected DDL. See [[headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser]]
for the general "seed the OLD schema before trusting a self-heal path" principle — this is its
new-table variant, not just new-column.
