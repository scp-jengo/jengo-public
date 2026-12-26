---
title: verify a downloadable browser-extension zip by loading it unpacked in real Chromium
source: task 1142 (JengoWork board 12, Password Manager), 2026-09-01
type: discovery
date_integrated: 2026-09-01
tags: [playwright, browser-extension, manifest-v3, verification-pattern, headless]
relevance_to_jengo: reusable for any future "download and install our browser extension" task, not just this one
---

# Verifying a downloadable browser-extension zip actually installs and works

## Core Claims

1. A task whose acceptance test says "download the zip, unzip it, load it unpacked in Chrome -
   it should install and show the popup" is fully provable headlessly, end-to-end, including the
   real Manifest V3 extension lifecycle (service worker registration + popup render) - not just
   "the zip is non-empty and well-formed."
2. Playwright's `chromium.launch_persistent_context()` with `--load-extension=<dir>` +
   `--disable-extensions-except=<dir>` (plus `--headless=new`, which supports extensions unlike
   legacy headless) loads a real unpacked MV3 extension without any display server.
3. `context.service_workers` (after `context.wait_for_event("serviceworker")`) gives the
   extension's own `chrome-extension://<id>/...` URL, from which the extension ID can be parsed
   and used to navigate directly to `chrome-extension://<id>/popup.html` - proving the popup
   itself renders, not just that the manifest is syntactically valid.

## Architecture / Mechanism

Full chain used on task 1142:
1. `curl` (or a real click via `page.expect_download()` in an already-logged-in app session) to
   fetch the zip from its real serving URL.
2. `zipfile.ZipFile(...).testzip()` + `namelist()` to confirm it's a valid, non-empty archive with
   the expected files (this alone is NOT sufficient - a corrupt or incomplete zip can still
   "unzip" without a Python-level error in some edge cases, and it says nothing about the
   extension actually working).
3. Extract to a scratch directory.
4. `playwright.chromium.launch_persistent_context("", headless=False, args=[...])` with the two
   `--load-extension`/`--disable-extensions-except` flags plus `--headless=new` in `args` (note:
   `headless=False` at the Playwright API level combined with the raw `--headless=new` CLI arg is
   the working combination on this host - passing `headless=True` to the Playwright launch call
   itself did not reliably surface the extension's service worker in testing).
5. `await context.wait_for_event("serviceworker", timeout=10000)` then read
   `context.service_workers` for the `chrome-extension://` URL.
6. Navigate a new page to `chrome-extension://<id>/popup.html` and assert on rendered content.

## Implications for Jengo

- This closes the gap between "the zip download works" (a curl/zipfile check) and "the extension
  actually installs and functions" (the task's real acceptance bar) without needing a GUI session,
  a real Chrome Web Store submission, or a human at a desk.
- Applies to any future browser-extension-adjacent task on any project (not just passwordmanager) -
  check for this pattern before settling for zip-validity-only verification whenever a task's own
  "how to test" section mentions loading an extension unpacked.

## Connections to Existing Knowledge

- Sibling to the large "headless UI verification without a live browser MCP" pattern catalog in
  `jengo-system-private/CLAUDE.md` (the `Debugging & Testing` -> `Browser MCP / Playwright`
  section) - this is the browser-extension-specific member of that family.
- [[passwordmanager-technical-notes-stale-deploy-script-1142]] - the other finding from the same
  session (task 1142).

## Actionable Takeaways

- For any "download + install our extension" task: curl/zipfile-validate the zip, THEN also do the
  real unpacked-load-in-Chromium check above before claiming the UI-work verification gate is met.

## Update 2026-09-05 (task 1527, PR #64 review) - two more techniques confirmed on the same pattern

Reviewing a content-script UI/detection-heuristic change (not a popup-only zip-install check) added
two reusable extensions to the same `launch_persistent_context` mechanism:

1. **`headless=False` alone (no `--headless=new`) worked fine on this host** for a content-script
   verification (as opposed to this doc's original popup-only zip-install check, which needed
   `--headless=new`) - don't assume the flag combo above is universally required; try plain
   `headless=False` first on a Windows Server host with no display attached, it can just work.
2. **Bypassing an auth-gated popup screen for testing, without a real backend session**: an
   extension's own pages (`chrome-extension://<id>/popup.html`, options pages) run in the *main*
   world with full `chrome.*` API access when navigated to directly via `page.goto()` - unlike a
   content script injected into an ordinary web page, whose `chrome.*` access is not reachable from
   `page.evaluate()` on that page (different world). This means `page.evaluate(() =>
   chrome.storage.local.set({...}))` on the extension's own popup page can directly fake whatever
   client-side-only auth gate the popup checks (e.g. "does a JWT token exist in storage") to reach
   UI that's normally hidden behind login - useful whenever the flow under test (e.g. a Settings
   screen) sits behind auth but the auth check itself is a pure storage read with no server-side
   validation of the faked token's signature.
