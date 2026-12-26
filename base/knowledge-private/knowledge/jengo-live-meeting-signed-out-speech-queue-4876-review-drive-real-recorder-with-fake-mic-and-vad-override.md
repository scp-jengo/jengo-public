---
title: jengo-live-meeting signed-out speech queue (4876) review - the PR's spec never runs the real recorder; drive it with Chromium's fake mic plus a VAD override
source: task 4876 (review of PR <github-org>/jengo-live-meeting#99), 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [jengo-live-meeting, playwright, mediarecorder, vad, fake-device, signed-out, review, windows, libuv]
relevance_to_jengo: any change to recorder.onstop / startRecording in public/index.html is invisible to the existing specs; this is the cheap way to exercise it before approving
---

# The gap

PR #99 keeps final audio chunks that were refused with the signed-out 401 and replays them
in order after sign-in. Its own spec (`tests/signed-out-speech.spec.js`) calls
`queueChunk()` and `noteSignedOut()` directly, so the real branch that decides "queue instead
of upload" (`keep()` inside `recorder.onstop`, plus the `sessionEnded || pendingChunks.length
|| flushingPending` guard) is never executed. The PR said so ("real microphone not
exercised"). The code was right, but a reviewer should not have to take that on trust.

# How to drive the REAL path (throwaway spec, not committed)

- `playwright.config.js` already launches Chromium with `--use-fake-device-for-media-stream
  --use-fake-ui-for-media-stream`, so `getUserMedia` works and `MediaRecorder` produces real
  webm data.
- The VAD reads `AnalyserNode.getByteFrequencyData` (mic only). The fake mic's beeps are not a
  reliable trigger, so override it in `page.addInitScript`: fill the array with a high value for
  2.5 s of every 4 s (`Date.now() % 4000 < 2500`), else 0. That gives a chunk every ~4 s via
  the natural-pause path (hadSpeech + 700 ms silence), each big enough for the 4000-byte floor.
- Spawn a private server (same env as `session-ended.spec.js`: IAM on, forged `jm_session`
  cookie with an `exp` ~10 s ahead), join a real meeting, call `startRecording()`, answer
  `**/api/transcribe` with `page.route` (401 `{error, iam:true}` once the cookie has expired,
  else `{text:'spoken <chunkId>'}`), and keep an observer WebSocket to see the room's
  final transcript lines.
- Expected and observed on #99: exactly 1 refused upload (the one that discovers the sign-out),
  0 uploads in the next 9 s while signed out, then after `context.addCookies(fresh)` the banner
  goes, the queued chunks AND chunks spoken during the flush arrive in speaking order, once each.

# Traps hit while building the probe

- **8.3 temp path:** `os.tmpdir()` here is `C:\Users\<user>~1.WIN\...`; a spawned server that
  fs.watch-es a folder under it dies with `Assertion failed: !_wcsnicmp(filename, dir, dirlen),
  src\win\fs-event.c` (see the 3929 note). In the probe it looked like "banner never hides after
  sign-in" (the recheck fetch just fails) and `page.evaluate(fetch)` threw `Failed to fetch`.
  Fix: `fs.realpathSync.native(fs.mkdtempSync(...))`. Send the child's stdout/stderr to a file
  (not `stdio:'ignore'`) so the assertion is visible.
- **Own assertion bug:** the observer also sees lines spoken BEFORE the cookie expired; compare
  from `indexOf(firstQueuedChunk)`, not from index 0.
- **Baseline for unit reds:** `api-no-store`, `iam-only`, `past-meetings-tenant-isolation` fail on
  a clean `origin/develop` too (libuv teardown assertion at process exit, one failing "test" per
  file, sub-tests pass). Verify with a detached develop worktree plus an `mklink /J node_modules`
  junction instead of arguing from the diff; `test/e2e-isolation` also trips when a shared
  `transcripts` library holds another session's `draft-race-*.md`.

# Review facts worth keeping

- PR #99's base is `develop` but it contains PR #98's commits (it is built on #98's branch).
  Merging #99 alone also merges #98. Both are held for the owner's go because merging to develop
  deploys (see `jengo-live-meeting-merge-to-develop-is-a-deploy-4790-review.md`).
- The task's Done-when asks to "draft the line and ask the owner" for the lost-speech notice and to
  decide replay-time vs original-time stamps. No human reply existed, so the verdict was "code
  approved, not merged, feedback" (same shape as 4874/4878). The server stamps `ts = Date.now()`
  in the `transcript` ws handler, so a client-supplied time would be a trust hole.
- JengoWork: moving review -> feedback first answered HTTP 200 with
  `{"gate":"comment","missing":["comment"]}` (no `err` key). Post the verdict comment, then
  repeat the status PUT once (see `jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md`).
