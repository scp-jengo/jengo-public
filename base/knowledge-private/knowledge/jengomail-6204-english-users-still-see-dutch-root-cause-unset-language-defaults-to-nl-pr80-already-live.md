---
title: JengoMail 6204 - "still things in Dutch" for English users is mostly a first-run default (unset language = nl), not missing translations; PR #80 was already live
source: JengoWork task 6204 (board 37 Jengo Mail), BACKLOG refinement dispatch, 2026-10-21, from live meeting N3KMX1 (a team member onboarding)
type: pattern
date_integrated: 2026-10-21
tags: [jengomail, i18n, default-language, refinement, deploy-state]
relevance_to_jengo: any "X still shows the wrong language" ticket - check what a user with NO saved preference gets before inventorying strings
---

# "Still things in Dutch" - look at the default before the dictionary

## Core claim
JengoMail already had nl/en dictionaries (`frontend/src/i18n/`), a server-side language preference
(`SettingsController`, key `Language:{ownerEmail}`) and, since PR #80 (2026-10-13), translated the
last hard-coded UI strings, server status texts (`serverText.ts`) and made the AI answer in English
when the saved setting is `en`. Live `/api/version` returned 4fa65e3 = develop head, so all of that
was deployed when a team member still saw Dutch on 2026-10-21.

The cause that explains it: a user who never touched the language menu has no stored row, and BOTH
layers answer `nl` for that case - `LanguageProvider` starts `useState('nl')` and
`GetLanguage` returns `"nl"` when unset. The browser language is never read, and the client cannot
tell "never chose" from "chose nl". The AI instruction (`BuildLanguageMessageAsync`) only fires for
a stored `en`, and the Dutch system prompt makes an English question come back in Dutch.

## What else was left (inventory method that worked)
- A word-list scan of string literals/JSX text on `origin/develop` (comments stripped) found only
  `ApiKeysView.tsx:42-44` and the `Sync-fout` tooltip in `MailView.tsx`. Dutch comments are noise.
- The bigger surface is backend: ~75 Dutch `{ error }` texts in controllers that `api.ts handle()`
  shows verbatim. Stored/AI-facing Dutch server text was deliberately left alone in PR #80, so the
  fix pattern is an additive error `code` + frontend mapping, not rewriting the backend strings.
- Folder names (`Postvak IN`, `Verzonden`) render raw from the mail provider (`folder-label`).

## How to apply
1. For a language ticket, first ask: what does a brand-new user with no preference get, on both client and server?
2. Check the deployed commit (`/api/version`) against develop before assuming a merged fix is what the reporter saw.
3. Scan with a script written via the Write tool: a quoted bash heredoc halves backslashes and silently
   breaks the regexes (my first scan reported only 1 of 3 known hits).
4. Specify the unset-vs-chosen distinction explicitly (server must be able to say "not set").

Related: [[jengomail-6205-help-page-public-static-files-and-mail-host-trap-spoken-host-is-not-the-mailbox-host]]
(same meeting), [[jengo-calendar-5684-i18n-en-default-typed-keys-ast-scan-playwright-kit]] (EN-default kit,
AST scan for hard-coded text).
