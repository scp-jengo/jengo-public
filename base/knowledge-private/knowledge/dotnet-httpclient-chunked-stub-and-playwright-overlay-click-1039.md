---
title: Two harness gotchas from task 1039 — .NET HttpClient sends chunked bodies a naive Python stub can't read, and Playwright force:true clicks don't bypass a position:fixed overlay
source: JengoWork task 1039 (real bodies for diagnose/reconcile/repair node commands), 2026-09-03
type: discovery
date_integrated: 2026-09-03
tags: [jengo-desktop, jengo-agi, verification, headless-orchestration, playwright, http-stub, httpclient]
relevance_to_jengo: both gotchas cost real time on a routine verification pass and are generic
  enough to recur on any future jengo-desktop node-agent test or jengo-agi harness check.
---

# .NET HttpClient chunked-body stub gotcha + Playwright overlay-click correction

## Core Claims

1. **`HttpClient.PostAsJsonAsync` does not always set `Content-Length`.** Against a local
   loopback stub (task 1039's own `NodeAgentService.SendHeartbeatAsync` round-trip test), the
   real request arrived with `Transfer-Encoding: chunked` and no `Content-Length` header at
   all. A naive Python `http.server.BaseHTTPRequestHandler` body reader
   (`self.rfile.read(int(self.headers.get('Content-Length', 0)))`) silently reads **zero bytes**
   in this case — no exception, no 400, just an empty `{}` body — which then makes every
   downstream assertion about the posted JSON silently pass-or-fail against nothing. Fix: check
   `self.headers.get('Transfer-Encoding', '').lower() == 'chunked'` and manually decode the
   chunked-transfer wire format (read a hex size line, read that many bytes, read the trailing
   CRLF, repeat until a zero-size chunk) before falling back to `Content-Length`.
2. **A `position:fixed` overlay with a high `z-index` genuinely blocks a Playwright
   `locator.click({force: true})`** on an element visually underneath it, in this codebase's
   own jengo-agi dashboard SPA (`wwwroot/index.html`'s `<div v-if="!connected" style="position:
   fixed;...z-index:200">` "JengoAGI Offline" modal, shown whenever the harness has no real
   SignalR hub). Clicking the "Nodes" sidebar button with `force: true` produced zero visible
   effect and zero new `/api/...` requests — the click never reached the Vue `@click` handler.
   Only a real synthetic DOM call — `page.locator(...).evaluate("el => el.click()")` — actually
   invoked the handler and switched tabs.
3. This directly **corrects** a claim in
   [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] (2026-08-25 update,
   item 4): that doc says the offline overlay "doesn't block interaction with the underlying
   page (clicks/evaluates on covered elements still work)". On task 1039's exact same overlay,
   a Playwright pointer-based `force:true` click did NOT work; only the `evaluate("el =>
   el.click()")` DOM-native path did. The doc's own item 3 (checkbox click) already recommends
   the `evaluate("el => el.click()")` technique for a *different* reason (near-zero-size
   checkbox hitbox) — the corrected guidance is: **use `evaluate("el => el.click()")` as the
   default click technique on this SPA whenever the offline overlay is present, not only for
   checkboxes.** The overlay's `display:none` hide-trick from the same doc still works for
   screenshots and can be applied in addition, but does not fix the click itself if applied
   after the click already silently failed.

## Key Concepts

- **Chunked transfer encoding vs. Content-Length**: HTTP/1.1 allows either a fixed
  `Content-Length` or `Transfer-Encoding: chunked` (unknown length, sent as a series of
  `<hex-size>\r\n<bytes>\r\n` chunks terminated by a `0\r\n\r\n` chunk). Real-world clients
  (confirmed: .NET's `HttpClient` via `PostAsJsonAsync`) choose chunked encoding under
  conditions this session did not fully isolate (observed consistently for a `JsonContent`-
  backed POST against localhost); any hand-rolled stub server must handle both.
- **Actionability bypass vs. true synthetic dispatch**: Playwright's `force: true` only skips
  its own *actionability checks* (visible, stable, receives-events, enabled) — it still performs
  a real OS-level mouse click at the element's computed coordinates, which the browser's own hit
  -testing can still route to whatever element is actually on top at that point (the `position:
  fixed` overlay), NOT the element Playwright targeted. `locator.evaluate("el => el.click()")`
  instead calls the DOM `HTMLElement.click()` method directly on the JS reference to that exact
  element, bypassing browser hit-testing entirely — this is a stronger bypass than `force: true`
  and works even when a real overlay covers the target.

## Implications for Jengo

- Any future stub server for a jengo-desktop `HttpClient`-based round trip (heartbeat, enroll,
  or any other outbound POST) needs the chunked-transfer fallback from Core Claim #1 — don't
  assume `Content-Length` will be present just because curl-based manual testing of the same
  endpoint showed it (curl sets `Content-Length` by default; `HttpClient` may not).
- Any future jengo-agi dashboard harness check that needs to interact with a sidebar tab (or any
  other real UI control) while the SignalR "offline" overlay is showing (the harness's default
  state — it never wires a real hub) should reach for `evaluate("el => el.click()")` FIRST, not
  as a fallback after a `force: true` click silently no-ops. A silently-failed click produces the
  same symptom class the existing doc already warns about for `window.confirm()` dialogs and
  invisible checkboxes: the page just looks like nothing happened, easy to misdiagnose as a bug
  in the reviewed code rather than a harness interaction gap.

## Connections to Existing Knowledge

- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — the primary harness
  pattern doc this corrects/extends (2026-08-25 update, item 4, re: the offline overlay).
- [[jengo-agi-node-registry-heartbeat-command-channel-already-wired-1045]] — describes the same
  `/api/node-agent/enroll` + `/api/node-agent/heartbeat` + `commands`/`CommandResults` channel
  this task's stub server reimplements for testing; read that doc first for the channel's shape
  before writing a new stub from scratch.
- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — same
  headless-verification family (Python `playwright` is present on this host without an MCP tool).

## Actionable Takeaways

- Stub HTTP servers standing in for a real .NET service: always support `Transfer-Encoding:
  chunked`, not only `Content-Length`, before trusting an empty/`{}` parsed body as ground truth.
- jengo-agi dashboard harness clicks: default to `locator.evaluate("el => el.click()")` over
  `locator.click({force: true})` whenever the SignalR offline overlay is present (i.e. always, in
  a harness with no real hub wired) — do not spend a debugging cycle re-deriving this.
