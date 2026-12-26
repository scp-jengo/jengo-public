---
title: Coach OS 3909 - "Genereer suggesties" now saves the chat-vragen doc (dual-config conflict becomes the default) + a stub-LLM end-to-end recipe for this repo
source: JengoWork task 3909 (Coach OS board 8), <github-org>/coachingplatform PR #93
type: pattern
date_integrated: 2026-09-24
tags: [coachingplatform, chat-suggesties, kennisbank, dual-config-conflict, e2e-verification, stub-llm, playwright]
relevance_to_jengo: the next Coach OS task that touches an LLM endpoint can reuse the verification recipe as-is, and the chat-suggestion feature now has one endpoint that owns generate + save
---

# Coach OS 3909: generate + save chat starter questions, and how to verify an LLM feature locally

## Core Claims

1. **The ticket premise was stale.** 3909 said "an endpoint exists but nothing in the UI calls it". PR #76
   (merged 2026-09-19, 3 days before refinement) had already added `genereerChatSuggesties` in `api.ts` and a
   button in the Chat-suggesties section. Found only because the first call was
   `git grep "genereer-suggesties" origin/develop -- frontend/src` plus `gh pr list --state all --search suggesties`.
   The real gaps were narrower: the button ignored the persona text in the textarea (the endpoint read the
   *saved* persona), wrote only unsaved UI-text inputs, and never wrote the `chat-vragen` doc.
2. **One endpoint now owns generate + save.** `POST /api/instellingen/genereer-suggesties` takes an optional
   `Persona` (request wins over saved), and `InstellingenEndpoints.BewaarChatVragen` does find-or-create on the
   doc. Design points that are not obvious from the ticket:
   - Find with the **same rule as the `/api/branding/{slug}` read path** (`Titel.ToLower().StartsWith("chat-vragen")`,
     lowest Id). The "profiel"/"Intake-gesprek" precedents look up by `Bron`, and an exact-title lookup would
     create a second doc the read path never picks up.
   - Preserve an existing `disclaimer:` line: the read path treats it as a branding override.
   - New doc: `Bron="chat-vragen"` and all three `Gebruik*` AI-context flags off (config, not knowledge).
   - Fewer than 3 usable lines: return `klaar:false` and save nothing, so a truncated LLM answer cannot overwrite
     three good questions. Lines must be 3..119 chars, the same window the read path filters on.
3. **The dual-config conflict from [[coachingplatform-chat-suggesties-kennisbank-override-3749]] is now the
   default path, not an edge case.** The doc always wins over the UI-text inputs in `/api/branding`, and the
   generate button now always creates the doc. Tracked as 4102, which is a near-duplicate of the parked 3754.

## Verification recipe (LLM-backed Coach OS features, no real key needed)

`LlmService` hardcodes `https://api.openai.com/...`, so a real key is the only official way to exercise it. Instead:

1. Copy `backend/Coach.Api` (minus bin/obj) to a scratch dir and `sed` `https://api.openai.com` to a local stub URL.
   Never edit the worktree's `LlmService.cs`.
2. Build the SPA into the scratch `wwwroot` with the root base path. From **PowerShell**, not Git Bash (MSYS
   mangles `/`): `$env:YYS_BASE='/'; npx vite build --outDir <scratch>\wwwroot --emptyOutDir`. The worktree's own
   committed `wwwroot` stays untouched.
3. Isolated data root: env `Kennisbank__Pad=<dir>/kennisbank/publiek` (data root = two levels up), plus
   `Llm__ApiKey=anything`. Default tenant `manon`, with a seeded demo coach login. The tenants seed themselves;
   tracked tenant data in the base repo is never touched.
4. Python stub for the OpenAI chat-completions shape (`choices[0].message.content` + `usage`). It **must decode
   `Transfer-Encoding: chunked`** - .NET `JsonContent` sends no Content-Length, and a `Content-Length` reader
   silently gets `{}` (see [[dotnet-httpclient-chunked-stub-and-playwright-overlay-click-1039]]). Symptom here:
   the stub answered with its fallback marker and the persona assertion looked like an app bug.
   Echo a `MARKER-xxx` token from the prompt into the answer to prove which persona text reached the LLM.
5. Playwright: skip the login form, `add_init_script` `localStorage['yys-token']` + `['yys-rol']='coach'`, then click
   the `Instellingen` **link** (tabs are `<a>`, not buttons). Log every `response.status >= 400`.
