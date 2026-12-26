# Jengo Live Meeting 4875: sliding session (8 h cookie, renewed while a meeting is open, 24 h ceiling)

PR <github-org>/jengo-live-meeting#96. the owner answered option A ("yes a") on the decision comment; the refined task assumed A.

## Design that carries the weight
- `lib/session.js` is pure and owns the numbers (8 h / renew under 2 h / 24 h) and the one `jm_session` Set-Cookie builder (also the clear-cookie). server.js has no `Max-Age=<n>`, `28800` or `8 * 3600` left; a test greps for that so a second copy cannot creep back. A later cookie-attribute task edits `sessionCookie` only.
- The original sign-in time is stored in the signed payload as `sia`. Renewals copy it, so the ceiling `sia + 24 h` survives any number of renewals. Cookies issued before the change have no `sia`; they were a flat 8 h, so `sia = exp - 8 h`.
- Renewal is CLAMPED (`exp = min(now + 8 h, sia + 24 h)`), not refused near the end: a session at 23 h still gets its last hour. Nothing to extend (new exp <= old exp) returns null.
- Excluded: expired/invalid cookies (verifySession already drops them), payloads with `typ` (MCP bearer tokens use the same HMAC scheme), and any request presenting an API key (`apiKeys.fromRequest`).
- Client: a single `setInterval` in index.html, 10 min, only when `meetingId` is set. login.html never loads it. Verified with Playwright `page.clock` (note: `fast_forward` fires each interval at most once, so count one poll per jump).

## Traps
- `npm ci` in a fresh worktree of this repo fails on `better-sqlite3` (no native build toolchain on this host). Junction the base repo's `node_modules` instead: `New-Item -ItemType Junction -Path <wt>\node_modules -Target <jengo-root>-live-meeting\node_modules`. Do not commit it (ignored).
- `npm run test:unit` on Windows: the file-level red entries (`api-no-store`, `iam-only`, `past-meetings-tenant-isolation`, and here `session-renewal` itself) are the libuv teardown assertion after all sub-tests pass; read the sub-test lines, not the file line.
- Lane path again: todo -> busy -> comment -> review ([[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]).

Related: [[jengo-live-meeting-4861-sign-in-flows-driven-live-invite-code-lost-expired-session-kills-recording-silently]] (the silent recording stop this fixes).
