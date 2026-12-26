---
title: JengoMail has no live IMAP/SMTP test mailbox on this orchestration host - seed a fake MailAccount row directly and verify at the API layer instead
source: JengoWork task 3725 (scheduled sending for draft compose)
type: discovery
date_integrated: 2026-09-22
tags: [jengomail, testing, verification, imap, playwright, dev-bypass]
relevance_to_jengo: unblocks live/browser verification of JengoMail changes that touch folders or messages, which otherwise looks impossible in this sandbox
---

# JengoMail live verification: no real IMAP/SMTP mailbox exists here, but most backend wiring doesn't need one

## Core Claims

1. `AccountsController.Create` requires a real, successful IMAP login
   (`MailboxService.VerifyLoginAsync`) before it will insert a `MailAccount` row - there is
   no way to create a usable-looking test account through the normal API without real IMAP
   credentials.
2. `MailController`'s folders endpoint (`GET api/accounts/{id}/folders`) always calls
   `MailboxService.GetFoldersAsync` live - there is no cache fallback. A `MailAccount` row
   with a fake `ImapHost` (e.g. `test.example.com`) will 500 on this endpoint, so the mail
   sidebar can never show real folders and a Drafts-folder screen can never be opened
   through the browser for such an account. This is a hard, pre-existing environment gap on
   this orchestration host (no IMAP/SMTP test server reachable), not something introduced
   by any one task - AGENT_PROGRESS.md entries as far back as task 3190/3544 already show
   "pre-existing MailKit ECONNREFUSED" console errors treated as expected noise.
3. However, most of the *backend wiring* that a JengoMail feature actually changes does
   NOT need IMAP/SMTP at all:
   - `MailActionsController.Account()` (used by nearly every mail-actions endpoint) is a
     DB-only lookup (`AccessibleAccountAsync`), not an IMAP call.
   - `ProposalExecutionService.ExecuteAsync`'s `SendMail` branch only inserts an
     `OutboxQueueItem` row - it never calls `SmtpService` itself. Only `OutboxService`'s
     10-second background tick calls `SmtpService.SendAsync`, and only once `DueAt` has
     passed.
   - `GET api/accounts/{id}/message` reads from `MailCacheService.TryGetMessageAsync`
     (the `CachedMessages` table) before ever falling back to a live IMAP fetch.
4. This means a `MailAccount` row can be inserted directly into the SQLite DB (bypassing
   `AccountsController.Create`'s IMAP check entirely, e.g. via a small Python
   `sqlite3` script against `JengoMail.Api/App_Data/jengomail.db`) with a fake `ImapHost`,
   and still be fully usable for testing anything that stays within the DB-only/cache-only
   code paths above - which covers most of `MailActionsController`, `ProposalsController`,
   and `ProposalExecutionService`.
5. Dev-bypass login (`Auth:DevUser` in `appsettings.Development.json`, already set to
   `jengo` in this repo) signs in via `GET /api/auth/login` and sets `ClaimTypes.Email` to
   `"{DevUser}@localhost"` - seed the fake `MailAccount.OwnerEmail` with that exact value
   so `CurrentUser.Email(User)`-scoped queries find it.

## Architecture / Mechanism

```
Real IMAP/SMTP needed:           NOT needed (DB/cache only):
- AccountsController.Create      - MailActionsController.Account() (DB lookup)
- GET .../folders                - ProposalExecutionService.SendMail branch (queues only)
- GetMessagesAsync (uncached)    - OutboxQueueItem CRUD (cancel-send, outbox listing)
- OutboxService's actual SMTP    - GET .../message when already cached
  send at DueAt tick
```

## Implications for Jengo

Do not treat "no real IMAP/SMTP test mailbox in this environment" as a reason to skip live
verification of a JengoMail backend change and fall back straight to `feedback` status.
Instead:
1. Seed a fake `MailAccount` row directly via SQL (bypass the API's login check).
2. Start the dev server (`ASPNETCORE_ENVIRONMENT=Development`, dev-bypass already
   configured) and log in via `GET /api/auth/login` to get a real session cookie.
3. Drive the actual changed endpoint(s) with `curl` against the real running server + real
   SQLite DB - this is meaningfully stronger evidence than the xUnit in-memory-SQLite test
   fixture alone, because it exercises the real routing/auth/DI pipeline.
4. For a frontend regression check, Playwright against the same dev-bypass session can
   still open modals/screens that don't require folder data (e.g. the compose-new-mail
   modal) even though a Drafts-folder screen for the same fake account will 500 on the
   folders call - screenshot the 500 error itself as visible confirmation of *why* that
   screen is unreachable here, rather than silently guessing.
