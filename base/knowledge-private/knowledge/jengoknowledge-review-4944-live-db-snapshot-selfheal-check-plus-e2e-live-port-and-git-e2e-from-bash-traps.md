---
title: Reviewing a JengoKnowledge schema/gate PR - verify the self-heal on a snapshot of the LIVE db, and the live-port / git-e2e / tool traps hit doing it
source: JengoWork task 4944 review (<github-org>/jengo-knowledge PR #48, merged aea73eb), 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [jengoknowledge, review, sqlite, selfheal, e2e, headless-verification, windows, git]
relevance_to_jengo: JengoKnowledge uses no EF migrations (EnsureCreated + guarded ALTER TABLE in Program.cs), so every PR that adds a column is only safe on a PRE-EXISTING database, which no fresh-DB test can show. Several sibling PRs on this board (4009, 4570, Marketing Machine chain) add columns next.
---

# Core claims

1. **Best self-heal check = boot the PR build against a snapshot of the real live db.** A fresh
   scratch DB always has the new column already (EnsureCreated), so it never exercises the
   `ALTER TABLE` branch or the startup ordering. The sibling recipe
   (`headless-verify-handwritten-schema-selfheal-via-old-branch-worktree-646.md`) builds an old-schema
   DB from an old-branch worktree; for JengoKnowledge a faster, more faithful variant is available
   because the live db is on the same host (its path comes from the deployed appsettings):
   - Take a consistent copy with SQLite's backup API on a READ-ONLY handle (never copy the file
     while the live process may hold a WAL):
     `python -c "import sqlite3; s=sqlite3.connect('file:<live-db-path>?mode=ro',uri=True); d=sqlite3.connect('C:/temp/<x>/live.db'); s.backup(d)"`
   - Confirm it really is the old schema first (`pragma table_info`), record row counts.
   - Boot the PR build against it: `ConnectionStrings__Default`, scratch `FileStorage__Root` and
     `GitMirror__Root`, `OpenAI__BaseUrl` pointed at a DEAD local port so the background services
     (entity extraction, embeddings) cannot call out, and `--Urls=http://<ip-address>:<free port>`.
   - Assert: healthy within seconds, new columns exist with the right nullability/default, row counts
     unchanged, new flag = 0 for every existing project, legacy rows' new columns still NULL.
   - Kill ONLY your PID, then DELETE the copy (it holds real customer data).
   For PR #48 this closed the author's own open caveat ("new columns only tried on fresh DBs"):
   95 projects / 679 versions, healthy in 2 s, zero rows changed.
2. **Every default in this repo points at the LIVE server.** `appsettings.json` has a fixed `Urls`
   binding (and that key beats `ASPNETCORE_URLS`, see
   `jengoknowledge-headless-verify-recipe-plus-urls-env-var-gotcha-4397.md`), every `tests/e2e_*.py`
   defaults `BASE` to the live local port, and `vite.config.ts` proxies `/api` to
   that port unless `VITE_PROXY_TARGET` is set. A bare run of any of them hits production.
   Always pass explicit throwaway URL + key, `--Urls=`, and `VITE_PROXY_TARGET`, and never kill the live instance.
3. **Drive git-based e2e suites from the Bash tool, not from the PowerShell tool.** The identical
   `e2e_git_push.py` hung on its first `git clone` (120 s timeout, server logged no error) when
   python ran inside the PowerShell tool session, and passed 42/42 when run from Bash against a
   fresh instance (same way `e2e_provenance_policy.py`'s real `git push` checks pass). Root cause
   not established (credential helper / env of the PowerShell session is the suspect); a hang with
   0 FAIL lines and a nonzero exit is a harness abort, not a pass - rerun before judging the PR.
4. **Suites that false-fail on a used instance** (e2e_mcp, e2e_versioning) need a FRESH instance
   each; a small runner that wipes a scratch dir, starts the DLL, waits for `/api/health`, reads the
   `ADMIN KEY` line from the stdout log, runs one suite, and `Stop-Process -Id <that pid>` is
   enough (4 suites, ~4 min). Bootstrap admin key has `OwnerUserId = NULL`, so versions written
   with it have no author user - attribution checks need user-owned `km_` keys.
5. **Tool quirks that cost time**
   - The PowerShell tool refuses any command containing `cmd /c rmdir ...` (rmdir is an alias for
     Remove-Item, `/c` is read as a path) and blocks the WHOLE command: nothing runs. To remove a
     `node_modules` junction without touching its target use
     `[System.IO.Directory]::Delete($path, $false)` after checking the ReparsePoint attribute.
   - A Vite started with a relative path (`node node_modules/vite/bin/vite.js --port N`) has no
     worktree path in its command line, so matching by worktree path misses it; match on
     `--port <N>` plus `vite`, verify the command line, then kill that PID only.
   - Posting a JSON body to the local coordinator (`/api/agents/<id>/worktree`) with backslashes
     inline in a Bash `-d '...'` string gets mangled ("invalid JSON body"); write the body with the
     Write tool and use `--data-binary @file`.
6. **Review lens that found nothing here but is the right checklist for a "shared gate" PR:**
   enumerate all callers of the gated function and all raw insert sites (grep `UploadAsync(`,
   `FileVersions.Add`) instead of trusting the PR's list; confirm the version/concurrency check runs
   BEFORE the gate (stale `expectedVersion` must win); probe a combined edit (content + rename, no
   message) to prove nothing is half-applied; probe whitespace-only input; confirm the rejection
   exception is not a subclass of whatever a sibling `catch` maps to a different status code.

## Implications for Jengo
Next JengoKnowledge PR that adds a column: do the live-snapshot boot (claim 1) as part of review,
not just a fresh-DB test, and say so in the verdict. Next time any e2e script from `tests/` is run,
read its `BASE` default first.

## Connections
- `jengoknowledge-provenance-policy-4944.md` (the feature itself, path map, outcome)
- `jengoknowledge-headless-verify-recipe-plus-urls-env-var-gotcha-4397.md` (Urls key, jk_session, VITE_PROXY_TARGET)
- `headless-verify-handwritten-schema-selfheal-via-old-branch-worktree-646.md` (old-schema variant)
