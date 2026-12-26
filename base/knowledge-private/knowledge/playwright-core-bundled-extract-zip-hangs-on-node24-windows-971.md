---
title: playwright-core's own bundled zip extractor hangs indefinitely on Node v24.16.0 (Windows dev server) — Python zipfile fallback fixes it
source: task 971 (JengoWork board 1), PR #772, owner/seo-god
type: discovery
date_integrated: 2026-08-30
tags: [playwright, chromium, extract-zip, yauzl, node, windows, build-agent, host-wide]
relevance_to_jengo: host-wide bug — affects ANY repo on this dev server whose build/verification
  flow runs `npx playwright install`, not just seo-god. A future session hitting a stuck/empty
  playwright-install log on this host should suspect this before re-diagnosing from scratch.
---

# `npx playwright install` hangs on this host — it's an extraction bug, not a slow/flaky download

## Core Claims

1. On this orchestration host (Windows Server 2022, Node v24.16.0), `npx playwright install
   chromium chromium-headless-shell` can hang **indefinitely** after the download's progress bar
   reaches 100% — not "slow", genuinely stuck, confirmed sitting at the same 3 extracted files for
   10+ minutes across multiple clean attempts.
2. The download itself is NOT the problem. Every attempt observed (5+ across two sessions)
   completed the ~170-190 MiB CDN download within about a minute, to a byte-complete, valid zip
   (confirmed via each zip's End-Of-Central-Directory record, `PK\x05\x06` in the last 22 bytes).
3. The hang is inside **playwright-core's own bundled extraction step** — reproduced with zero
   `build-agent.py`/`npx`/lock-contention involvement at all: a standalone Node script requiring
   `playwright-core/lib/zipBundle.js` and calling its `extract(zipPath, {dir})` directly on an
   already-downloaded, complete, non-corrupt archive never resolved after 2+ minutes (tested to
   90s and 120s separately, both hung). Meanwhile Python's stdlib `zipfile.extractall()` on the
   **byte-identical** archive completed in ~2 seconds, both times.
4. Ruled out as causes (each tested independently, on this host, this session):
   - **Machine-wide lock contention** (a real, separate, also-confirmed-live bug — see below):
     tested with a fully private `PLAYWRIGHT_BROWSERS_PATH` pointed at a per-repo directory no
     other process touches. Still hung.
   - **Windows Defender real-time scanning**: added explicit exclusions for both the private
     cache dir and a bare scratch extraction target (`Add-MpPreference -ExclusionPath`) before
     re-testing. Still hung, both as the full CLI flow and as the isolated `extract()` call.
   - **Slow/contended disk I/O in general**: ruled out directly — Python's `zipfile` extracting
     the identical bytes to the identical kind of disk took ~2 seconds.
   - **CPU starvation from a heavily-loaded shared host**: plausible-sounding but not what's
     actually happening — the stuck process's `Get-Process` CPU time barely grew over minutes of
     wall-clock (idle-looking, not "slowly grinding"), consistent with a real hang/deadlock inside
     the extraction code, not scheduling starvation.
5. `playwright-core`'s extraction path (`lib/server/registry/oopDownloadBrowserMain.js` ->
   `import_zipBundle.extract` -> bundled `extract-zip`/`yauzl`) has no visible timeout of its own;
   the CLI's outer wait is on the forked child process's `'exit'` event, which never fires if the
   extraction step inside that child never returns. **Raising `npx playwright install`'s own
   timeout cannot fix this** — it's a hang, not a slow-but-finite operation; a longer timeout (or
   a naive retry) just burns more wall-clock arriving at the identical stuck state.

## Separate, also-real, also-confirmed bug: shared machine-wide lock contention

Independent of the extraction hang above: this host runs many concurrent agent sessions/build
agents, all defaulting to the SAME machine-wide Playwright browser cache (`C:\ms-playwright`, or
`%LOCALAPPDATA%\ms-playwright` when `PLAYWRIGHT_BROWSERS_PATH` is unset). playwright-core takes an
exclusive `__dirlock` for the whole install; a second concurrent install targeting the same shared
directory can steal/corrupt that lock (`onCompromised`) and crash or corrupt the first one's
install. Confirmed live 2026-08-29/30: the shared `C:\ms-playwright\__dirlock` directory's mtime
was actively refreshing in real time while this investigation ran, and `chromium-1208` existed in
the shared cache without `chromium_headless_shell-1208` ever having successfully landed. **Fix:**
point every build/verification flow's install at a private, per-checkout directory via
`PLAYWRIGHT_BROWSERS_PATH` (must be set for both `npx playwright install` and any later
`chromium.launch()`/`npm run build` step that needs to find the same browsers). This alone does
NOT fix the extraction hang (see above) — both problems needed independent fixes.

