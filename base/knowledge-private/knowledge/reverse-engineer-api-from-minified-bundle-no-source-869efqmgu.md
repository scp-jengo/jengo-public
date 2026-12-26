---
title: Verifying a deployed feature with no local source repo — reverse-engineer the API contract from the minified frontend bundle
source: task 869efqmgu (ClickUp, "Verify: cross-board task list, review batches and audit log", TaskManager/JengoWork)
type: pattern
date_integrated: 2026-08-08
tags: [verification, headless, no-browser, taskmanager, jengowork, reverse-engineering, spa]
relevance_to_jengo: extends the existing headless-verification pattern family (CLAUDE.md's "Debugging & Testing" no-browser techniques) to the case where even the SOURCE REPO isn't checked out locally — only the live deployed app is reachable.
---

# Verifying a deployed feature with no local source repo

## Core Claims

1. When a "Verify" task names a deployed feature but the source repo isn't checked out
   on the box (here: TaskManager/JengoWork, repo at `E:/projects/taskmanager`, not
   present — only live at `<internal-url>`), the frontend's own shipped
   JS bundle is a complete, authoritative map of the real API contract — every route,
   every request body shape — and can be pulled with a plain `curl` + `grep`, no source
   checkout needed.
2. On an SPA host where unmatched `/api/...` paths silently fall through to `index.html`
   with HTTP 200 (documented already in
   `taskmanager-jengowork-production-verification-869efqmgp.md`), *guessing* route names
   and checking status codes is worthless — `text/html` vs `application/json`
   content-type is the only reliable signal for "is this route real." But even that only
   tells you a route exists, not its request shape (method, body field names) — for that,
   the bundle itself is required.
3. A feature described in human/UI terms ("start a review batch", "handle one task via a
   default-transition button", "batch reopens from the sidebar") can map to a MIX of real
   server endpoints and pure client-side state (localStorage) — verify only maps to what
   actually round-trips through the server; the rest is provably unverifiable without a
   browser and should be stated as such, not silently assumed.

## Architecture / Mechanism

1. `curl` the deployed `index.html`, extract the built JS bundle URL (`<script type=module
   src="/assets/index-XXXX.js">`), download it.
2. `grep -o '/api/[a-zA-Z0-9/_{}$-]*'` over the bundle recovers every literal API path
   template used by the app (e.g. `/api/items/${e}/transition`, `/api/presence/batch`).
   This catches routes never mentioned in any earlier probing/knowledge doc.
3. For the exact request shape, grep a wider context window around each route string —
   minifiers keep call sites intact as `` name:(e,t)=>b(`/api/items/${e}/transition`,
   x(`POST`,{toSwimlaneId:t})) ``, which is a full method+body-field-name specification,
   directly usable to hand-build the real curl call.
4. Grep for the UI-facing vocabulary too (`batch`, `audit`, `reopen`) even where it
   doesn't produce an API route — `storedBatch`/`onReopenBatch` showing up with NO
   corresponding `/api/...` call proves that part of the feature is client-only
   (localStorage), which changes what "verified" can mean for it.
5. Verify with real read-write round-trips against the live API using an existing agent
   credential (vault-stored `taskmanager` API key here), but on a **disposable object you
   create yourself** (a throwaway task item), never a real in-flight work item — same
   discipline as the existing "create scratch ClickUp task, verify, delete" pattern,
   applied to a second system.
6. Confirm the audit-log write is a genuine persisted, append-only record (not a live
   derived view) by checking it survives deletion of the object it references.

## Implications for Jengo

- Extends the "no browser tool in headless orchestration" fallback family already in
  `jengo-system-private/CLAUDE.md` (SignalR-negotiate-auth-check, WP REST capability
  probe, seeded-throwaway-DB JSON-contract check, full-stack curl CRUD round-trip,
  cookie-jar CSRF walkthrough, live-synthetic-drift reproduction) with a new leaf: **no
  source repo either** — the bundle itself is the source of truth for the contract when
  no docs and no checkout exist.
- Reusable for any future TaskManager/JengoWork verification task, since the source repo
  is consistently absent from this dev machine (`E:/projects/taskmanager`, not present —
  confirmed twice now, this task and 869efqmgp).
- General technique for ANY deployed SPA whose repo isn't locally available: don't block
  on "I can't check out the source" — the shipped bundle already contains it.

## Connections to Existing Knowledge

- `taskmanager-jengowork-production-verification-869efqmgp.md` — first documented the
  SPA-fallback-200 gotcha and the curl-only OIDC verification technique; this doc is the
  next verification on the same system, adding the bundle-grep technique for feature
  (not just infra) verification.
- CLAUDE.md's "Browser MCP / Playwright" section — same family of "prove it through HTTP,
  not pixels" headless verification patterns; this is the case where even the source
  isn't available, only slightly harder than "no browser."

## Actionable Takeaways

- Before declaring a UI feature unverifiable for lack of a browser tool, check whether
  its underlying actions are server round-trips at all — grep the shipped bundle first.
- Split verification explicitly: state which sub-behaviors were proven via real API
  round-trips vs which are provably client-only (and thus need an actual human
  click-through) vs which couldn't be tested at all. Don't collapse these into one
  vague "seems to work."
- Always clean up disposable test objects created against a live production system,
  and confirm the cleanup (404 on re-fetch), the same discipline used for ClickUp
  scratch tasks.

## Second confirmed instance (task 869efqmgr, same day)

A concurrent sibling session verified a different TaskManager feature — "configurable
roles with drop-spot lanes" (task 35 on TaskManager's own board 3) — using the identical
technique, independently arrived at, before either session saw the other's work. This is
the second occurrence; treat the technique as established, not a one-off.

- `GET /api/roles` (same vault `taskmanager` credential) confirmed the seeded data: role
  `Developer` has `visibleLanes: {..., "testing": "drop"}`.
- Grepping the same bundle for `visibleLanes` / `drop-spot` (not `/api/...` this time —
  the target claim was a *rendering* behavior, not an API contract) found the lane
  component's exact branch: `mode === 'drop'` renders a fixed `<div class="lane
  drop-spot">` with a hardcoded `"Drop tasks here"` placeholder that **never reads the
  lane's item list** — i.e. structurally incapable of varying based on task count. The
  board-level lane filter only excludes `hidden` lanes; item arrays default to `[]`
  rather than gating whether a lane renders at all.
- Also found the Roles-dialog component in the same bundle: `createRole`/`updateRole`/
  `deleteRole` wired to real `POST`/`PUT`/`DELETE /api/roles...` calls, with a per-lane
  `<select>` offering exactly `Hidden / Full / Drop-spot` — matching the task's own
  acceptance wording verbatim.
- Extends takeaway 2 above: the bundle-grep technique isn't limited to recovering *API
  contracts* (method/route/body shape) — it equally recovers *conditional rendering
  logic* (which JSX branch fires for which prop value), which is what a "must render as
  X" acceptance criterion actually needs proven.
- Also confirms `PROJECT_MASTER_MAP.md`'s TaskManager entry (`Local Path: E:\projects\
  taskmanager — not present on this dev machine`) more strongly than previously known:
  this machine has no `E:` drive at all (`Get-PSDrive` shows only `C:`), and no GitHub
  remote for a `taskmanager` repo exists under any of the three known accounts
  (`owner`, `<github-org>`, `a client-Insights`) — there is no faster path to source
  than the bundle technique here, it isn't just a shortcut.
