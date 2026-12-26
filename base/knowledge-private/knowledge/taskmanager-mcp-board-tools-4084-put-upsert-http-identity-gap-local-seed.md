---
title: TaskManager MCP board tools (task 4084) - PUT /api/boards is a full upsert, HTTP-mode MCP acts as the service key, and how to verify the MCP server locally
source: JengoWork task 4084 (board 3), PR <github-org>/taskmanager#169, 2026-09-24
type: discovery
date_integrated: 2026-09-24
tags: [taskmanager, jengowork, mcp, boards, authorization, verification-recipe, api-shape]
relevance_to_jengo: three reusable facts for any future TaskManager MCP / API-consumer task - a partial-update trap on the board endpoint, a pre-existing transport-level identity gap that every MCP write tool inherits, and a working local verification recipe for the Node MCP server
---

# TaskManager MCP board tools (task 4084)

## Core Claims
1. `PUT /api/boards/{id}` (BoardsController.Update) is a full upsert, not a patch: `name` is
   required (a null name is an unguarded `req.Name.Trim()` -> 500), and `folderId` is written
   exactly as sent (`board.FolderId = req.FolderId` for non-customers), so omitting it silently
   moves the board to the sidebar root. Only `description`, `isActive` and `agiMonitored` use the
   "null keeps current" convention. Any partial update from an external consumer must GET the
   board first and merge (that is what `update_board` / `archive_board` in mcp-server/index.js do).
2. "Archive" does not exist as an endpoint; it is `isActive:false` on that same PUT (Board.IsActive:
   "old/paused boards stay set aside without deleting anything", hidden from default lists). The
   only removal endpoint is `DELETE /api/boards/{id}`, a cascading hard delete (admin only) - the
   MCP surface deliberately maps archive onto the PUT and never exposes the DELETE.
3. A proxying MCP HTTP transport can have an identity gap: if the proxy only validates that the
   caller's Bearer key exists, but the Node MCP server then calls the API with its own service key,
   every HTTP caller (even one with a read-only scoped key) acts with the service key's reach,
   writes included. Stdio mode (each user runs the server with their own key) is unaffected.
   Adding write tools widens what such a gap exposes, so it was filed as a separate task (and
   fixed later, see the AsyncLocalStorage note) rather than left implicit.
4. Canonical status ids for MCP consumers are swimlane ids. The ClickUp-v2 `GET /api/v2/list/{id}`
   exposes status names only (lowercased, no ids); the native `GET /api/boards/{id}/swimlanes`
   returns id, name, sortOrder, laneKind, automated, defaultTransitions - the right source for a
   "what does label X mean on this board" question. Live board 3 has two custom lanes ("draft" 1004,
   "soon" 1005) with `laneKind: none` that a name-only view cannot classify.
5. An id-based move maps cleanly onto `POST /api/items/{id}/move` (`{swimlaneId, position}`): it
   runs the identical gate chain as drag-and-drop (CheckTargetLane 403, CheckScores 422, comment
   gate 422, `full` level) and the v2 PUT's "append at max position + 1000" rule can be mirrored
   from `GET /api/boards/{boardId}/items`.

## Local verification recipe (worked first time)
- Build, then run the API from `TaskManager.Api/bin/Debug/net10.0` with
  `ASPNETCORE_ENVIRONMENT=Development`, `ConnectionStrings__Default=Data Source=<throwaway>.db`,
  `ASPNETCORE_URLS=http://<ip-address>:<port>` via PowerShell `Start-Process -PassThru` (captures the
  PID for a targeted stop; never kill by image name on the shared host). EnsureCreated builds the
  schema and seeds the "Code Project" swimlane template on first start.
- The dev-bypass cookie user is a non-admin since task 3915, so it cannot mint an unscoped agent
  key through the API. Seed one straight into SQLite with python: a Users row
  (`Subject='agent:<name>'`, `IsAgent=1`, NOT NULL text columns as '') plus an ApiKeys row with
  `TokenHash = sha256(token).hexdigest().upper()` (Convert.ToHexString is uppercase),
  `Prefix = token[:10]`. That key is unscoped + agent = admin reach with the done/closed gate.
- Drive the MCP server with the SDK's `Client` + `StdioClientTransport` (mcp-server/verify-boards.mjs)
  pointing `TASKMANAGER_BASE_URL` at the local port; HTTP mode is smoke-testable with a plain
  JSON-RPC POST (`Accept: application/json, text/event-stream`, parse the last `data:` line).

## Implications for Jengo
- Any future MCP/API-consumer task that "updates" a TaskManager board must read-then-merge; a sparse
  PUT is a silent data change (folder reset), not an error.
- Per-caller identity should land before external users are given write-capable MCP access in
  earnest; otherwise every write is effectively performed by the service identity.
- The seeded-key recipe generalizes: whenever a local TaskManager check needs an admin-reach agent
  identity and the dev-bypass user cannot mint it, seed the row instead of fighting the auth model.

## Connections to Existing Knowledge
- [[taskmanager-mcp-server-3916-auth-header-audit-plus-apikey-agent-gating]] - the auth model the
  gap in claim 3 sits on top of (IsAgent transport shortcut = admin).
- [[taskmanager-move-vs-move-board-endpoints-mcp-3916]] - `/move` vs `/move-board`; claim 5 is the
  legitimate use of `/move`.
- [[taskmanager-two-user-testing-via-agent-api-keys]] - the API-minted second identity; superseded
  for the unscoped-admin case by the direct-seed recipe above since 3915.
- [[taskmanager-swimlane-template-lanekind-not-captured-3685]] - why `laneKind` is the field an MCP
  consumer must surface, not just names.

## Actionable Takeaways
- Before wiring any external client to `PUT /api/boards/{id}`, send the full current shape.
- Treat an HTTP MCP path as service-identity unless per-caller keys are forwarded; do not cite
  "permissions enforced" for HTTP-mode callers without checking that.
- Reuse verify-boards.mjs + the seed script pattern for the sibling MCP tasks 4083 / 4127.
