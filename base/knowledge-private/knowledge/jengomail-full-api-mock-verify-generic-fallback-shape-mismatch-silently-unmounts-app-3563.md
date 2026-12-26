---
title: "JengoMail full-API-mock Playwright verification: a generic catch-all fallback that returns the wrong shape for an unlisted endpoint silently unmounts the whole React app (no error, .sidebar itself times out)"
source: Task 3563 (JengoMail board 37, "Sort account mailbox list: Inbox first, then Drafts and Sent")
type: pattern
date_integrated: 2026-09-22
tags: [jengomail, headless-verification, playwright, page-route-mock, react-uncaught-render-error]
relevance_to_jengo: sharpens the existing full-API-mock verification pattern (jengomail-vite-playwright-full-api-mock-plus-wal-sidecar-copy-3009.md) with a specific, confusing failure mode found while applying it.
---

# JengoMail full-mock Playwright verification: generic fallback shape mismatch unmounts the app silently

## Core Claims

1. The established pattern for verifying a JengoMail frontend change without a real backend/IMAP
   (see [[jengomail-vite-playwright-full-api-mock-plus-wal-sidecar-copy-3009]]) is `npx vite`
   + Playwright `page.route("**/api/**", handler)` mocking every call. For a small, additive
   change it's tempting to hand-mock only the 4-5 endpoints the changed code path obviously
   touches and add a generic catch-all for everything else (`GET -> 200 []`, other methods
   `-> 200 {}`), since MailView.tsx fires many endpoints on mount/interaction that have nothing
   to do with the change under test.
2. That generic catch-all is unsafe for any endpoint whose real response is a plain object with
   required fields, not a bare array - `ThreadPage`/`MessagePage` (`{ total, skip, take,
   threads/messages, ... }`) is the concrete example. `selectFolder()` awaits
   `api.threads(...)` and assigns the raw JSON straight into `page` state; a bare `[]` from the
   catch-all satisfies nothing about that shape, and a later render read (e.g. `page.total` /
   `.messages.map(...)`) throws a TypeError during render.
3. The observable symptom is NOT an error message anywhere obvious: no console error fires (it's
   a React render-phase throw, no `try/catch` net in this app), and because there's no error
   boundary, React unmounts the ENTIRE app root. The next Playwright assertion doesn't fail with
   something like "element not clickable" - it fails on locators that had ALREADY been found
   successfully moments earlier (here: `.sidebar` itself timed out, right after having grabbed
   `.account-name` and `.folder-name` inside that same `.sidebar` seconds before). That pattern -
   a previously-working locator going stale mid-script with no other symptom - is the tell.
4. Fix: give the generic catch-all a smarter default per HTTP-verb-and-shape-family instead of one
   blanket `[]`/`{}`, or (safer, done here) explicitly mock every endpoint the exercised
   interaction actually triggers, even ones unrelated to the assertion itself (in this task:
   `/api/accounts/1/threads`, triggered only by the *click-a-folder* interaction added purely to
   check for a click/select regression, not by the sort/order assertion).

## Architecture / Mechanism

```
# Symptom trace, in order:
page.click(".account-name")                 # OK - sidebar/folders render fine, order-mocked endpoints only
page.locator(".folders .folder-name")...    # OK - order assertion passes
page.locator(".folder").filter(has_text=X).first.click()   # click succeeds (no exception)
page.wait_for_selector(".folder.active")    # TIMEOUT - selectFolder() ran, fetched /threads,
                                             # got [] instead of {total,...}, a later render read
                                             # threw, whole tree unmounted, .active never a
                                             # ppears because nothing is mounted anymore
page.locator(".sidebar").inner_html()       # TIMEOUT too - proves total unmount, not a
                                             # click-target miss
```

## Implications for Jengo

- When hand-mocking `page.route()` for a JengoMail verification, treat ANY endpoint reachable
  from the interaction you're about to perform as in-scope for an accurate mock - not just the
  endpoints feeding the specific assertion. A click that "just" tests an unrelated regression
  (click/select behavior) can trigger a completely different data-fetch (`selectFolder` ->
  `api.threads`) that a lazy catch-all silently breaks.
- If a previously-successful Playwright locator suddenly times out with zero console/page errors
  logged, suspect a shape-mismatched mock causing a full React unmount before reaching for
  click-target/selector-syntax theories - add a `page.on("pageerror", ...)` listener (cheap,
  always worth having) and re-run; it will surface the real TypeError immediately once the
  handler is in place, rather than each individual locator call just timing out one by one.

## Connections to Existing Knowledge

- [[jengomail-vite-playwright-full-api-mock-plus-wal-sidecar-copy-3009]] - the base pattern this
  sharpens; that doc's own example hand-mocked five endpoints with real shapes and never hit
  this, because it never used a shape-blind catch-all default.

## Actionable Takeaways

- Always attach `page.on("pageerror", ...)` when using the full-API-mock pattern - it is the
  difference between "the assertion after this one times out for no visible reason" and "here is
  the exact TypeError and line".
- A generic `page.route()` fallback for unmocked JengoMail endpoints should default per response
  shape family (array-returning list endpoints vs. object-returning page/status endpoints), not
  one blanket value for every unlisted GET.