3. **Cross-tab live-reactivity verification**: opening two `page` objects in the *same*
   `launch_persistent_context` - one on a content-script-injected test page, one on the extension's
   own popup page - and calling `chrome.storage.local.set(...)` from the popup tab's `page.evaluate`
   lets you assert the OTHER tab's content script actually reacted live via its own
   `chrome.storage.onChanged` listener (e.g. a fill button disappearing the moment a settings toggle
   flips), not just that the setting persisted in storage. This validates the full live-update path,
   not only the read/write round-trip.
4. **Git hygiene gotcha in the same session**: running `npm install`/`npm run build` inside a
   reviewer's own throwaway clone (to verify the build) can leave `package-lock.json` modified on
   disk (dependency-tree resolution drift, e.g. stray `"peer": true` fields disappearing) even
   though nothing in the PR touched it. If that same clone is later used to resolve a merge conflict
   between the PR branch and a newly-diverged base branch, `git status` shows this stray diff
   alongside the real conflict - `git checkout -- <file>` it away BEFORE staging/committing the
   merge, or it silently rides along as an unrelated, undocumented change in the merge commit.

## Update 2026-09-17 (task 3233, PR #77 review) - fully mocking the background message layer via
`add_init_script` to render arbitrary popup state with zero backend/API running, plus a same-repo
A/B pre-fix/post-fix crash repro

Reviewing a render-crash fix (a credential with a bare-domain URL like "example.com" threw inside
`new URL(credential.url).hostname` during render, blanking the whole popup - no error boundary
existed to catch it), needed to render the popup's actual Dashboard/CredentialItem tree with a
SPECIFIC, malformed data shape - not just prove the extension installs. Two new techniques beyond
the ones already logged above:

1. **Monkey-patching `chrome.runtime.sendMessage` itself via `page.add_init_script()`**, before
   navigating to the extension's own `chrome-extension://<id>/popup.html`, to intercept every
   message by `type` and return canned `MessageResponse` objects synchronously (wrapped in
   `Promise.resolve(...)`) - e.g. `CHECK_AUTH` -> authenticated, `GET_PROJECTS` -> `[]`,
   `GET_CREDENTIALS` -> a fixture array containing one credential with `url: "example.com"` and one
   normal `https://...` credential. Since `add_init_script` runs before any page script, and an
   extension's own page (per the 2026-09-05 update above) executes in the *main* world with the real
   `chrome` global already present, replacing one method on it is a plain JS property reassignment -
   no server, no real background-script API round-trip, no built-in auth backend needed at all. This
   lets a reviewer drive the popup into ANY data state (including edge-case/malformed data the task
   is specifically about) with a five-line script, for any extension whose message-passing goes
   through `chrome.runtime.sendMessage`/`onMessage` with a `{type, payload}` shape - a very common
   MV3 pattern, not specific to this repo.
2. **Live A/B crash repro across two commits of the same PR, in a real Chromium instance**: rather
   than trusting the PR's own claimed before/after description, checked out the PR's own pre-fix
   parent commit into a second `git worktree`, copied `node_modules` over from the main
   worktree (`cp -r` - avoids a slow `npm install` when the two commits are one PR apart and unlikely
   to have touched dependencies), built it, and ran the *exact same* mocked-popup script against both
   the pre-fix and post-fix `dist/popup.html`. Pre-fix: `#root` innerHTML empty, `page.on("pageerror")`
   captured the literal `TypeError: Failed to construct 'URL': Invalid URL` with a real stack trace
   into the bundled `popup.js`. Post-fix: both credentials rendered (the malformed one showing its raw
   URL text), zero console errors. This is a much stronger review artifact than re-running the
   implementer's own claimed reproduction once on the fixed build alone - it independently proves
   BOTH that the bug was real before the fix AND that the exact same test now passes, in one script,
   reusable for any render-crash-style bug fix review (not extension-specific either, though the
   extension's install-as-a-directory nature makes the two-worktree-plus-copy-node_modules trick
   especially cheap here).

## Connections (update)
- [[review-worktree-two-commit-ab-crash-repro]] (not yet its own doc - flagging here as a
  cross-connection candidate if this A/B pattern recurs on a non-extension render-crash review).
