---
title: jengo-live-meeting 4861 - sign-in flows driven on a live local instance: invite code lost at sign-in, expired session kills recording silently, allowlist never applies to IAM
source: JengoWork task 4861 (board 6), <github-org>/jengo-live-meeting PR #91 (docs/sign-in-flows.md), 2026-10-04
type: pattern
date_integrated: 2026-10-04
tags: [jengo-live-meeting, auth, sign-in, session-expiry, websocket, reconnect, oidc-stub, playwright, doc-task, task-filing]
relevance_to_jengo: a "write the flows and file the fixes" ticket is only as good as what was actually driven; reading the code alone would have missed the loudest finding and produced one false claim
---

# 4861: what the flows really do (and how to check an auth flow without a provider account)

## Findings worth keeping (all observed on a local instance of origin/develop at cefc8b2)
1. **The invite code (`/#CODE`) survives the server's 302 to login.html (browser keeps the fragment) but dies at sign-in**: the login button links to `api/auth/login` with no return target, the password form ends in `window.location.href = '.'`. `/api/auth/login?returnUrl=%2F%23CODE` already works for IAM (lobby opened), so the fix is client-side plus the two OAuth start routes.
2. **Session expiry mid-meeting is silent data loss.** Cookie = fixed 8 h from sign-in, never renewed; the WebSocket is authenticated only when it opens. After expiry every `api/transcribe` upload is a 401 (status bar "Error: Authentication required"), the home list says "Could not load active meetings.", the lobby says "That meeting is no longer running." and clears the code. If the socket drops, the client reconnects for ever (1, 3, 7, 15 s, then 30 s cap) and **never shows the refusal**: `Niet ingelogd. Herlaad de pagina.` is set and overwritten in the same millisecond by "Connection lost. Reconnecting...".
3. **A domain allowlist can silently not apply to the SSO path.** Documentation said the list governs who may sign in, but one sign-in path (the central identity provider) did not consult it, so some flows (e.g. unverified social login, domain not allowed) only exist when local auth is on. General lesson: for every sign-in path, verify the policy is actually consulted, and make the docs say which path it governs.
4. **Apple "Hide My Email"** returns a verified `@privaterelay.appleid.com` address -> `domain_not_allowed` although the real address is allowed. Checked through `profileFrom` + `oauthRefusal`, not a real Apple round trip.
5. Cancel at Google, or a stale state, renders "Signing in with  did not complete" (blank provider: the bounce carries no `provider`).
6. IAM callback failures are bare Dutch text pages (`IAM fout: ...`, `Ongeldige of verlopen state...`); state lives 5-6 min in memory, so a first-time member who registers at IAM can hit it.
7. A cookie issued by a previous sign-in mode can stay accepted until its own expiry; check this when switching modes.

## Method that worked (reuse for any auth-flow doc/test without provider accounts)
- Stand-in OIDC issuer: ~30-line node http server (`/connect/authorize` 302 back with `code`+`state`, `/connect/token` returns an id_token built from a claims file the harness rewrites between cases). The app needs only `IAM_ISSUER`, `IAM_CLIENT_ID`, `APP_BASE`, `SESSION_SECRET`, `JENGO_DB_PATH`, `JENGO_TRANSCRIPTS_DIR` (scratch dirs, never the repo's). Google: `node --require preload.js server.js` where the preload replaces `global.fetch` for `https://oauth2.googleapis.com/token` (same trick as [[jengo-live-meeting-4657-verified-email-allowlist-pr88-default-b-built-unanswered-abc-needs-input]]).
- Forge a session by setting a known `SESSION_SECRET` and signing `base64url(json).hmac_sha256` yourself; `exp = now+15` gives an expiry you can wait out. Playwright `context.add_cookies` with the URL-encoded value.
- Top-level `let`/function declarations in the app's classic scripts (`ws`, `meetingId`, `myName`, `createMeeting()`, `offerLobby()`) are reachable from `page.evaluate`, so a meeting can be created and its socket dropped (`ws.close()`) without touching the microphone.
- **Polling a status bar misses same-tick flashes.** A 500 ms sampler showed only "Connection lost. Reconnecting..."; a `MutationObserver` on the element (plus a wrapped `WebSocket` constructor counting attempts) showed the refusal text and the 1/3/7/15 s retry schedule. When a UI line looks "never shown", observe mutations before concluding anything.
- `node_modules`: junction to a sibling worktree with the same package-lock hash (`mklink /J`), removed with `cmd /c rmdir` (not `rm -r`) before finishing so the target is untouched.

## Claim hygiene (a near-miss)
The first draft of flow 3 said "after signing in through IAM they are a new person, their old meetings stay on the old row". Reading the IAM callback showed IAM sessions carry **no** `personId` at all (only Google/Apple/local go through `personForProfile`); notes get their author via `upsertPerson` by display name. The sentence was unverified and was replaced (doc and filed task 4877) with what was observed: nothing links the old local identity to the IAM one. Re-read the code path for every sentence that says "becomes/ends up as".

## Task filing on JengoWork (board 6)
- `POST /api/v2/list/6/task` with `{name, description, status}`: backlog accepted, and `status:"needs input"` was accepted on create (used for the decision-gated guest-pass task). Check the response `name` equals what was sent ([[jengowork-task-create-put-concurrent-cross-contamination]]; there is no delete endpoint, [[jengowork-no-delete-endpoint-throwaway-task-verification-3034]]). Content-Type `application/json; charset=utf-8`, ASCII-only text.
- Tasks that point at siblings created later: use placeholder keys (`task T3`), resolve them as IDs become known, then a second pass `PUT description` for the early ones.
- Scan the whole board first (`include_closed=true&page=0..n`, 100 per page; 196 tasks here). Found overlaps worth citing rather than duplicating: tasks 4650, 4654, 4660, 4664, 4860, 4862.
- TODO-session lane flow again: `PUT status=busy` first, post the comment after that, then one PUT with `implementation_confidence` + `review` ([[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]).

## Cross-links
[[jengo-live-meeting-4862-naming-decision-user-visible-surface-wider-than-ticket-file-list-two-messages-only-on-unmerged-pr88]] (the five sentences; sentence 5 is wired by 4874), [[jengo-live-meeting-merge-to-develop-is-a-deploy-4790-review]] (merging fixes here deploys), [[jengo-live-meeting-agent-host-tools-asker-and-past-meeting-tools-4649]].

## Left open
the owner reads the flows and answers the guest question (task 4880, `needs input`). Fix tasks 4872-4879 and 4881 are in backlog, unrefined. 4862 must be built for the sentences to exist in the app; 4860 answers were assumed at their recommendation.