## The fix: Python zipfile fallback, not a timeout change

`scripts/server/build-agent.py` (seo-god) now does, after the primary install + one retry both
still fail:
1. Search the OS temp dir for the zip `npx playwright install` already downloaded
   (`%TEMP%/playwright-download-*/playwright-download-{browser}-win64-{revision}.zip` — this path
   pattern is playwright-core's own, from `registry/index.js`'s `downloadFileName` template),
   filtered to files created after the install attempt started, and verified complete via the
   EOCD-signature check above.
2. Extract it with Python's `zipfile` directly into
   `PLAYWRIGHT_BROWSERS_PATH/<name-with-dashes-as-underscores>-<revision>/` — the exact directory
   naming `registry/index.js` uses (`browserDirectoryPrefix.replace(/-/g, "_") + "-" + revision`).
3. Write an empty `INSTALLATION_COMPLETE` marker file in that directory — the only thing
   playwright-core's own "is this browser installed" check (`browserDirectoryToMarkerFilePath`,
   both the CLI and the runtime launcher use it) actually looks for. A `.links/` bookkeeping
   folder also exists in a real install but is NOT required — it's advisory cross-project cache
   dedup, not read by `chromium.launch()`.

**Verified end-to-end, not just "files exist":** after building this recovery path, ran it for
real against genuine downloaded zips for both `chromium` and `chromium-headless-shell`, then
launched both recovered installs via `playwright-core`'s own `chromium.launch()` (default and
explicit `headless: true`) — real page navigation and text rendering succeeded for both browser
variants. This is what actually proves a `zipfile`-recovered install is indistinguishable from a
real `npx playwright install` one at runtime, not just structurally similar.

## Executable path convention (win-x64), from `registry/index.js` `EXECUTABLE_PATHS`

- `chromium` → `<install-dir>/chrome-win64/chrome.exe`
- `chromium-headless-shell` → `<install-dir>/chrome-headless-shell-win64/chrome-headless-shell.exe`

## Reuse

Any future task on this host that needs a working Playwright browser for build/prerender/E2E
verification and hits a stuck-forever or empty `playwright-install*.log` should:
1. Suspect this bug first, not lock contention or slowness — check whether the zip in
   `%TEMP%/playwright-download-*/` is already complete (EOCD check) while the process itself sits
   idle. If so, this is the extraction hang, not a download problem.
2. Either adopt the same Python `zipfile` recovery pattern (safe, verified, no vendored-code
   patching required), or — if working outside a Python-based build script — do the equivalent
   with any language's zip library; the constraint is only "don't use playwright-core's own
   bundled extractor on this host", not "must use Python" specifically.
3. Separately, ALWAYS set `PLAYWRIGHT_BROWSERS_PATH` to a private, non-shared directory on this
   host regardless — the lock-contention bug is real and independent, and will bite any project
   sharing the default machine-wide cache even once the extraction hang is worked around.

## Related

- [[seo-god-prerender-chromium-gate-plus-gh-actions-billing-outage-938]] — same repo, same
  general area (missing `chromium_headless_shell` binary), different specific bug (prerender.mjs's
  own error handling, not the install step itself).
- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] — a different
  Playwright-on-this-host gotcha (no browser MCP tool in headless sessions; transient local
  install works). Worth checking together: a transient `npm install --no-save playwright` +
  `npx playwright install` for ad-hoc UI verification on this host can hit this exact same
  extraction hang.
- Not yet investigated: whether pinning this host's Node to an older LTS (v22) instead of v24.16.0
  would sidestep the bug, or whether a newer `playwright-core` release has since fixed its bundled
  `extract-zip`/`yauzl` dependency. Left as a follow-up if the recovery-path workaround ever proves
  insufficient (e.g. a future Chromium revision's zip structure doesn't match the assumptions
  above).
- **Re-confirmed same day, task 1011 (PR #774):** hit the identical symptom again on this same
  host trying to verify a new page's static prerendering — both `npx playwright install
  chromium-headless-shell` and the project's own `node_modules/.bin/playwright install
  chromium-headless-shell` reported success, but `chromium_headless_shell-1208`'s executable
  never landed on disk. `prerender.mjs`'s own graceful-degradation path (task 938) meant this
  didn't block the task — `npm run build` still succeeded and skipped the prerender step for all
  5 routes identically. See [[seo-god-new-public-marketing-page-wiring-checklist-1011]].
