---
title: JengoMail has zero i18n infrastructure — every UI string is a hardcoded Dutch literal
task: 3232 (JengoMail, "multilingual UI, switch between Dutch and English")
date: 2026-09-11
---

## Finding
As of `origin/develop`, `frontend/package.json`'s only dependencies are `react` and
`react-dom` — no `react-i18next`, `react-intl`, or any translation library. Every UI
string across ~20 components (`App.tsx`, all of `views/*.tsx`, `ContactPanel.tsx`,
`DayStrip.tsx`, `EditAccountModal.tsx`, `MessageView.tsx`, `SendQueueBanner.tsx`, and
others) is a hardcoded Dutch literal embedded directly in JSX, including date/time
formatting: `toLocaleDateString('nl-NL')` / `toLocaleString('nl-NL', ...)` calls appear
in at least 8 files. There is no `locales/`, `i18n/`, or translation-key directory
anywhere in the repo. A future ticket asking to translate/localize any single JengoMail
view should assume it's starting from zero shared infrastructure, not extending an
existing (even partial) mechanism.

## Reuse of an existing pattern
Refining task 3232 (a Dutch/English language switcher) needed a place to persist a
per-user language preference. Rather than inventing new storage, it reused the
already-established convention from [[jengomail-3226-per-user-scoping-invalidates-global-preference-design]]:
the generic `Setting` key/value table (`JengoMail.Api/Models/Entities.cs`, just `Key`/
`Value`/`UpdatedAt`, no `OwnerEmail` column of its own) keyed by a composite string
(`Language:{ownerEmail}`), with the owner resolved server-side via
`CurrentUser.Email(ClaimsPrincipal)` (`JengoMail.Api/Auth/CurrentUser.cs`). This is now
confirmed twice on two unrelated preference types (sidebar open/closed state in 3226,
language choice in 3232) — treat it as the settled convention for any new per-user
JengoMail preference, not a one-off recommendation.

## Actionable takeaway
Before speccing any JengoMail i18n/translation ticket: don't assume partial i18n
coverage exists anywhere — grep for `toLocaleString`/`toLocaleDateString` and hardcoded
Dutch strings directly, the count will be large (~20 files) and effort should be
estimated accordingly (this ticket was scored Effort 13). For ANY new per-user
preference/state on this repo, default to the `Setting` table + `Language:`-style
prefixed key + `CurrentUser.Email()` pattern rather than proposing a new table/column.

## Connections
- [[jengomail-3226-per-user-scoping-invalidates-global-preference-design]] — origin of
  the per-user `Setting`-table convention this reuses.
- [[jengomail-ownership-column-migration-sibling-merge-gaps-3215]] — the underlying
  per-user-scoping migration (`OwnerEmail`) both preference tickets build on.
