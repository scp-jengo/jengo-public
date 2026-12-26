---
title: A task's own suggested grep pattern can undercount its real bug surface — verify against actual runtime behavior, not just the pattern
source: task 869enmcz1 (jengo-agi, "Public dashboard pages break under /jengo-agi/ reverse-proxy prefix")
type: pattern
date_integrated: 2026-08-22
tags: [jengo-agi, reverse-proxy, code-review, scope-verification, mechanical-fix-trap]
relevance_to_jengo: a task description that says "mechanical, low-risk, just grep for X" is itself a claim to verify, not a spec to execute blindly — the grep pattern chosen by whoever filed the task can miss (or over-count) the real bug surface
---

# A task's own suggested grep pattern can undercount its real bug surface

## Core Claims

1. A predecessor task (869eh4k39 / PR #102) diagnosed jengo-agi's public dashboard pages
   breaking under the `https://<dev-host>/jengo-agi/` reverse-proxy prefix:
   absolute root-relative paths (`fetch('/api/...')`, `<a href="/...">`) resolve against the
   **domain root** when the page is served at that prefix, hitting a different (OIDC-gated)
   app instead of jengo-agi's own routes.
2. The follow-up task (869enmcz1) explicitly named its own fix recipe: "mechanical, low-risk
   — grep for `fetch('/` and `href="/` in `wwwroot/*.html`, drop the leading slash on
   same-app targets." This narrow grep pattern (literal `fetch(` syntax only) is what the
   task author actually ran to scope the "~8 remaining references" in `index.html`.
3. That grep pattern was both an over-count and an under-count of the real bug surface in
   `index.html`, for two independent reasons the pattern itself cannot see:
   - **Over-count:** `index.html` has had a global `window.fetch` monkey-patch since an
     early "complete UI overhaul" commit (`1cdaa93`), predating this task entirely:
     ```js
     window.fetch = (url, opts) => {
       if (typeof url === 'string' && url.startsWith('/') && !url.startsWith('/jengo-agi'))
         url = '/jengo-agi' + url;
       return _origFetch(url, opts);
     };
     ```
     This rewrites every `fetch('/api/...')` / `api('/api/...')` call (`api()` is a thin
     wrapper that itself calls `fetch(path, opts)`) to `/jengo-agi/api/...` before the real
     request fires — both locally (Program.cs's own prefix-stripping middleware handles the
     re-added prefix) and in production (IIS's ARR rule for `/jengo-agi/*` matches it). The
     ~30 such calls in `index.html` were therefore ALREADY correct under the proxy prefix —
     the task's premise that they needed the same relative-path fix as the standalone pages
     was wrong for this specific file.
   - **Under-count in the other direction, structurally:** the grep pattern also cannot
     distinguish a genuinely same-app absolute path from one that must stay absolute because
     it targets a **different, sibling application reachable via its own IIS ARR rule at the
     domain root** — `fetch('/jengo-agi-watchdog/start')` targets a wholly separate Python
     process (`jengo-watchdog/watchdog.py`, its own comment: "Routes exposed via IIS ARR rule:
     `/jengo-agi-watchdog/* -> localhost:8201/*`"). Blindly stripping its leading slash would
     have broken it (turning it into a relative path that resolves under `/jengo-agi/` instead
     of the sibling app's own route). The fetch monkey-patch's guard clause
     (`!url.startsWith('/jengo-agi')`) already correctly leaves this one alone by coincidence
     of string-prefix matching — a mechanical "grep and strip" pass with no runtime
     investigation would not have known to preserve that.
4. The genuinely-broken references in `index.html` were narrower than described: only the 5
   remaining `<a href="/...">` nav links to `status.html`/`task-outcomes.html`/
   `daily-summary.html` — plain browser-native navigation, which the fetch monkey-patch cannot
   intercept (it only patches `window.fetch`, not anchor-click navigation).

## Key Concepts

- **Fetch monkey-patch as an invisible scope-narrower.** A page-level `window.fetch`
  override changes which of that page's own `fetch()` calls are "broken" independent of
  what the literal source code looks like. Grepping source text for `fetch('/` cannot see
  this — it requires reading the actual script block for a patch, then reasoning about
  which call sites the patch's own guard condition does or doesn't cover.
- **Sibling-app-at-domain-root exception.** Not every literal `/...` reference under a
  proxied app's own pages is "this app's own route." A route intentionally exposed via its
  own separate IIS ARR rule at the domain root (a genuinely different process/site) must
  stay absolute — converting it to relative silently breaks it by making it resolve under
  the wrong app's prefix instead.

## Key Relations

- A task description's own "mechanical, low-risk, just do X" framing is itself an
  unverified claim, not a specification — X (a grep pattern) can both over-count (patched
  call sites that already work) and under-count/mis-scope (sibling-app routes that look
  same-app-shaped) relative to the actual runtime behavior.
- The correct scope is discoverable only by reading the actual JS execution path (is there
  a wrapper? a monkey-patch? a guard clause?) and the actual deployment topology (what does
  the target route map to — this app, or a documented sibling process?), not by pattern-
  matching the literal fix recipe the task suggests.

## Architecture / Mechanism

jengo-agi's live prefix-handling has two independent layers that must both be understood
before touching any absolute path in `wwwroot/*.html`:
1. **Server-side:** `Program.cs` strips `/jengo-agi` from `ctx.Request.Path` before routing
   (local dev no-op when IIS already stripped it upstream; IIS's own ARR rule does the
   stripping in production).
2. **Client-side (index.html only):** the `window.fetch` monkey-patch pre-pends `/jengo-agi`
   to any absolute (`/`-leading) fetch target that doesn't already start with it, so the
   browser's own URL-resolution-against-origin (which is what actually breaks a naive
   absolute path under a proxy prefix) never gets a chance to misfire for patched calls.
Neither layer touches `<a href>` navigation — that's resolved by the browser natively
against the page's own document URL, with no monkey-patch or server middleware involved,
which is exactly why the nav links were the one genuinely-broken class of reference in
`index.html`.

## Implications for Jengo

- Before executing a task's own suggested "mechanical" fix recipe verbatim, actually run it
  against the code and read what comes back with fresh eyes — does every hit share the same
  bug, or does the file have its own defense already in place for some of them? Does every
  hit target "this app," or could one be a documented sibling service?
- When a fix touches many call sites of the same textual shape, classify each one by actual
  runtime behavior (trace the wrapper functions, read the deployment/routing config) before
  applying a blanket transform — a uniform-looking diff can still be wrong in a subset of
  cases for reasons invisible to the diff itself.
- Document the found scope correction plainly in the PR/ClickUp comment (what the task
  assumed vs. what was actually found) rather than silently either over-delivering (fixing
  ~30 already-safe call sites for no reason, adding review noise) or silently narrowing
  scope without explanation.

## Connections to Existing Knowledge

- Sibling task's memory entry: "Jengo AGI Test Results dashboard 869eh4k39, PR#102, review"
  — absolute paths break under /jengo-agi/ proxy prefix (the predecessor that filed this
  follow-up task and established the relative-path convention this PR continues).
- General pattern: [[stale-comment-claiming-shared-content-locates-missing-wiring]] and the
  "audit every call site, not just task-named files" lesson from SEO God task 566
  (PageAssemblyOrchestrator) — same family of "don't trust the task's own named scope,
  verify against the real call graph."

## Actionable Takeaways

- When a ClickUp task says "grep for pattern X and mechanically fix every hit," treat that
  as a starting hypothesis, not a checklist to execute blind. Read the surrounding code
  (wrapper functions, monkey-patches, deployment config) for each hit before transforming it.
- When a fix touches a reverse-proxied app's `wwwroot`, check for exactly two things before
  touching any absolute path: (1) does a client-side fetch wrapper already handle this
  class of call? (2) does this specific route in fact belong to a *different* sibling
  process/site reachable at the same domain (grep `web.config`/ARR rules/any standalone
  service's own "routes exposed via" comment), rather than assuming everything under the
  page is "this app."