6. **Loading-state assertions:** do not delay with a sync-API `page.route` handler that calls `time.sleep` - it
   blocks Playwright's own event loop and the button has already reverted when the script looks. Delay in the
   stub instead (`MARKER-Slow` -> `sleep(2.5)`), then assert `Bezig...` + `disabled`.
7. Error case: stop only the stub PID; the endpoint returns `klaar:false` + `LlmService.GeenLlm` and the doc must be
   unchanged.
8. Ports: 5310 was already held by another session's app (bind failure looked like a 404 from `/api/status`). Pick a
   free port, check `Get-NetTCPConnection -LocalPort` first, and clean up by recorded PID plus the listener PID
   (`dotnet run` leaves the child `Coach.Api` process behind), never by image name.

## Connections

- [[coachingplatform-chat-suggesties-kennisbank-override-3749]] - the original conflict, PR #71.
- [[coachingplatform-local-verification-basename-and-api-prefix-407]] - alternative for the basename problem
  (Playwright route rewrite); the scratch `YYS_BASE=/` build above avoids it entirely.
- [[dotnet-httpclient-chunked-stub-and-playwright-overlay-click-1039]] - the chunked-body gotcha, re-hit here.

## Actionable Takeaways

- Before implementing a refined ticket that says "X exists but nothing calls it", grep the endpoint path in the
  frontend on the base branch first (one command), and search merged PRs by topic word.
- Before filing a follow-up for a coachingplatform config conflict, search board 8 for the existing one
  (3754 already existed; the 4102 duplicate was cross-linked instead of deleted).
- Open items: PR #93 in review; 4102 vs 3754 to be merged by a human.


## Update 2026-10-10 (task 5220): running the REAL app against a scratch data dir - four traps this recipe did not mention

Used for the coach-reply-in-anonymous-chat work (two Playwright browser contexts, visitor widget + coach dashboard, plus a 27-check urllib API script). What was new:

1. **`ASPNETCORE_WEBROOT` and `--webroot <dir>` are both ignored** by `Coach.Api` (it kept serving the tracked `backend/Coach.Api/wwwroot`, whose `index.html` points at
   `/coaching/assets/...` and 404s on a root-hosted server). What works: `dotnet publish Coach.Api -c Debug -o <scratch>/publish`, delete `<scratch>/publish/wwwroot`, copy the
   `YYS_BASE='/'` build output there, then `cd <scratch>/publish; dotnet Coach.Api.dll`. The tracked bundles stay untouched.
2. **The host has `OPENAI_API_KEY` in its environment**, so a scratch server would call the real LLM with test content. Remove it from the child's environment
   (`Remove-Item Env:OPENAI_API_KEY` before `Start-Process`); `/api/status` then shows `llmGekoppeld:false` and chats answer with the deterministic `LlmService.GeenLlm` text,
   which is enough to prove "the AI answered / did not answer" (count `rol: "ai"` messages) without any stub.
3. **Do not reuse a data dir across different content roots/runs** (`Kennisbank__Pad` parent holds `tenants/`, `dp-keys/`, `admin.db*`): a DB seeded under one DataProtection key ring
   gives `CryptographicException: The payload was invalid` -> 500 on `/api/deelnemers` (the /beheer landing) under another - see [[coachingplatform-sqlite-dp-keys-mismatch-false-decrypt-error]].
   Between runs delete `tenants/`, `dp-keys/` and `admin.db*`. A first request after a cold start can also take >15 s (seed + backfill); use 30 s timeouts for the first coach page.
4. **Start a second time on the same data dir on purpose** - that is what exposed the NOT NULL backfill crash ([[coachingplatform-selfheal-alter-table-ordering-vs-backfill-insert-1003]], update 2026-10-10).
   The seeded default tenant `manon` (a seeded demo coach and demo participant) has legacy Berichten from boot one, so any schema change that touches
   the legacy backfill shows up on boot two.

Playwright specifics that worked: `.yys-chat-invoer input` for the widget, coach login via `form input` nth(0)/nth(1), then `get_by_text('Alle chats', exact=True)`; assert disappearance with
`wait_for_selector(..., state='detached')` rather than counting right after the AI bubble appears (the SSE `done` event that clears state arrives after the first delta - counting immediately is a test race, not an app bug).
Stop the scratch server by the PID you recorded (`Stop-Process -Id`), never by image name.
