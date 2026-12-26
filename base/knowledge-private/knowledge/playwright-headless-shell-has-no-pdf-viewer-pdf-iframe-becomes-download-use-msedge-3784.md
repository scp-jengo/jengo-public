---
title: Playwright's default headless shell has no PDF viewer - a PDF opened in an iframe fires a download event, so "no download starts" can only be verified with channel='msedge'
source: JengoWork task 3784 (TaskManager inline attachment viewer, PR #141)
type: pattern
date_integrated: 2026-09-20
tags: [playwright, pdf, headless, verification, msedge, taskmanager, node_modules]
relevance_to_jengo: Any Done-when that says "opens in the browser, no download" for a PDF looks FAILED in the default orchestration browser even when the code is right; this is how to tell a browser artifact from a real header bug.
---

# Verifying "PDF opens inline, no download" in Playwright

## Core claim

`p.chromium.launch()` on this host runs `chromium_headless_shell`, which has **no built-in PDF viewer**.
Loading a PDF into an `<iframe>` (or navigating to one) therefore never renders: Chromium hands it to the
download manager and Playwright reports a `download` event with the PDF's filename, **even when the response
is `Content-Disposition: inline` + `Content-Type: application/pdf`**. Task 3784's first run showed
`pdf_downloads: ["spec.pdf"]` while PNG/TXT (same code path) showed none - the tell that it is the browser, not the server.

## How to tell artifact from bug (30 seconds)

1. Fetch the URL with `ctx.request.get(...)` (no browser rendering) and print `content-disposition`,
   `content-type`, `x-content-type-options`. If it is `inline` + `application/pdf` the server side is right.
2. Re-run only the PDF step in a browser that has a viewer.

## Fix

`p.chromium.launch(channel='msedge')` - Edge is installed at `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`
and has the PDF viewer. Result on 3784: `downloads: []`, the iframe loads `/api/attachments/{id}?inline=1`, and the
screenshot shows the real viewer toolbar (zoom, page number, print, save). `channel='chromium'` does NOT work here:
`PLAYWRIGHT_BROWSERS_PATH=C:\ms-playwright` only holds headless-shell builds for the revision the Python package
expects (`Executable doesn't exist at ...chromium-1223\chrome-win64\chrome.exe`).

Other things a viewer-style check should do on this host: `page.on('download')` **and** `ctx.on('page', ...)`
for `target=_blank` popups; for a text iframe read `frame.inner_text('body')`; prove non-renderable types
(svg/html with a `<script>` that sets `window.__pwned`) via `page.expect_download()` and assert the flag stays unset.

## Two smaller traps hit in the same session (TaskManager)

- **Worktree `frontend/node_modules` can be a partial install**: package folders exist (`vitest`, `typescript`) but
  `node_modules/.bin` is missing. `npx vitest` then fails with "not recognized", and `npx tsc` can print nothing and
  look like a clean typecheck. Check `ls node_modules/.bin`, and if missing run `npm ci` (about 1 min) before trusting any result.
- The old recipe selector `page.wait_for_selector('.app')` no longer exists: the root is now a shadcn
  `group/sidebar-wrapper`. Wait for `page.get_by_text('Jengo Work')` instead. (Also set `PYTHONIOENCODING=utf-8`
  when printing page text - the UI contains emoji and cp1252 stdout raises `UnicodeEncodeError`.)

## Update 2026-09-20 (review of PR #141): the inverse trap - msedge hangs on `target=_blank` file downloads

Re-verifying the merged build I split into one script for both browsers and lost ~10 minutes to a silent hang:

- With `channel='msedge'`, `locator.click()` on the docx/svg/html attachment link (`target="_blank"`, server sends
  `Content-Disposition: attachment`) never returned: `page.expect_download()` timed out, then a later run died with
  `Connection closed while reading from the driver` (killed by an outer `timeout`, exit 124). `no_wait_after=True` and a
  context-level `ctx.on('page', ...)` download hook did not rescue it. The viewer steps (PNG/TXT/PDF frame/Esc/backdrop/X) ran fine in the same Edge session.
- Plain `p.chromium.launch()` (headless shell) handles the same downloads: click, then a `ctx.on('page', lambda pg: pg.on('download', ...))`
  hook plus `page.on('download', ...)` records `report.docx`/`evil.svg`/`page.html` with no viewer and `window.__pwned` unset.

So: run the PDF step in msedge and the "must still download" steps in the default chromium, as two scripts. Always wrap
a browser script as `timeout 170 python -u script.py > out.txt` with a `print(..., flush=True)` per stage: a piped `| tail`
shows nothing until the process ends, so a hang looks like "still running". Stop a leftover script by exact PID
(`Get-CimInstance Win32_Process` filtered on the command line), never by image name - the host is shared.

## Reuse

Related: [[taskmanager-local-dev-bypass-auth-playwright-verification]],
[[taskmanager-no-launch-profile-drops-development-environment-3731]],
[[headless-orchestration-no-browser-mcp-transient-playwright-install]],
[[playwright-headless-hide-scrollbars-zeroes-gutter-and-taskmanager-sidebar-drag-resize-shipped-3783]]
(same class: a headless default silently changes what the check measures), and
[[taskmanager-inline-attachment-viewer-3784-physicalfile-forces-download-header]] (the refinement-side finding).
