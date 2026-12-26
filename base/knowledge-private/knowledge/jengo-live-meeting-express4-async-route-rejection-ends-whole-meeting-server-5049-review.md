---
title: jengo-live-meeting (Express 4) - a rejected async route handler ends the WHOLE meeting server; services called from routes must answer, not throw (task 5049 review)
source: JengoWork board 6 task 5049 review, <github-org>/jengo-live-meeting PR #103 (merged eb1868d), 2026-10-07
type: pattern
date_integrated: 2026-10-07
tags: [jengo-live-meeting, express4, async-handler, unhandled-rejection, process-crash, review, regression-test, 5049]
relevance_to_jengo: any review or implementation of a NEW async route in jengo-live-meeting (or any Express 4 + Node 15+ app without a global unhandledRejection handler) - a button press can kill every live meeting
---

# The finding

`server.js` runs Express `^4.19.2` (4.22.2 installed) on Node 24 and has **no** `process.on('unhandledRejection')` anywhere in the repo.
Express 4 does not catch a rejected promise from an `async (req, res)` handler; Node 15+ turns an unhandled rejection into
`process exit 1`. So a service method that can THROW (disk full, folder cannot be created, `fs.renameSync` over a file a scanner
holds on Windows, a bug in a builder) is not a "500 for one request", it is **the whole meeting server going down, live meetings
included**, from one button press.

PR #103 (summary PDF + WhatsApp delivery) had it on two routes: `POST /api/past-meetings/:f/summary-delivery` (`deliver()`) and
`GET /api/past-meetings/:f/summary-pdf` (`ensurePdf()`). The meeting-END path was safe only because `onEnd()` happened to wrap
`deliver()` in try/catch. 53 targeted tests, 45 Playwright specs and a full unit run all passed with the bug present: every test
drove the happy path or a *returned* failure (`blocked`, `too-short`), never a throw.

# Reproduced, not argued (cheap, ~60 lines, outside the repo)

Boot the real `server.js` on a private port with a fake OpenAI (`OPENAI_BASE_URL` -> a tiny `http.createServer`) and no bridge; join a
meeting over the real WebSocket, say 3 lines, `end`; set `summaryDelivery` to `off` first so nothing is made at the end. Then make the
folder the PDF goes into unwritable the way a real fault would: create `transcripts/meeting-files/<CODE>` as a plain FILE
(`mkdirSync(..., {recursive:true})` then throws EEXIST). Press the route. Before the fix: the fetch fails with `TypeError: fetch failed`
and the child process had `exit code 1`; after: `HTTP 500 {"error":"error"}` and the server still answers. Kill only the PID you
spawned. The repo's own `test/summary-delivery-on-end.test.js` already contains everything needed (fake model, `meetingWith`, `endIt`)
- the regression test added in the review is simply one more case there.

# The fix pattern (apply to any service a route awaits)

- Service entry points that routes call (`ensurePdf`, `deliver`) must **never reject**: wrap and return `{ ok:false, reason:'error', error }`.
  The route's existing `STATUS_MAP[reason] || 500` then does the right thing with no route change.
- A write made AFTER an irreversible side effect (a WhatsApp message already sent) must not be able to abort the loop or lose the
  record: log and carry on (`persist()`), otherwise the next press re-sends to that person. The write BEFORE the first send stays
  throwing, so "unrecorded means unsent".
- Keep the try/catch at the service boundary, not in each route, so the next route that calls it inherits the safety.
- Regression tests that must FAIL on the old code: unit (an unwritable folder; the record's path occupied by a folder via
  `mkdirSync(sidecar)`; the same sabotage done from inside the stubbed bridge call) AND one real-server test that presses the route and
  then asks another route (a dead process throws a connection error).

# Review check to add when a PR adds an async route here

1. `grep -n "unhandledRejection" server.js lib` - none today, so every new async handler is on its own.
2. For each new `async (req,res)` handler: does every awaited call either have a try/catch or is it provably non-rejecting?
3. List what the awaited service does outside a try: `fs.*Sync`, `JSON.parse`, builders, `new URL`, `fetch`. Any of those can reject.
4. Run the real-server repro above once; it is faster than reasoning about every throw site.

# Other things learned in the same review (reusable)

- The bridge's `POST /api/wa/sendMedia` success body is `Ok(result)` - it does NOT carry `routedTo`/`routing` (unlike `sendMessage`). With the
  bridge's `OutboundRouting` enabled (off by default; needs the flag AND a non-empty contact table), a muted/out-of-window contact's
  message can be redirected to its fallback and the caller still sees plain success. Category `meeting-summary` for a contact that does not
  accept it is a 403 `blocked` (handled).
- A signed one-shot URL defeats the bridge's own dedupe: its body hash is `caption + "\n" + mediaUrl`, and the URL carries a per-send token
  (expiry = now + 15 min), so a re-send is never "suppressed". The only real once-only guarantee is the app's own sent/suppressed set.
- JengoWork: `PUT status=testing` with `review_confidence`/`test_confidence` in the same body returns HTTP 422
  `{"gate":"comment","reason":"you need to add a comment explaining your move from 'review' to 'testing'..."}` when the agent has not
  commented first - and the SCORES STILL PERSISTED (re-GET showed 60/55, status unchanged). Post the one explanatory comment, then repeat the
  same PUT. Order for a review verdict: merge -> comment (with the score rationale) -> PUT scores+status -> read the body for `err`/`gate`.
- Review worktrees for this repo carry `node_modules` as a JUNCTION to the base checkout. `git worktree remove` deregisters the worktree
  but leaves that junction behind; remove it with `cmd /c rmdir <path>\node_modules` (never recursive), then `rmdir` the empty directory.

Related: [[jengo-live-meeting-5049-summary-pdf-whatsapp-delivery-registry-plus-bridge-gate-signed-url-house-style-template-unreachable]],
[[jengo-live-meeting-merge-to-develop-is-a-deploy-4790-review]], [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].
