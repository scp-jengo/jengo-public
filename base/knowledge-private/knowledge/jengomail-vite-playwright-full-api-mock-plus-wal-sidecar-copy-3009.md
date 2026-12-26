---
title: Verifying a React feature via bare Vite dev server + full Playwright page.route() API mocking (no backend at all), plus a SQLite WAL sidecar-copy gotcha when reusing another worktree's seeded DB
source: Task 3009 (JengoMail board 37, "Add a Send button so drafts can be edited and sent from Drafts")
type: pattern
date_integrated: 2026-09-09
tags: [jengomail, headless-verification, playwright, vite, page-route-mock, sqlite-wal]
relevance_to_jengo: extends the existing headless-verification pattern family in jengo-system-private/CLAUDE.md (the coachingplatform "client-only feature via bare vite dev, no backend" pattern) with a more general variant that doesn't depend on the app having a silent-fallback try/catch; also documents a real time-costing SQLite mistake worth not repeating.
---

# JengoMail drafts-send: full-mock Playwright verification + WAL sidecar gotcha

## Core Claims

1. `jengomail-dev-auth-bypass-sqlite-seed-verify.md` already established that this sandbox has
   no reachable real IMAP/SMTP server. For task 3009 (editable Drafts view + Send button) that
   ruled out a real end-to-end round trip through the actual backend entirely, since even
   *loading* the Drafts folder list requires a live IMAP connection.
2. The fix used instead: run only `npx vite --port <free>` (no `dotnet run`, no seeded DB, no
   dev-auth cookie at all) and intercept **every** `**/api/**` request with Playwright's
   `page.route()`, fulfilling each with a realistic hand-built JSON response matching the app's
   real TypeScript response shapes. This drives the REAL, unmodified React component tree
   (routing, state, conditional rendering, form pre-fill, POST payload construction) end-to-end
   in a real browser, with literally zero backend process running.
3. This is a more general sibling of the coachingplatform pattern already in CLAUDE.md
   (`headless-verify-spa-client-only-feature-via-bare-vite-dev-no-backend-918.md`) — that one
   works specifically because the target page's own fetch call is wrapped in a silent
   try/catch-with-fallback, so the app happens to render its default state with the backend
   unreachable. The `page.route()` variant doesn't need that precondition: it supplies real
   (mocked) success/error responses for every call the page makes, so it works even when a
   feature's correctness depends on the ACTUAL response content (pre-filled form fields, a
   POST body's exact payload, a 502-error message rendering inline) — not just on the
   default/empty state.
4. Concretely for this task: mocked `/api/auth/me`, `/api/accounts`, `/api/accounts/1/folders`
   (with a `Folder.attributes` array including `"Drafts"` to exercise the real \Drafts-detection
   branch), `/api/accounts/1/messages` (returning the draft, then an empty list after "send" to
   prove the list actually refreshes), `/api/accounts/1/message` (the draft's full detail), and
   `/api/accounts/1/drafts/send` (both a 200 success and, keyed off a sentinel subject string
   sent by the test, a 502 failure) — five real assertions (pre-fill correctness, POST payload
   correctness, pane-clears-and-list-refreshes on success, form-stays-open-with-content-intact
   on failure, no console errors) all passed against the real compiled `MailView.tsx` +
   `DraftEditor.tsx` + `api.ts`.
5. Separate real mistake made and fixed this session: reused another already-existing worktree's
   (`jengomail-1497`) seeded `App_Data/jengomail.db` (which already has schema + a
   `MailAccounts` row + matching `dp-keys` for `DataProtection` decryption) by copying just the
   `.db` file. SQLite in WAL mode (the default for this repo, confirmed via presence of
   `.db-wal`/`.db-shm` files at the source) keeps recently-committed rows in the `-wal` file, not
   the main `.db` file, until a checkpoint happens. Copying only `jengomail.db` produced a file
   with the correct schema but a `MailAccounts` table with **zero rows** — `sqlite3 ... ".tables"`
   worked but `SELECT * FROM MailAccounts` was empty, no error, looked exactly like "this DB was
   never seeded." Copying `jengomail.db-wal` and `jengomail.db-shm` alongside it immediately
   fixed it. (In the end this copied DB wasn't even needed for the final verification approach —
   caught and abandoned in favor of the backend-less `page.route()` technique above once it
   became clear the copied account was a fake `user@example.com` host anyway, of no use for
   a real IMAP-dependent flow — but the WAL gotcha is worth keeping for the next task that
   legitimately does need a seeded local DB.)

## Architecture / Mechanism

```
npx vite --port <free-port> --strictPort   # frontend-only, no backend, no dev-auth
# Playwright (python sync API):
page.route("**/api/**", handle_route)      # one handler, path-switch on req.url + req.method
page.goto(BASE)
# ... drive the real UI (click folder, click message, fill fields, click Send) ...
# assert on: input_value(), inner_text(), locator(...).count(), and the CAPTURED
# request bodies from inside handle_route (append to a list, assert on it after)
```

For the WAL gotcha: `cp source/App_Data/jengomail.db dest/` is NOT a safe DB copy on its own.
Always also copy the `-wal` and `-shm` sidecars (or `sqlite3 source.db ".backup dest.db"`, which
correctly folds WAL content into the copy in one step and needs no sidecar files at all).

## Implications for Jengo

- Before reaching for the coachingplatform-style "does the target page's fetch swallow errors"
  check, consider whether `page.route()` full-mocking is simpler and more powerful — it covers
  strictly more cases (anything a JSON-contract-driven UI touches) at roughly the same setup
  cost, and doesn't depend on a specific error-handling accident in the app under test.
- For JengoMail specifically: any future task needing to exercise a Drafts/folder-aware UI
  branch, or any POST payload assertion, can reuse this exact `handle_route` skeleton rather
  than standing up a real backend + fake IMAP account.
- Any future SQLite-backed repo on this host: `cp` a `.db` file alone is silently wrong whenever
  the source is in WAL mode (check for `.db-wal`/`.db-shm` before assuming a bare copy is
  complete) — `sqlite3 src.db ".backup dst.db"` is the correct one-step alternative.

## Connections to Existing Knowledge

- [[jengomail-dev-auth-bypass-sqlite-seed-verify]] — the sibling pattern for JengoMail tasks
  that DO need a real seeded account (account CRUD, anything not gated behind a live IMAP read).
  This task's pattern is for the complementary case: a feature gated behind IMAP-sourced data
  that can't be reached at all from this sandbox.
- [[jengomail-drafts-folder-read-only-no-send-path-3009]] — the refinement-time diagnosis this
  task's implementation resolved; see its own "Update 2026-09-09" section.
- CLAUDE.md's `headless-verify-spa-client-only-feature-via-bare-vite-dev-no-backend-918` — the
  narrower sibling pattern this generalizes.

## Actionable Takeaways

- Default to `page.route()` full-mocking for any JengoMail frontend verification that needs to
  prove response-content-dependent behavior (pre-fill, payload shape, error rendering), not just
  "does it render without crashing."
- Never trust a bare `cp` of a SQLite `.db` file on this host without checking for WAL sidecars
  first; prefer `sqlite3 src ".backup dst"`.
