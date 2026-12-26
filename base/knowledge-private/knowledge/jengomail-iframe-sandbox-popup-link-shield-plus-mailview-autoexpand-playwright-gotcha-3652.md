---
title: JengoMail message iframe sandbox blocks popups; MailView sidebar auto-expand is a Playwright click trap
source: JengoWork task 3652 (Open email links in a new browser tab)
type: pattern
date_integrated: 2026-09-22
tags: [jengomail, iframe-sandbox, playwright, verification, html-sanitization]
relevance_to_jengo: reusable pattern for any app sandboxing untrusted HTML, and a concrete Playwright trap specific to JengoMail's MailView sidebar that will recur on any future task touching account/folder navigation
---

# JengoMail message iframe sandbox blocks popups; MailView sidebar auto-expand is a Playwright click trap

## Core Claims

1. A sandboxed iframe with `sandbox=""` blocks `allow-popups` — meaning a link that already had `target="_blank"` in the *sender's own HTML* still gets silently swallowed on click, and an untargeted link navigates the iframe's own document in place instead of opening a new tab. Loosening to `sandbox="allow-popups allow-popups-to-escape-sandbox"` fixes this while `allow-scripts`/`allow-same-origin`/`allow-top-navigation`/`allow-forms` stay withheld, so untrusted HTML still cannot execute or navigate the parent page.
2. Forcing `target="_blank"` consistently (regardless of the sender's own value) requires a server-side (or client, pre-`srcDoc`) rewrite pass — the sandbox change alone is not sufficient, since an untargeted anchor still navigates the iframe context in place even once popups are allowed.
3. JengoMail's `MailView.tsx` sidebar auto-expands the FIRST mail account on initial load (`restoredExpandedRef` effect, no saved `sidebar-expanded-accounts` preference) — a fresh Playwright session against a newly-seeded account will already show the folder tree expanded by the time the page settles.
4. Clicking `.account-name` when the account is ALREADY expanded (per #3) does not reliably toggle it closed — in practice the click can land on the trailing `✎` (edit-account) icon button inside that same flex-row div, opening the `EditAccountModal` and leaving a `.modal-backdrop` that intercepts every subsequent click until dismissed. The bug the click showed ("500 Internal Server Error" banner) was a load-bearing red herring from an *earlier* unstubbed-route debug pass, not caused by this click.

## Key Concepts

- **HtmlImageShield / HtmlLinkShield**: JengoMail's established pattern for a regex-based, server-side HTML sanitization pass applied once in `MailController.Message`, right before the body is returned. `HtmlLinkShield` (new, this task) is a direct sibling of the pre-existing `HtmlImageShield` (tracker/image blocking, taak 1469) — same shape: a `partial class` with `[GeneratedRegex]` matchers and an `Apply(html)` method returning a small result record with counters.
- **`sandbox="allow-popups allow-popups-to-escape-sandbox"`**: the minimum grant needed for a sandboxed iframe's links to open real new tabs, without granting script execution or same-origin access.

## Architecture / Mechanism

`MailController.Message` already ran `HtmlImageShield.Apply(html, mode)` before returning the message body. `HtmlLinkShield.Apply(shielded.Html)` was chained immediately after it (image shield output feeds link shield input) — this is the ONLY place either shield runs; the frontend does no HTML rewriting of its own, so there's no double-processing risk. The regex approach mirrors `HtmlImageShield`: match `<a\b[^>]*>`, extract `href` via a named group, branch on scheme (`mailto:` → untouched, empty/`#`/`javascript:` → strip the `href` entirely, `http(s)://` → strip any existing `target`/`rel` and insert `target="_blank" rel="noopener noreferrer"` before the tag's closing `>`, anything else e.g. `tel:`/relative → untouched).

## Implications for Jengo

- Any future JengoMail HTML-sanitization need (a third shield) should follow this exact `HtmlXShield` shape and be chained in `MailController.Message` the same way — it's now a 2-deep established convention, not a one-off.
- Any OTHER Jengo-maintained app that renders untrusted/user HTML in a sandboxed iframe (there may be others across the Jengo portfolio) should be checked for this same `sandbox=""` popup-blocking gotcha — it is a generic browser platform behavior, not JengoMail-specific.
- When Playwright-verifying ANY JengoMail MailView flow (not just this task) against a freshly seeded single-account DB: do not click `.account-name` at all if only one account exists — it auto-expands on load. If multiple accounts exist and one must be expanded/collapsed for a test, target the chevron/dot span specifically or use a bounding-box-aware click, not the whole `.account-name` div, since the trailing icon buttons sit inside that same clickable region.

## Connections to Existing Knowledge

- Builds directly on [[jengomail-dev-auth-bypass-sqlite-seed-verify]] (dev-auth bypass + direct SQLite seed pattern) — this task added the specific `CachedMessages`/`MailAccounts` INSERT shape needed to seed a message body for iframe/link testing, plus the sidebar-navigation gotcha that pattern didn't yet cover.
- Sibling of the existing `HtmlImageShield` (taak 1469) — same file location (`JengoMail.Api/Services/`), same DI registration pattern (`AddSingleton`), same call site.

## Actionable Takeaways

- When seeding a `CachedMessages` row directly via SQLite for a Playwright test, remember `BodyLoaded` must be `1` (`MailCacheService.TryGetMessageAsync` returns null otherwise) and a matching `SyncStates` row is needed only for the folder/thread LIST endpoints (`TryGetPageAsync`/`TryGetThreadPageAsync`) — the single-message detail endpoint (`/message`) doesn't need it, so stubbing `/folders` and `/threads` via `page.route()` while letting `/message` hit the real DB+shield is the cheapest way to verify a body-rendering fix end-to-end.
- For any sandbox-loosening fix, explicitly assert in review that `allow-scripts`/`allow-same-origin` were NOT added back — that's the one thing that would turn "click a link opens a new tab" into a real XSS risk from sender-controlled HTML.
