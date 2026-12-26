---
title: Headless-verify a service-worker push->postMessage instant-refresh wiring, plus a stale-cosmetic-AC check
source: TaskManager task 1605 (Approvals-inbox /api/approvals/decided receiver)
type: pattern
date_integrated: 2026-09-07
tags: [headless-verification, playwright, service-worker, web-push, taskmanager, todo-dispatch]
relevance_to_jengo: extends the TaskManager CLAUDE.md's growing list of headless-verification recipes with a technique for a class of feature (SW push forwarded to open tabs) not yet covered there; also confirms a recurring "the cosmetic ask was already resolved by an untracked commit" shape worth checking before implementing.
---

# Headless-verify SW push->postMessage instant refresh, plus a stale-cosmetic-AC check

## Core Claims
1. A feature whose entire behavior is "service worker receives a push, forwards it to open
   tabs via `postMessage`, the page listens and refreshes" is provable live, in a real running
   app + real Chromium, WITHOUT ever triggering an actual Web Push round trip (no VAPID keys,
   no push subscription, no push service needed).
2. `navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {...}}))`, run via
   `page.evaluate()`, is indistinguishable — from the page's own listener's point of view — from
   a real `postMessage()` call originating in the SW. The listener only ever sees the
   `message` event on `navigator.serviceWorker`; it has no way to know whether the SW's own
   `push` handler or a test harness dispatched it.
3. A task's own cosmetic/secondary acceptance-criteria item can already be shipped by an
   unrelated, untracked-to-the-task direct commit that landed BEFORE the task was even
   refined — grep-and-read the current file state before writing new code for every AC item,
   not just the primary one; don't assume "task not started yet" implies "nothing about it is
   true yet."

## Key Concepts
- **SW push-forwarding pattern:** `self.addEventListener('push', e => { showNotification(...);
  self.clients.matchAll(...).then(list => list.forEach(c => c.postMessage(data))) })` — lets an
  already-open tab react to a server-pushed event in real time without its own poll timer
  firing. TaskManager (`frontend/src/sw.ts`) already had this shape for `type: 'vault-approval'`
  (request creation); this task added a second payload shape (`type: 'vault-decided'`) and the
  page-side listener.
- **Dev-auth bypass:** TaskManager's `Auth:DevUser` (Development-only, `appsettings.Development.json`)
  signs a fake identity in via cookie only after hitting `GET /api/auth/login?returnUrl=...` —
  it does NOT auto-authenticate a bare page load. A Playwright script must navigate to that
  login route first, in the same browser context, before the target page will render real data
  instead of 401s.
- **PID-vs-`$!` mismatch (confirmed again):** `dotnet run`'s own bash `$!` is the wrapper
  process, not the Kestrel-listening one. `netstat -ano | grep :<port> | grep LISTENING` gives
  the real PID; verify it's actually the target app (`wmic process where "ProcessId=<pid>" get
  CommandLine`) before `taskkill //F //PID <pid>` — never kill by image name on a shared host.

## Key Relations
- A `message` event dispatched directly on `navigator.serviceWorker` in the page context IS-A
  valid stand-in for "the SW posted a message to this client" for testing purposes, because the
  browser's own EventTarget dispatch mechanism doesn't distinguish origin.
- An already-merged, task-unrelated commit CAN satisfy a later task's stated acceptance
  criterion before that task is ever picked up — this is the same shape as the
  "predecessor-now-merged" and "phased-roadmap-comment-merged-but-unlinked" pattern family
  already in `jengo-knowledge-private/knowledge/`, just triggered by an AC-level check instead
  of a whole-task-level one.

## Architecture / Mechanism
Live verification sequence used (TaskManager, .NET 10 + Vite/React PWA):
1. `npm run build` in `frontend/` (writes into `../TaskManager.Api/wwwroot`, including the
   compiled `sw.js` via vite-plugin-pwa's injectManifest).
2. `dotnet build` the API project.
3. `dotnet run --no-build` with env overrides: `ASPNETCORE_ENVIRONMENT=Development`,
   `ConnectionStrings__Default=Data Source=C:/temp/<throwaway>.db` (never the default DB file —
   shared-host safety), plus any endpoint-specific config (`ApprovalNotify__SharedToken=...`).
   Note `ASPNETCORE_URLS` is IGNORED when `dotnet run` applies `launchSettings.json`'s own
   `applicationUrl` — read the actual bound port from the startup log/`netstat`, don't assume
   the env var won.
4. Playwright (`python -c "import playwright"` confirms it's pre-installed on this host, per
   the existing headless-orchestration pattern): `page.goto('http://localhost:<port>/api/auth/login?returnUrl=/approvals')`
   to establish the dev-auth cookie, THEN read the resulting `/approvals` page content.
5. Confirm `serviceWorker.getRegistration()` shows `active.state === 'activated'`.
6. `page.on('request', ...)` to capture any `/api/approvals` calls, THEN
   `page.evaluate("navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data:
   {type:'vault-decided', requestId:999, verdict:'approved'}}))")`, THEN assert the captured
   request list now contains a fresh `/api/approvals` call — proves the page's listener fired
   and called its refresh function, live, in a real browser.
7. Separately, plain `curl` against the real running server's new endpoint for the
   auth/validation contract (401/400/204) — cheaper and more precise than routing those checks
   through the browser at all.

## Implications for Jengo
- Add this recipe to the TaskManager-specific pattern list in `jengo-system-private/CLAUDE.md`'s
  Playwright/browser-testing bullet list (that list is explicitly a living index of
  "how do I headlessly verify class-of-feature X" recipes for this exact codebase).
- When a TODO task's acceptance criteria include both a primary functional change and a
  smaller cosmetic/secondary item, check the secondary item's CURRENT code state independently
  before implementing anything — it costs one `git log`/`Read`, and it can save writing (and
  testing) unnecessary duplicate code.

## Connections to Existing Knowledge
- `jengo-knowledge-private/knowledge/headless-orchestration-no-browser-mcp-transient-playwright-install.md`
  (transient Playwright install pattern this session reused directly).
- `jengo-knowledge-private/knowledge/taskmanager-testing-failed-report-not-reproducible-pwa-cache-suspect-1550.md`
  (same repo's real-build-and-serve verification discipline; this doc's dev-auth-login-first
  step is the missing piece that report's recipe didn't need, since it never hit an
  `[Authorize]`-gated view).
- `jengo-knowledge-private/knowledge/phased-roadmap-comment-merged-phases-never-linked-back-to-clickup.md`
  and `jengo-knowledge-private/knowledge/predecessor-merged-but-scope-already-shipped-by-unlinked-followup-869er68p5.md`
  — same "already resolved by untracked prior work" shape, here at AC-item granularity
  (task 1605's `ExpiresAt`-nullable + countdown-removal cosmetic item was already shipped by
  commit `ac60ef2`, a direct commit to develop dated 2026-09-05, before the task's own
  "Refined by Jengo on 2026-09-05" footer).

## Actionable Takeaways
- For any future TaskManager/JengoWork push-notification-adjacent task: use the
  `dispatchEvent(new MessageEvent(...))` technique instead of trying to wire a real VAPID/push
  round trip in a sandbox — it's the correct level of fidelity for "does the client-side
  wiring work," and a real end-to-end push round trip is properly a production/deployed-env
  concern anyway (different shared secret, different network path).
- Always re-verify a "not yet implemented" cosmetic AC against current file state before
  writing code for it — a grep + `git log -- <path>` is nearly free compared to writing and
  testing code for something already done.
