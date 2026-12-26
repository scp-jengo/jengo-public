---
title: jengo-live-meeting 3712 - AI notes in the meeting's spoken language (per-chunk Whisper labels must be persisted, extraction reads the saved file)
source: JengoWork task 3712, <github-org>/jengo-live-meeting PR #55
type: pattern
date_integrated: 2026-09-24
tags: [jengo-live-meeting, whisper, language, prompts, front-matter, extraction, windows-testing]
relevance_to_jengo: any "make the AI output follow X about the meeting" task hits the same shape - the data exists in the live room but the consumer reads a saved file
---

# The bug was two hops away from where the task text pointed

The task said "keep Whisper's language on the chunk (embedAndStore/formatChunks), derive a meeting
language, pass it to generateDraftItems/summarizeDecisions". On current `develop` the transcript entry
(`room.transcript`) already carried `language` (the browser echoes `/api/transcribe`'s `language` over the
websocket). The real discard point was **`saveTranscript()`**: the end-of-meeting extraction, and every
re-run from the library, reads the saved `.md` via `stripTranscriptMarkdown`, which has no per-line
language. Fixing only the chunk store would have left `generateDraftItems` blind.

**Rule:** before wiring a value into a prompt, trace which *object* the prompt-builder actually reads.
Here that is the markdown file, so the value has to live in the file. A `languages: {"en":4,"nl":1}`
front-matter tally is enough - the vote only needs counts, not per-line labels - and it is
backwards-compatible (absent = Dutch, `frontMatter.patch` keeps unknown keys, the backfill ignores them).

# Gotchas found on the way

- `readMeetingMeta()` reads only the first 2048 bytes. A meeting with many attendees can overrun that, so
  the language reader parses the front matter of the whole file `runDraftExtraction` already has in memory.
- The label ends up inside a model prompt and travels through the browser. Validate to an ISO-shaped code
  (`^[a-z]{2,3}$` after stripping a region, or a known language name) and prefer the server's own record
  (`rememberChunkLanguage` in `/api/transcribe`, keyed by the accepted text) over the browser's echo.
- The two prompts do NOT misbehave the same way. `generateDraftItems` (Dutch system prompt + Dutch JSON
  schema with Dutch examples) answers in Dutch for an English transcript - the reported bug. The free-text
  `summarizeDecisions` prompt mirrors the transcript language on its own, so a live probe of "old behaviour"
  there proves nothing; a control run must use the JSON-extraction path.
- Keep the Dutch request byte-identical (directive is empty for `nl`) - that is the cheap, checkable
  "no regression" guarantee, and it keeps the existing dedup/temperature-0 wording stable.
- Canned fallback sentences ("no decisions found", "summary failed") are per-language strings; write out
  the languages you can vouch for and fall back to English for the rest, instead of pretending.

# Verifying on this Windows host

- `node --test` runs files in parallel over one shared `./transcripts`; `test/e2e-isolation.test.js`
  ("real transcripts directory holds no test meetings") can flake when `draft-race-*` fixtures from another
  test file exist at that moment. Re-run it alone before believing it.
- `playwright.config.js` `rmSync`s `%TEMP%\jengo-e2e` on every config load (runner AND each worker) and
  Windows refuses (EPERM) once the webServer holds `jengo-e2e.db` open, even with a task-private TEMP.
  Do not wipe a shared dir to get past it. Substitute: spawn `node server.js` on a private port with
  `JENGO_TRANSCRIPTS_DIR`/`JENGO_DB_PATH` pointing at a scratch dir, connect a `ws` client to **`/ws`**
  (not the root - that is a 400), `join` with `consent:true`, send `transcript` messages with a
  `language`, send `end`, wait for `ended` then `drafts:ready`, read the saved front matter + drafts store.
  Kill only the child PID you spawned.
- A guarded live test (`JENGO_LIVE_OPENAI=1`) using disjoint stopword lists is a cheap deterministic
  language assertion; keep it out of the default `test:unit` run.

# Related
- [[jengo-live-meeting-extraction-accuracy-3430-timestamps-never-reached-the-model]] - same shape: a value
  the model needs was stripped by `stripTranscriptMarkdown` before it reached the prompt; PR #53 and #55
  both touch `runDraftExtraction`'s generateDraftItems call (two-hunk merge).
- [[jengo-live-meeting-mcp-control-3929-opt-in-key-scope-fake-openai-base-url-and-8dot3-tmpdir-libuv-crash]]

# Update 2026-09-24 (review round, PR #55 merged as 52ec635)

The unit tests stub `openai.chat` and never touch `/api/transcribe`, so they cannot show whether
Whisper's per-chunk label actually survives the task-3605 hysteresis state machine and the browser
echo on its way to the prompt. The repo already ships what proves it: `test/fixtures/audio/*.mp3`
(task 3666) plus the websocket room. Recipe (about two minutes, a dozen OpenAI calls):

1. Spawn `node server.js` with `PORT=<free>`, `JENGO_DB_PATH` + `JENGO_TRANSCRIPTS_DIR` under a
   non-8.3 scratch dir, `IAM_ISSUER=` (empty), the API key from the environment. Keep the PID.
2. `POST /api/meetings` (no session needed with IAM off), then POST each clip as multipart `audio`
   + `meetingId` to `/api/transcribe`; the response `{text, language}` is the server's own commit.
3. Open `ws://<ip-address>:<port>/ws`, send `join {meetingId, name, consent:true}` (first joiner is
   host), then for every accepted clip `transcript {text: text.trim(), isFinal:true, language}` -
   exactly what `public/index.html` line ~2155 does - then `end`, wait for `ended` (filename) and
   `drafts:ready`.
4. Read `<file>.md` front matter (`languages:` line) and `<file>.md.drafts.json`; score the prose
   with the disjoint EN/NL stopword sets from `test/meeting-language.live.test.js`.

Observed: `03-en-switch` + `04-en-deadline` + `09-en-kort-no` -> `(en->en)`, `(en->en, wissel)`,
`(en->en)`; `10-en-kort-okay` ("Okay.") is filtered as a hallucination and never votes; front
matter `languages: {"en":3}`; drafts "Registry Work Planning" with English items. Dutch clips ->
`{"nl":4}` and Dutch items. So the label chain is Whisper -> state machine -> `rememberChunkLanguage`
-> ws -> `saveTranscript` tally -> `runDraftExtraction`, end to end, on real audio.

Also seen: a one-word English answer at the START of a meeting would be labelled with the active
language (`nl`) by the state machine until two or three reliable detections switch it - a meeting
made only of such answers can still read as Dutch. Not a defect of PR #55; noted on the task as a
remaining uncertainty.

Merging develop into the branch conflicted only in `AGENT_PROGRESS.md` and `deploy_update.py`
(both append-only lists: keep both sides). A `;` after a failed conflict-resolution script let a
chained `git commit` land conflict markers in the merge commit once; reset to the PR head and
redo with `&&` only - check `grep -c '<<<<<<<'` on every conflicted file before `git add`.
