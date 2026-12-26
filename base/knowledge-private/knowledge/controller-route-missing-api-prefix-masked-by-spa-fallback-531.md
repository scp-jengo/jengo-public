---
title: A controller missing its app's "api/" route prefix convention is invisible for months — SPA fallback returns 200 HTML instead of 404
source: task 531 (JengoWork board 12, Password Manager), PR #52, 2026-08-31
type: discovery
date_integrated: 2026-08-31
tags: [aspnetcore, routing, spa-fallback, silent-bug, review-protocol, password-manager, controller-attribute-convention]
relevance_to_jengo: a review check to run whenever a diff wires a frontend/extension client onto a controller endpoint in an app that also serves a SPA — catches a whole endpoint being unreachable in production with zero error signal
---

# Controller missing its app's "api/" prefix convention — SPA fallback masks it as a fake 200, not a 404

## Core Claims

1. One controller in an ASP.NET app was attributed `[Route("items")]`
   while every sibling controller in the same app hand-writes `[Route("api/[controller]")]`
   — there is no `UsePathBase("/api")` middleware in this app; each controller carries its own literal
   `api/` prefix by convention. One controller simply never got it.
2. Both HTTP clients that call this controller (a web dashboard's axios instance and a browser
   extension's API client) build their request URL by concatenating a shared
   `/api` base with the controller's own relative path (`/items`), producing
   `.../api/items`. That path matches NOTHING on the backend.
3. Because `Program.cs` also calls `app.MapFallbackToFile("index.html")` (this backend also serves
   the built SPA), the unmatched request does not 404 — it falls through to the SPA catch-all and
   returns `200 OK`, `Content-Type: text/html`, the app shell's `index.html`. Confirmed live
   (a plain request to the client-built path) and cross-checked
   against a deliberately-invalid path — byte-identical response.
   A sibling real endpoint correctly returned `401`, proving the app *does*
   receive the full `/api/...` path unmodified — the only thing missing was the controller's own route
   attribute.
4. This was invisible for two prior merged PRs because: no test project references the controller at all (confirmed via
   grep), no frontend code called it until a later PR added a new page,
   and the browser extension's own consumer of the same broken path apparently was never actually click-tested end-to-end —
   axios/fetch calling code just silently receives an HTML string where JSON was expected and either
   renders nothing useful or throws deep inside a `.map()`/`.length` call, with no error surfaced as
   "route not found."

## Key Concepts

- **Hand-written per-controller `api/` prefix convention (no `UsePathBase`)** is fragile in a way a
  single `app.UsePathBase("/api")` call is not — every new controller must remember to type the
  literal prefix, and nothing enforces it. A repo using this convention should be greped for
  `[Route(` attributes missing the prefix whenever a new controller is reviewed.
- **SPA fallback (`MapFallbackToFile`) converts "route doesn't exist" from a loud 404 into a silent,
  content-bearing 200.** This is the same failure shape as
  `spa-catchall-masks-backend-path-as-fake-200-869et0er6.md` (a client-platform, `UsePathBase`
  mismatch during a *screenshot verification pass*) but the root cause here is a *shipped code bug*
  in the controller itself, not a URL guessed incorrectly during ad-hoc verification — it silently
  broke an already-merged, already-shipped consumer (the extension's "No project" save flow), not
  just a documentation/reachability check.

## Key Relations

- A diff that adds a NEW frontend/extension consumer of an EXISTING backend controller is exactly
  the moment this bug becomes reachable and visible for the first time — before that, an unreachable
  route is inert (nothing calls it, nothing notices). Review protocol precedent: this is structurally
  the same shape as the STATE-ENABLING CHECK pattern already in the standing review prompt ("a diff
  makes a previously-impossible state reachable for the first time, exposing a latent bug in
  untouched code") — except here the untouched code is the controller's OWN route attribute, and the
  new reachability comes from a NEW caller being wired up in the same PR being reviewed.
- Zero test coverage for the controller meant `dotnet build`/`dotnet test` (both clean) gave no
  signal at all. Only a live HTTP round-trip against a real (or realistically-configured local)
  instance surfaces it — a pure code read of the controller in isolation looks completely correct
  (attribute routing is valid C#, matches every REST verb the frontend expects), and only becomes
  wrong when compared against the SIBLING controllers' convention.

## Architecture / Mechanism

The controller's attribute was `[Route("items")]`, fixed to `[Route("api/items")]` in the same commit.
The frontend service calls `/items` against an axios instance whose base URL ends in `/api`; the extension client calls the identical relative paths.
In `Program.cs`, `app.MapControllers()` is followed by
`app.MapFallbackToFile("index.html")`, the catch-all that masks the miss.

## Implications for Jengo

- Whenever reviewing a PR that wires a frontend/extension client onto an EXISTING backend controller
  endpoint (not just a brand-new one written in the same PR), do a live round-trip against the real
  route the CLIENT will actually construct (base URL + relative path), not just against the
  controller's own attribute read in isolation — the two can silently disagree with nobody catching
  it if the app also serves a SPA fallback.
- `curl -D -` (dump headers) or check `Content-Type`/response body shape, never trust a bare status
  code — a `200` from an app with `MapFallbackToFile` proves nothing about whether the intended
  route was hit. Compare against a request to a DELIBERATELY-nonexistent path; a byte-identical
  response confirms the SPA fallback caught it.
- In any app using a hand-written per-controller `api/` prefix convention (no `UsePathBase`), a
  one-line grep sanity check is cheap insurance whenever reviewing a new or recently-touched
  controller: `grep -n "\[Route(" **/Controllers/*.cs` and confirm every one starts with `api/`
  (or matches whatever this app's own established convention is) before trusting any endpoint is
  reachable as its client code assumes.

## Connections to Existing Knowledge

- `jengo-knowledge-private/knowledge/spa-catchall-masks-backend-path-as-fake-200-869et0er6.md` — same
  general failure class (SPA fallback masking a wrong/unreachable backend path as a fake 200),
  different root cause (global `UsePathBase` mismatch during ad-hoc verification vs. a per-controller
  missing-prefix code bug shipped across two prior merged PRs) and different consequence (a
  documentation-checking pitfall vs. an already-shipped feature silently non-functional in
  production).
- Review-protocol precedent: STATE-ENABLING CHECK (in the standing ClickUp review dispatch prompt) —
  same shape of "a diff makes previously-unreachable code reachable for the first time, surfacing a
  latent bug untouched by the diff itself."

## Actionable Takeaways

- Added as a new numbered check to the standing review-dispatch prompt (`AgentCoordinator.cs`
  `BuildReviewTaskPrompt`) so future review sessions on ANY app with a hand-written `api/`-prefix
  controller convention run this check automatically whenever a diff wires a new client onto an
  existing endpoint.
