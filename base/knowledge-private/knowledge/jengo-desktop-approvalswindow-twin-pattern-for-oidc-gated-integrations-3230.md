---
title: jengo-desktop — ApprovalsWindow-twin pattern for embedding a second OIDC-gated web app's data in the native UI
source: JengoWork task 3230 (AI Session Manager, Cloud Desktop side), 2026-09-17
type: pattern
date_integrated: 2026-09-17
tags: [jengo-desktop, webview2, oidc, approvalswindow, architecture, cross-repo-integration]
relevance_to_jengo: jengo-desktop will keep growing more integrations with external web apps
  that gate behind real human/browser OIDC login (JengoWork/tasks.a client project.com already did
  this via ApprovalsWindow; jengo-cloud-workspace's AI Session Manager is the second). This
  generalizes the approach into a repeatable four-piece pattern so the next one doesn't have to
  be re-derived from scratch, and doesn't accidentally reach for a hand-rolled HttpClient +
  manually-extracted cookie instead.
---

# jengo-desktop: the ApprovalsWindow-twin pattern

## Core claim

When a task asks Jengo Desktop to surface live data from ANOTHER web app that requires a real
human OIDC login (not a service account / API key — e.g. `tasks.a client project.com`'s approvals
inbox, or `jengo-cloud-workspace`'s per-user AI Session Manager router), do **not** reach for a
`HttpClient` + manually captured session cookie. `jengo-desktop`'s `JengoDesktop.Shell` already
has a proven pattern for this — `ApprovalsWindow` — and task 3230 confirmed it generalizes
cleanly to a second, independent OIDC-gated backend (`WorkspaceWindow`, for
`jengo-cloud-workspace`'s router) with zero changes to the pattern itself.

The pattern has four pieces, always in this shape:

1. **A Shell-owned "twin" `Form` holding its own `WebView2`**, using the SAME shared
   `%LOCALAPPDATA%\JengoDesktop\WebView2` user-data-folder as `LauncherForm` (and every other
   twin). Different origins get their own cookie jar within that one profile automatically, so
   logging in once inside any twin's window makes that session available to every other twin on
   the same origin, for the lifetime of the browser cookie (no cross-window cookie plumbing
   needed — Chromium's own cookie store does it). Construct the twin eagerly
   (`new WorkspaceWindow(...)`, `_ = _workspace.Handle;`) at Shell startup, same as
   `ApprovalsWindow` — a `Form` does NOT need `.Show()` to get a working `WebView2`, just handle
   creation.
2. **A generic same-origin `fetch()` relay** (`CallApiAsync(method, path, jsonBody)` in
   `WorkspaceWindow`, `FetchPendingAsync()` in `ApprovalsWindow`) via
   `CoreWebView2.ExecuteScriptAsync`. The script's `fetch()` runs INSIDE the already-authenticated
   page, so it automatically carries the real session cookie — the cookie's actual bytes never
   touch .NET code at all, HttpOnly or not. `ExecuteScriptAsync` returns its result as a
   JSON-encoded string; when the script's promise resolves to a JS string (raw JSON text), the
   C# side does `JsonSerializer.Deserialize<string>(raw)` to unwrap ONE level before parsing the
   real payload — this double-unwrap is easy to get wrong on a first attempt, copy it verbatim
   from either twin rather than re-deriving it.
3. **A polling loop in `TrayApplicationContext`** (`PollApprovalsAsync`/`PollWorkspaceAsync`) on
   its own `System.Windows.Forms.Timer`, independent from the main 5s `_poller` (these calls hit
   an external prod server, not localhost). Diff-against-previously-seen-IDs is the standard way
   to fire a ONE-TIME tray notification per new item (`_seenApprovalIds` /
   `_seenRecoverableSessionIds`), never per poll.
4. **If the data needs to appear in the Host's own native web UI** (not just a tray badge/popup
   window, which is all `ApprovalsWindow` ever needed) — Shell cannot expose an inbound HTTP
   surface for Host to pull from, so data must be PUSHED: the poller `POST`s a snapshot to a new
   Host endpoint (`WorkspaceSyncStore` + `POST /api/workspace/sync`), and the Host serves it back
   read-only (`GET /api/workspace/status`) for the native tab's JS to render. The Host never
   calls the external API itself — it has no cookie and structurally can't get one safely. For
   ACTIONS triggered from that native tab (stop/resume/etc — nothing Host can do on its own
   either), reuse the existing one-way `chrome.webview.postMessage()` channel LauncherForm already
   has for `"navigate:settings"`/`"resize:…"`: add a new message prefix (`"workspace:…"`), expose
   it as a C# `event Action<string>?` on `LauncherForm`, and have `TrayApplicationContext`
   subscribe and dispatch to the twin `Form` it owns. This is eventually-consistent (the UI
   re-polls Host's cache a few seconds later to see the result) — fine for a control-plane action,
   not fine for anything needing a synchronous result.

## Why this over a hand-rolled HttpClient

- The cookie in both cases (`jengo_workspace_session`, JengoWork's own session cookie) is
  `HttpOnly; Secure`. A same-origin `fetch()` inside a real Chromium context is the ONLY way to
  use it without extracting its raw value into .NET — and extracting an HttpOnly cookie's value
  is exactly the kind of thing that should raise a security-review flag if attempted.
- The full OIDC/PKCE dance (authorize redirect → IAM login form → token exchange → cookie
  `Set-Cookie`) is already fully implemented, tested, and working in the ROUTER on the other end
  and in the real Chromium engine WebView2 embeds — reimplementing PKCE in .NET, storing a
  refresh mechanism, handling token expiry, etc. is pure duplicated risk for zero benefit.
- It composes: a THIRD future OIDC-gated integration follows the identical four-piece shape
  again, and (per point 1) even gets single-sign-on with the first two for free if it happens to
  share an IAM realm.

## Implications for Jengo

- Before writing a new `HttpClient`+cookie integration anywhere in `jengo-desktop` for a web app
  that has real human login, check whether the ApprovalsWindow-twin shape applies first (it will,
  for anything gated by IAM/OIDC — a client Insights, JengoWork, TaskManager, the Cloud Workspace
  router, and any future portal built the same way, all share this login model per
  `jengo-system-private`'s known stack).
- The Host↔Shell data flow is always Shell→Host push (sync) + Shell←Host pull (postMessage
  action), never the reverse — Host cannot call INTO Shell. Don't design a feature that assumes
  Host can ask Shell for fresh data on demand; it always has to wait for the next poll tick.
- A stale-guard on the Host-side cache (task 3230's `WorkspaceSyncStore`: >2 min since last push
  ⇒ report disconnected) is worth keeping as a rule of thumb — showing minutes-old session state
  as if it were live is more misleading than showing "not connected".

## Connections to Existing Knowledge

- [[jengo-desktop-notification-click-single-shared-handler-no-calendar-email-1306]] — the
  `NotificationAction`/`ShowNotification`/`_lastBalloonClick` tray-notification pattern that
  `PollWorkspaceAsync`'s recoverable-session notification reuses verbatim.
