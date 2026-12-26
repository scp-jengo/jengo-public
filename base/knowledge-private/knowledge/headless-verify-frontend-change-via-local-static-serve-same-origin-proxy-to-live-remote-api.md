---
title: Verifying a frontend-only change against a live remote data record via a local static-serve + same-origin API proxy
source: task 869ehd2cb (a client-platform, PR #963)
type: pattern
date_integrated: 2026-08-12
tags: [headless-verification, playwright, cors, cookies, frontend, a client-platform]
relevance_to_jengo: extends the existing "headless verification without a browser MCP" pattern family in jengo-system-private/CLAUDE.md with the case where the change IS a UI render, the real data only exists on a live remote server, and standing up a local backend+DB to reproduce it is impractical
---

# Verifying a frontend-only change against a live remote data record via a local static-serve + same-origin API proxy

## Core Claims

1. When a task's Definition of Done names a specific record on a live remote server ("verified on the example change above", with a URL), and the change under review is frontend-only (no backend edits), the most faithful verification is to run the actual built frontend against the actual real record — not a synthetic fixture standing in for it.
2. Standing up a full local backend + seeded database to reproduce one specific remote record is often disproportionate effort (and risks silently drifting from the real record's exact field shape) when the fix doesn't touch the backend at all.
3. A minimal same-origin reverse proxy — serve the built `dist/` from a local Node `http.createServer`, and forward any `/api/*` request straight to the real remote host over HTTPS — lets a locally-built frontend authenticate against and read from the live remote API with zero CORS friction and with cookie-based auth intact, because the browser only ever sees one origin (`localhost:<port>`).
4. This works even when the backend sets `Secure` (HTTPS-only) session cookies: Chromium (and Chrome) treat `http://localhost` as a "potentially trustworthy origin" exception, so a `Secure` cookie set via a proxied response is still accepted and later sent back on subsequent proxied requests — no local HTTPS certificate needed.

## Key Concepts

- **Same-origin proxy**: the browser's CORS and cookie-domain rules are same-origin, not same-*server*. Whatever the browser sees as `localhost:<port>` is transparently backed by a real remote host, out of the browser's view — the proxy layer, not the browser, does the actual cross-host call.
- **Build-then-serve vs dev-server-proxy**: `vite dev`'s built-in `server.proxy` config in this repo (`vite.config.js`) already targets a *local* backend (`localhost:5100`) for normal day-to-day development — reusing it for remote verification would require a config edit that risks landing in a commit. A separate throwaway proxy script (never committed, run from a scratch temp path) avoids touching any tracked config file at all, and exercises the actual production `npm run build` output rather than a dev-mode bundle.

## Architecture / Mechanism

```js
// ~35-line Node script, no dependencies beyond built-ins (http, https, fs, path)
const server = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) {
    // forward verbatim to the real remote host over HTTPS, streaming request/response
    const proxyReq = https.request({ hostname: REMOTE_HOST, port: 443, path: req.url,
      method: req.method, headers: { ...req.headers, host: REMOTE_HOST } },
      (proxyRes) => { res.writeHead(proxyRes.statusCode, proxyRes.headers); proxyRes.pipe(res); });
    req.pipe(proxyReq);
    return;
  }
  // else: serve the built dist/ (SPA fallback to index.html for any unknown path)
});
server.listen(PORT);
```

Then: `npm run build` the branch under test, start the proxy, drive it with Playwright exactly like a real user (fill the login form, submit, navigate to the exact URL named in the task), and screenshot. Cookies set by the real login response ride through the proxy and authenticate every subsequent proxied API call.

## Implications for Jengo

- Add this as a named option in the "Verification Gate" decision tree (alongside the existing seeded-DB-curl, transient-Playwright, esbuild-SSR, and PR-branch-local-host patterns already documented in `jengo-system-private/CLAUDE.md`): when the task names one specific *already-existing* remote record and the diff is frontend-only, prefer this over synthesizing a local fixture — a fixture only proves the code *can* render correctly, never that it does for the actual record the human reviewer is looking at.
- Always take a "before" screenshot from the live site first (unmodified) before building the branch, so the verification comment can state a concrete before/after contrast rather than just "after: looks right."
- Kill the proxy by its actual listening PID (`netstat -ano | grep <port>`), not the PID bash's `$!` reports — confirmed mismatch on this host in an unrelated prior session (`jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md`); the same caveat applies whenever a background process is launched via `&` in this Bash tool.
- Delete the scratch proxy script and any screenshot temp files before finishing — they exist only to produce evidence for the session, never to widen the PR diff or linger in `C:/temp`.

## Connections to Existing Knowledge

- Sibling pattern family: the ~15 `headless-verify-*` bullets already in `jengo-system-private/CLAUDE.md`'s Available Tools section (seeded-DB-curl, transient-Playwright-install, esbuild-SSR-render, minified-bundle-grep, PR-branch-local-Kestrel-host, vite-scratch-entry-screenshot, synthetic-fixture-plus-two-render-path).
- [[a client-ocr-batch-import-outside-repo-and-multi-owner-crammed-name]] — the example change this task verified against (`d1b005ae-89c9-43b3-b595-773c6c130c80`) was itself a product of that prior task's OCR-batch investigation; its `extractionEntryId: null` shape is exactly why the change looked source-less on the Change detail page.

## Actionable Takeaways

- When a ClickUp task links a specific live-site URL as its own acceptance test, build a same-origin proxy verification pass into the plan from the start, rather than reaching for it only after a synthetic-fixture attempt turns out unconvincing.
