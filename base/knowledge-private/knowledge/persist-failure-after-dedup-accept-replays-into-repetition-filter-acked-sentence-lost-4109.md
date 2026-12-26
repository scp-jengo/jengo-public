---
title: A failed save after the text was accepted replays into the repetition filter and loses an acked sentence (jengo-live-meeting 4109)
source: task 4109 review of PR 122 (<github-org>/jengo-live-meeting), 2026-10-21, own stress probes on the real server
type: discovery
date_integrated: 2026-10-21
tags: [jengo-live-meeting, review, idempotency, windows, fs-rename, dedup-filter, test-flake, mobile-ingest]
relevance_to_jengo: any "ack means the server has it" ingest with an in-process dedup/repetition filter and a persisted result; also explains an intermittent test failure on this Windows host
---

# Persisting a result after the dedup filter accepted it: one failed save loses the sentence for good

## Core claims

1. **Order of side effects decides whether a retry is safe.** In `drainMobileSession` (jengo-live-meeting `server.js`) `transcribeFinalChunk()` first records the text in the in-process repetition filter (`recentTranscripts`, `lastAcceptedTexts`) and only then does the caller persist the result (`saveChunkMeta`, a temp file + rename over `N.json`). If the save throws, the chunk stays `pending` on disk. The next drain transcribes it again, `isDuplicateTranscript` sees the identical text from the first attempt, returns `''`, and the chunk is stored as `done` with empty text. The chunk was acked, is not in `failed`, is not in the transcript, and its audio is deleted at finalize. The only trace is one earlier `drain failed: EPERM` log line.
2. **The save really does fail on Windows under light concurrency.** `fs.rename(tmp, existing)` gives `EPERM` while another handle is open on the target: the phone's `GET /sessions/:id` polling reads every `N.json`, antivirus, backup. Not exotic: the PR's own test file, run next to any other server test file (`node --test test/mobile-ingest.test.js test/new-board-backlog-api.test.js`), failed in 3 of 4 runs with `drain failed: EPERM ... -> 1.json` then `gefilterd (dup)`. Alone it passed, which is why the author's 879/885 runs looked clean.
3. **Fix that worked (prototyped, 6/6 clean parallel runs, deterministic lock repro green):** retry the rename a few times on `EPERM`/`EBUSY`/`EACCES` with a 25-400 ms backoff (graceful-fs style), and when the save still fails keep the transcription result in memory (`entry.unsaved` map) and persist that on the next pass instead of transcribing again.

## Deterministic repro without waiting for the race

Hold the receipt open with no sharing from a second process while a slow chunk is being transcribed:
`powershell -NoProfile -Command "$fs=[System.IO.File]::Open('<chunks>/0.json','Open','Read','None'); Start-Sleep -Seconds 6; $fs.Close()"`.
Node itself cannot do this (libuv always opens with share-delete). A fake OpenAI whose response for one sentence is delayed (`slowOnce`) gives the window.

## Traps met while testing this

- The repetition filter drops lines with more than 85% word overlap. Probe sentences like "Round 3 sentence number 2 about topic abc" look like a lost-chunk bug but are the filter working. Use sentences made of unique random tokens.
- `npm ci` fails on this host for `better-sqlite3` 13 (no Visual Studio, node-gyp rebuild fallback). The package ships prebuilds: `npm ci --ignore-scripts` works and the module loads.
- A `node_modules` junction to another checkout is not safe: the base repo's `node_modules` was stale (no `ask-sdk-core`), so every server-spawning test died with "server did not start" and no hint. Remove a junction with `cmd /c rmdir`, never `rm -rf`.
- The Bash tool heredoc halves backslashes, so a Python patch script containing `\n` inside a JS string broke the test file with a literal newline. Use the Edit tool for such edits.
- The implementer's interactive session rebased and force-pushed the branch (3 commits, same committer timestamp) while the review was running. Re-fetch before posting, compare PR-only hunks (`git diff <develop> <tip> -- server.js`, sorted `+`/`-` lines) to prove a force-push is only a rebase, and re-run the exact tip.

## Implications for Jengo

- When reviewing an idempotent ingest, ask for each side effect: "what if the step after this one throws, and the whole thing is retried in the same process?" In-memory dedup state outlives a failed persist; the retry then looks like a duplicate of itself.
- "879/885 pass" is not evidence on a Windows host when the tests spawn servers and write files: run the file next to another test file (parallel load) a few times before trusting it.
- Review-then-prototype: validating the suggested fix locally (patch, rerun the repro, rerun the flaky runs, then `git checkout` it away) turns a request into something the implementer can apply in minutes.

## Connections

- Same PR, other reviewers' blocking item: `room.ended = true` is set before `saveTranscript`, so a retried finalize skips `endMeeting` and drops the audio (a second instance of "state advanced before the durable write").
- `knowledge/review-idempotency-gate-tied-to-record-not-action-success-474.md` (a dedup gate keyed to the record, not to the action's success) is the same family.

## Actionable takeaways

1. Write the durable result first, then mark anything as "seen" in memory; or make the in-memory mark conditional on a successful save.
2. Any rename-over on Windows needs a short retry on EPERM/EBUSY/EACCES.
3. Include a parallel-load run in the verification of server-spawning tests on this host.
