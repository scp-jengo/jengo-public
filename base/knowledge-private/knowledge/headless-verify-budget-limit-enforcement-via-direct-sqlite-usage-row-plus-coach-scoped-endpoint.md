---
title: Verify AI-spend budget-limit enforcement live without a real LLM key or a deelnemer login
source: JengoWork task 416 (coachingplatform, board 8), PR #18
type: pattern
date_integrated: 2026-08-22
tags: [headless-verification, coachingplatform, sqlite, budget-limits]
relevance_to_jengo: reusable technique whenever a task needs live proof that a spend/budget/quota-limit check actually blocks at the threshold, in a repo with no real provider API key configured in the dev environment and where the limit is checked per-actor (tenant/participant/user)
---

# Verify AI-spend budget-limit enforcement live without a real LLM key or a deelnemer login

## Core Claims
1. A pre-call budget/limit check (block the action before it costs anything) can be proven
   live end-to-end without ever calling the real paid provider — the check itself runs
   BEFORE the provider call, so a dev environment with no API key configured
   (`llmGekoppeld: false`) still exercises the exact same code path.
2. The one real ingredient needed is realistic PAST usage data crossing the threshold.
   Insert it directly into the SQLite usage-ledger table via a raw `sqlite3`/`python -c`
   write (matching the app's own column shapes) rather than trying to generate it through
   dozens of real chat turns.
3. When the limit is checked per-actor (e.g. per-tenant AND per-participant, independently)
   and one actor requires a login this session doesn't have credentials for (a
   participant/end-user account with no known password, only a coach account), pick an
   endpoint that is scoped to that actor's ID but authorized under a DIFFERENT, available
   role — e.g. a *coach*-authenticated, *participant*-scoped endpoint
   (`POST /api/deelnemers/{id}/plan/coach-chat`) exercises the exact same
   `AiLimietService.Controleer(participantId)` call as the participant's own chat endpoint
   would, without needing the participant's own JWT at all.
4. After the test, revert ALL synthesized rows via `git checkout -- <tracked db file(s)>`
   (including `-wal`/`-shm` sidecar files if the repo tracks SQLite in non-rollback-journal
   mode — check `git status` for them specifically, a plain `git checkout` on just the
   `.db` file can silently leave the WAL replaying stale writes back in on next open).

## Key Concepts
- **Pre-call gate vs. post-call metering**: a budget/quota FEATURE that blocks before
  spending is testable without the paid resource; a feature that only records what a call
  already cost is not (it needs the real call to have something to record).
- **Actor-scoped check, role-scoped endpoint**: many multi-tenant apps expose the same
  underlying per-entity check from more than one endpoint at different auth levels (an
  admin/coach panel that acts "on behalf of" an entity, and the entity's own self-service
  endpoint). Either exercises the shared service method identically.

## Architecture / Mechanism
```
python -c "
import sqlite3, datetime
conn = sqlite3.connect(r'C:\path\to\tenant.db')
c = conn.cursor()
c.execute('INSERT INTO UsageLedger (Tenant, ActorId, Type, Cost..., Tijdstip) VALUES (?,?,?,?,?)',
          (tenant_slug, actor_id, 'some-action', over_threshold_amount, datetime.datetime.now().isoformat()))
conn.commit()
"
# then call the real HTTP endpoint that runs the check — expect the "nette melding"/block
# response instead of the normal success/fallback response
curl -X POST http://localhost:<port>/api/<actor-scoped-endpoint> -H "Authorization: Bearer <available-role-token>" ...

# cleanup — restore the tracked fixture to its committed state
git checkout -- data/tenants/<tenant>/coach.db data/tenants/<tenant>/coach.db-wal data/tenants/<tenant>/coach.db-shm
```

## Implications for Jengo
- Don't skip live verification of a limit/budget feature just because the dev environment
  has no real paid-API key — the block itself is provable without ever reaching the
  provider, as long as the check is a genuine pre-call gate (confirm this from the code
  before relying on the shortcut; a POST-call metering feature genuinely does need real
  usage).
- When the actor needing the test has no known login, look for a same-service-method,
  different-auth-level endpoint before concluding the path is unverifiable.
- Always `git status` the specific tracked DB file(s) AND their WAL/SHM sidecars
  (`-wal`/`-shm`) after any live-server test session that wrote to a git-tracked SQLite
  fixture, before committing — a single `git checkout` on the main `.db` file alone can
  leave stale WAL data that gets replayed back in on the next open.

## Connections to Existing Knowledge
- Sibling to the CLAUDE.md "headless orchestration, no browser" pattern family (many
  `headless-verify-*` entries already documented) — this is the budget/quota-limit variant
  of that same "prove it live without the expensive/unavailable real dependency" family.
- Same session also surfaced
  `coachingplatform-json-omit-null-vs-frontend-strict-null-checks-416.md`.

## Actionable Takeaways
- For any future budget/spend/quota-limit feature verification: synthesize past-usage rows
  directly in the ledger table, then hit the real pre-call-gated endpoint — no provider key,
  no extra login needed if a role-scoped alternate endpoint exists.