5. Only fall back to `feedback`/disclosed-unverified for the specific slice that genuinely
   needs a live IMAP/SMTP round trip (e.g. "does the mail actually leave via SMTP once
   DueAt passes") - state that gap plainly rather than treating the whole feature as
   unverifiable.

## Connections to Existing Knowledge

- [[jengomail-scheduled-send-outbox-already-exists-3725]] - the refinement-time discovery
  that the outbox queue/OutboxService already exists; this note is the verification-side
  follow-up once that plan was implemented.
- General pattern: `headless-orchestration-no-browser-mcp-transient-playwright-install.md`
  already establishes "don't assume no browser" before falling back to `feedback` - this
  note adds the JengoMail-specific "don't assume no test data either, seed it yourself
  within the DB/cache-only code paths" corollary.
- [[jengomail-sender-auth-panel-4483-pr57-partial-implementation]] (2026-09-30 update) -
  extends this note with the component-harness + route-mock technique below, for a code
  path that is NOT DB/cache-only and genuinely needs live IMAP for its success path.

## Actionable Takeaways

- Before marking a JengoMail UI/backend task `feedback` for "can't verify, no test
  mailbox": check whether the changed code path is DB/cache-only (most of
  `MailActionsController`/`ProposalsController`/`ProposalExecutionService` is) - if so,
  seed a fake account directly and verify live via curl + Playwright instead.
- `AccountsController.Create` and the folders/live-message-fetch endpoints are the actual
  hard IMAP/SMTP wall in this codebase - not the whole app.

## Update 2026-09-30 - a feature endpoint that is NOT DB/cache-only (needs live IMAP by
design) is still browser-verifiable, via component-harness + route-mock

Task 4483's new `SenderAuthController` endpoint always calls
`MailboxService.GetFullMessageAsync` live (Reply-To/Return-Path headers are never cached,
by design - see the linked doc) - it doesn't fit this note's "DB/cache-only" escape hatch
at all. Worse, the normal in-app navigation path to ANY message for a seeded fake account
is *also* blocked: `MailController.Folders` (`GET .../folders`) always calls
`MailboxService.GetFoldersAsync` live with no cache fallback, 500s immediately for a fake
`ImapHost`, and the sidebar folder tree never renders - so a real user flow (expand
account -> click INBOX -> open message -> expand panel) is unreachable in this
environment even for a feature that itself only needs `/api/accounts/{id}/senderauth`,
not `/folders`.

Fix: bypass the app's own router/folder-tree entirely with a throwaway Vite scratch entry
(`frontend/harness.html` + `frontend/src/dev-senderauth-harness.tsx`, both deleted before
the final commit - this is the SAME technique as
`headless-verify-vite-scratch-entry-playwright-screenshot.md` from a client Insights,
confirmed to generalize cleanly to a different repo/stack):
```tsx
// dev-senderauth-harness.tsx
createRoot(document.getElementById('root')!).render(
  <LanguageProvider loggedIn={true}>
    <SenderAuthPanel accountId={1} folder="INBOX" uid={42} authResult={null} />
  </LanguageProvider>
)
```
`npx vite --port 5241` (repo's own `vite.config.ts` already proxies `/api` to the backend
on 5240 - no extra proxy setup needed), then dev-bypass login against that SAME origin
(`page.goto('http://localhost:5241/api/auth/login')`, cookie applies through the proxy)
before navigating to `/harness.html`. This proved the REAL component, mounted for real,
making REAL network calls - not a re-implementation.

Two passes, covering both halves the DB/cache-only path can't:
1. **Error path, unmocked**: the seeded fake account's `ImapHost` genuinely can't resolve
   -> the panel's expand click fired the real fetch, got a real `502`, and rendered it in
   the panel's own error UI. This confirms the endpoint is correctly wired through the
   real HTTP/auth/DI/routing pipeline (a `502` at the IMAP boundary, not a `500` from a
   wiring bug) - matching this doc's "clean 502 not 500" signal used elsewhere.
2. **Success path, `page.route()`-mocked**: intercepted just the one
   `**/api/accounts/1/senderauth**` request and `route.fulfill()`'d a realistic
   spoofed-sender JSON payload (mismatched Reply-To/Return-Path, DMARC fail). This is the
   ONLY way to see the full success-state render (field table, colour-coding, all three
   plain-language warnings) in an environment with no reachable real IMAP/SMTP at all -
   confirms the component's own rendering logic is correct even though the underlying
   live network call structurally cannot succeed here.

Generalizes beyond JengoMail: whenever a component's OWN endpoint doesn't need live IMAP
but everything upstream of it in the app's normal navigation does, don't downgrade to
"can't verify, no browser reachable" - mount the component directly and mock only the one
call that can't succeed in this environment, leaving everything else real.
