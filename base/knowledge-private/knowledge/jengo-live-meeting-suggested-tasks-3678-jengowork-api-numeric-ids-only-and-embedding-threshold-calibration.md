---
title: jengo-live-meeting Suggested Tasks (3678) - the JengoWork API only accepts numeric task ids, the list endpoint's real shape, an embedding threshold calibrated on real data, and a fake-OpenAI trap
source: task 3678 (PR <github-org>/jengo-live-meeting#60), 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [jengo-live-meeting, jengowork, api, embeddings, calibration, openai-sdk, testing, active-task]
relevance_to_jengo: any agent or tool that turns a JengoWork task URL into an API call (Active Task linking, comment posting, cross-task links) hits the public-id/numeric-id split; and any feature gated on an embedding-similarity threshold needs a calibration on real data, not a guessed number
---

# What shipped

While a meeting runs, the newest transcript chunks are matched against the OPEN tasks of the
workspace's default JengoWork board and shown as a "Suggested Tasks" block in the AI
Intelligence panel; "Link as Active Task" sends the existing `active_task` ws message.
Matching/merging is pure (`lib/task-suggestions.js`), the network stays in `server.js`, and it
rides the existing live-summary round (no second timer). See the PR body for the design list.

# 1. The JengoWork API only knows NUMERIC task ids (the trap)

A task has two identifiers: the numeric one (`3678`) and the public one in every browser URL
(`.../board/<boardHash>/task/<taskHash>`). The API's own task payload carries `url` = the public
form and `id` = numeric. **`/api/v2/task/:id[/comment]` only matches numeric ids**:

- `GET /api/v2/task/<taskHash>` -> 200 `text/html` (the SPA shell), not JSON. (Same trap as the
  memory "wrong paths silently 200 with SPA HTML".)
- `POST /api/v2/task/zzzzzzzzzz/comment` -> bare 404 with an empty body, while a nonexistent
  NUMERIC id -> 404 `application/problem+json` from the controller. So the route itself does not
  match a non-numeric id.

Consequence for the meeting tool's manual Active Task bar: `parseTaskReference` takes the id
straight out of a pasted browser URL (`/task/([A-Za-z0-9]+)`), so a URL copied from the address bar
links "successfully" but the summary comment can never be posted (filed as JengoWork 4093). The
Suggested Tasks button avoids it by sending the bare-id form `{taskUrl:'3887', system:'jengowork'}`
(documented in docs/active-task-linking.md), with the API's public `url` used only as the click
target. **Rule:** whenever you build an API call from a JengoWork task, use the numeric id from the
API's `id` field, never anything parsed out of a browser URL.

## The list endpoint (`GET /api/v2/list/{boardId}/task`)

- Returns EVERY status (done, obsolete included) despite `include_closed=false` / `archived=false`
  (both ignored); filter client-side. `statuses[]=todo&statuses[]=testing` DOES filter, but needs
  the board's exact custom status names, so a blacklist of terminal ones (`done`, `closed`,
  `obsolete`, `archive`) is the robust choice.
- Pages of 100, `page` is 0-based (board 6: 100 + 44). ~2.4 KB per task with descriptions, so a
  refresh is ~250 KB: cache it (5 min) instead of fetching per round.
- The human-owned-lane rule in the status gate applies to writes only; reads are unrestricted.

# 2. Calibrating the similarity threshold on real data

Task 3678 left the threshold as a "build-time judgment call". Instead of guessing, embedded 88 real
open tasks and ~1,500 real spoken lines from 5 saved meetings (all of it read-only; C:\meeting\transcripts
is on this host) and looked at score distributions plus the top matches by eye:

- The window's best task scored a median 0.41 and 0.50 at p95 (the meetings are about the same
  product as the board, so the floor is high). Genuine mentions landed at 0.52-0.73.
- "Mean of the two best chunks" separated better than a window centroid (centroid compressed
  everything into 0.46-0.60) and than the single best chunk (one keyword sentence lit up the wrong task).
- A broad "hub" task ("Live samenvatting functionaliteit") drifts up on anything near summaries;
  more description text made it worse, so only the first 200 characters are embedded.
- Chosen: enter at 0.55, stay above 0.45, two rounds of grace. About two thirds of what 0.55 admitted
  was genuinely on-topic by eye: state that plainly instead of claiming a proven number.

The lesson generalises: **for any embedding-threshold feature, calibrate on the real corpus and
report precision by eye, keep the constants at the top of the lib, and name the next step (an LLM
re-rank) rather than pretending the number is right.**

# 3. Two testing traps worth remembering

- **A fake OpenAI that returns float arrays makes the SDK decode garbage.** openai v4 requests
  `encoding_format: 'base64'` unless you pass one, and decodes the response itself. A fake
  `/v1/embeddings` must answer base64 Float32 (or honour `encoding_format: 'float'`). The symptom is
  sneaky: nothing errors, every similarity is random, and a test asserting "only one task matches"
  fails with 3 matches. Use `OPENAI_BASE_URL` for the fake (no product-side seam).
- **A burst round at the Nth chunk sees N-1 embedded chunks.** `embedAndStore` embeds
  asynchronously, and the live-summary burst rule fires on the 8th arrival, before that chunk's
  embedding lands. Anything that needs the newest chunk lags one round; a test (or a real-run script)
  that feeds a fixed number of lines must place the lines that should match early enough to be in the
  window when the burst fires, and pause before the last one.

# Connections to Existing Knowledge

- [[jengo-live-meeting-windows-host-test-harness-quirks-and-fake-upstream-preload-3554]] (harness quirks, preload-fake pattern)
- [[jengo-live-meeting-mcp-control-3929-opt-in-key-scope-fake-openai-base-url-and-8dot3-tmpdir-libuv-crash]] (fake OpenAI base URL; this adds the base64 trap)
- [[jengo-live-meeting-semantic-ask-3549-prove-resumable-paid-backfill-with-send-log-and-midflight-kill]] (the other embeddings consumer in this repo)
- memory: jengowork-attachment-download-url-is-api-attachments-id (same "wrong path 200s with SPA HTML" family)

# Actionable Takeaways

- Never derive an API id from a JengoWork browser URL; use the payload's numeric `id`. Probe with a
  read-only GET on the numeric and public form before trusting a route.
- Threshold features: calibrate on real data first; the calibration script is cheap (a few cents of embeddings).
- New lib file in jengo-live-meeting => add it to `deploy_update.py` (the manifest guard test fails otherwise).
