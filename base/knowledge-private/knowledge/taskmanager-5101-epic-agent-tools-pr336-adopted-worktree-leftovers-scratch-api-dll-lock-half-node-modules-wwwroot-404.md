---
title: Task 5101 (EH-04 epic agent tools) - PR #336 finished from a dead session; what a dead session leaves in a worktree
source: taskmanager task 5101, PR <github-org>/taskmanager#336, 2026-10-14
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, epics, mcp, worktree, dead-session, scratch-api, node-modules, playwright, confidence-hold]
relevance_to_jengo: adopting a dead session's worktree is routine; these three leftovers each cost a confusing detour
---

# Task 5101 - epic agent tools, finished from a dead session

## What shipped (PR #336, task held at busy by the confidence gate)

13 epic MCP tools (`mcp-server/epic-tools.js`), the rule "an agent never accepts or reopens a completed epic" enforced
in the API (not only by omitting a tool: `403 epic_human_decision_required`, audited as `epic_agent_denied`), audit rows
with `ActorIsAgent` + `ApiKeyId`, `EpicTraceLinks` (Knowledge / Meet sources), `epic_id` on the v2 shim, and a
"Sources and history" section in the drilldown. The earlier session had committed backend + MCP and left the UI
uncommitted; its newest file was 14 h old, so it was adopted (checkpoint commit, merge develop, only
AGENT_PROGRESS.md conflicted - with diff3 markers, see below).

## Three leftovers a dead session leaves behind

1. **Its scratch API still runs and locks the worktree's DLL.** `dotnet build` fails with MSB3027/MSB3021 "TaskManager.Api.dll
   ... locked by .NET Host (PID)". `Get-CimInstance Win32_Process -Filter "ProcessId=<pid>"` showed the command line
   (`...\taskmanager-5101\TaskManager.Api\bin\Debug\net10.0\TaskManager.Api.dll --urls http://<ip-address>:5517`), created
   hours before. A process whose command line points into THIS task's worktree is safe to stop by PID; never by image name.
2. **`node_modules` is half-installed** (371 entries, no `.bin`, a `.tmp` dir). Symptoms: `tsc -b` prints dozens of
   `TS7016 lucide-react` errors that look like a real typing problem, and `npx vitest` says "not recognized". Fix: a
   foreground `npm ci` (about 5 minutes here). Do not judge the code from tsc output before that.
3. **A scratch API started BEFORE `npm run build` serves 404 for `/` and every SPA route** (the web root is fixed at
   startup), so Playwright sees a blank page with no console error but a 404 on the document. Build the frontend first, or
   restart the API after building.

## Other details worth keeping

- `git merge` here writes **diff3 conflict markers** (`<<<<<<< ours`, `||||||| base`, `=======`, `>>>>>>> theirs`). A
  script that slices on `<<<<<<<` / `=======` / `>>>>>>>` only keeps the base section and corrupts the file; include the
  `|||||||` marker. For AGENT_PROGRESS.md the right resolution is theirs first, then your own entry last.
- Seeding a scratch DB for an MCP/agent check: boot the API once (dev cookie via `/api/auth/login` creates user 1), then
  insert an agent `Users` row (`IsAgent=1`) and `ApiKeys` rows with `TokenHash = SHA256(token)` UPPER-hex straight into
  SQLite; `mcp-server/verify-epics.mjs` takes `TASKMANAGER_API_KEY` (agent) + `VERIFY_HUMAN_KEY` (person).
- The Playwright check on a phone found a real defect no unit test covers: the new `<summary>` was 28 px high.
  `epicsLocale.test.ts` (EN/NL parity) flags a product name ("Knowledge") as untranslated - add it to `SAME_IN_BOTH`.
- The dev user on a scratch DB is no approver, so `/api/approvals` answers 403 on every page; a "no failed request" check
  must exclude it or it never passes.
- Board 3: `todo -> review` is not an allowed transition (hop through `busy`), and `implementation_confidence` 74 < 80
  parks the task in `busy` with a server `[CONFIDENCE]` comment. That is the mechanism working: the honest score is the
  signal, do not raise it to get past the gate; the PR is already ready, a human approves in the task panel.

## Connections

- [[taskmanager-5099-4489-pr292-pr249-ready-stale-unstick-diagnosis]] - same parked-at-busy outcome on the portfolio PR.
- [[a client-platform-frontend-worktree-missing-node-modules-junction-fix]] - the same "node_modules not usable in a worktree" family.
- [[feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first]] (memory) - rebuild before judging a reused worktree.
