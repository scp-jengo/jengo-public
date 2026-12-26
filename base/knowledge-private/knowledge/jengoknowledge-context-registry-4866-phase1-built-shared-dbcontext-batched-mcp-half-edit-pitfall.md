---
title: JengoKnowledge AI Context Registry phase 1 built (PR #41) - the shared-DbContext half-edit pitfall in batched MCP calls, and the design calls it forced
source: JengoWork task 4866 (TODO implementation), <github-org>/jengo-knowledge PR #41, JengoKnowledge.API/Services/Context*.cs
type: pattern
date_integrated: 2026-10-04
tags: [jengoknowledge, context-registry, efcore, dbcontext, mcp, batching, sqlite, testing, windows-headless]
relevance_to_jengo: the next JK feature that mutates tracked EF entities from MCP/REST (4867 adapters, 4868 UI backend, 4869 connectors) inherits this pitfall and this test recipe
---

# Core Claims

Phase 1 of the per-user AI Context Registry shipped as PR #41 (refined spec: see
[[jengoknowledge-context-registry-4866-refined-phase1-mcp-bridge-forces-project-slug]]). Four tables
(`ContextResources`, `ContextSubjectRoutes`, `ContextAudits` + a small `ContextProfiles` for the
summary/version), `ContextSecretGuard`, a resolver that re-reads `ProjectAccessService` on every call,
a bootstrap, a JK-membership adapter that only proposes, REST `/api/context/*` and 12 native MCP tools.
Verified: dotnet test 89/89 (59 new), new e2e 88/88, existing e2e_sharing/teams/mcp unchanged.

**The pitfall (found by reasoning, then pinned with a test): one scoped `KnowledgeDbContext` serves a
whole request, and `McpController.Post` accepts a JSON-RPC ARRAY, running every call in it through the
same context.** A service method that assigns to a tracked entity and THEN fails validation (secret
guard on a later field, "project admin required" after the authority was already set) leaves that
entity dirty in the change tracker; the next call in the same batch, even an unrelated profile update,
calls `SaveChanges` and silently persists the half-edit. Nothing throws. The same applies to a failed
insert left in `Added` state. Fix used here: wrap the validate-and-assign block in
`try { ... } catch (ContextException) { db.Entry(r).State = EntityState.Detached; throw; }`, and detach
an `Added` entity when its `SaveChanges` fails. Cleaner alternative when writing new code: compute all
new values into locals first, validate, then assign. The pre-existing `Audit()` in McpController already
documents the same hazard in its comment (fresh factory context for the audit row).

Regression test shape (works for any future tracked-entity mutation): update with a FIRST field that
is valid (title) and a LATER field that fails (purpose = secret), assert the exception, then run an
UNRELATED write on the same context, then assert the original value from a SECOND `KnowledgeDbContext`
built on the same SQLite connection (a read on the same context returns the dirty tracked instance and
hides the bug).

# Design calls worth knowing (all in the PR body, none were in the ticket)

- Identity is the JK user (session user or personal `km_` key owner); `OidcSub` is reported, not
  required, because local password users exist. Unowned keys, even admin, get `403 no_user_context`.
- Non-JK visibility = `owner_and_agents` | `owner_session_only` (hidden from keys). JK projects follow
  live membership, archived projects are omitted from routing.
- Ambiguity = tie on (explicit route precedence, authority) for the TOP slot of a subject matched at
  >= 75% of its words; a weak (>= 50%) match ranks but never raises a flag. Ordering is subject match
  strength, then rank in the subject group, then authority, then text relevance, so a canonical source
  can never be listed under a weaker one because its title shares fewer query words.
- "primary/canonical on a JK project needs Admin/Owner scope on it" is enforced on create, on an
  authority RAISE in update, and on approve; an unrelated wording edit is not blocked by a lost role.
- Registry audit goes to its own `ContextAudits`, never `KnowledgeAudits`, because that table stores raw
  tool arguments and would retain a rejected secret.

# Verification recipe (headless, Windows) - additions to [[jengoknowledge-headless-verify-recipe-plus-urls-env-var-gotcha-4397]]

- Unit tests with real services: `new SqliteConnection("DataSource=:memory:")`, `Open()`, pass it to
  `UseSqlite(conn)`, `EnsureCreated()`. The test project already gets EF Sqlite transitively through the
  API project reference. Build `ProjectAccessService.Caller(apiKeyId, userId, ownerUserId, isAdmin)` by
  hand: a session user is `(null, id, null, admin)`, an agent key is `(keyId, null, ownerId, admin)`.
- A self-heal test that matters: `DROP TABLE` the new tables on the live-shaped DB, run the heal twice,
  and compare `PRAGMA table_info` column sets with the `EnsureCreated`-built schema.
- Throwaway server: build once, then `Start-Process dotnet bin\Debug\net10.0\JengoKnowledge.API.dll
  --urls http://<ip-address>:<port> -PassThru` from PowerShell, write the PID to a file, kill ONLY that
  PID. Running the dll (not `dotnet run`) gives a single PID and lets `dotnet build/test` rebuild only
  after you stop it (bin\Debug is locked while it runs).
- `python -c "...\"...\"..."` inside the PowerShell tool breaks on nested quotes; write a small `.py`
  file with the Write tool instead.
- `tests/e2e_mcp.py` takes 4+ minutes WITHOUT an OpenAI key (24x5s wait loops for embedding/extraction)
  and prints nothing until exit when piped; a `timeout 170` run is killed mid-way and leaves state that
  makes the next run on the SAME DB report false "File not found" failures. Run it unbuffered
  (`python -u`) against a FRESH DB, with an `exit=` sentinel line, and wait with a Monitor until-loop;
  a bare `( ... ) &` inside a `run_in_background` Bash returns immediately and the completion
  notification fires before the script does.

# Connections to Existing Knowledge

- [[jengoknowledge-ai-tool-only-capability-no-ui-pattern-4570]] - the registry is REST+MCP-only on
  purpose; UI is #4868.
- [[jengoknowledge-context-registry-4870-agi-wiring-premise-wrong-dispatch-has-no-user-the owner-rejected]]
  - the registry's consumers are user-facing assistants, not AGI workers.
- [[reconciliation-loop-shared-dbcontext-atomic-save-not-a-crash-window-338]] - same family: what a
  shared DbContext does and does not make atomic.
