---
title: Verifying crash-durability of a periodic in-memory-to-disk autosave
source: task 605 (jengo-live-meeting, <github-org>), 2026-08-25
type: pattern
date_integrated: 2026-08-25
tags: [testing, verification-gate, node, playwright, orchestration]
relevance_to_jengo: recurring task shape — "make X survive a crash/restart" — needs a
  verification method distinct from ordinary functional testing, and the VERIFICATION
  GATE demands real evidence, not "should work" reasoning.
---

# Verifying crash-durability of a periodic in-memory-to-disk autosave

## Core Claims

1. A "don't lose in-memory state on crash" fix (periodic autosave, checkpoint, WAL, etc.)
   cannot be verified by exercising the normal code path — the whole point is what happens
   when the *normal* shutdown/save path never runs.
2. The correct automated test proves the NEGATIVE: send data, deliberately never trigger
   the clean-shutdown/save message, and assert the data landed on disk anyway.
3. The correct manual/extra-confidence test goes one step further than the automated one:
   actually `kill -9` a real, standalone instance of the server process (not the
   test-runner-managed one) and re-read the file afterward. `kill -9` is a stronger claim
   than "closed the WebSocket" — it proves nothing in the write path depended on graceful
   JS shutdown hooks (`process.on('exit')`, `SIGTERM` handlers) that a real crash wouldn't run.

## Mechanism

- Make the autosave interval configurable via an env var
  (`TRANSCRIPT_AUTOSAVE_INTERVAL_MS` in this case), defaulting to a real production value
  (20s) but overridable to something short (1s) in the test runner's own server-launch
  config (Playwright's `webServer.env`, in this repo's case). Tests that would otherwise
  need to sleep out a 20s interval instead resolve in ~1-2s.
- Automated test shape: connect, send a few real chunks over the actual protocol (WS
  messages, not a direct file write), **never send the clean-end message**, then
  `expect(...).toPass({ timeout })` — poll the read-back endpoint/file until the periodic
  write lands. Finish with an abrupt `context.close()` (browser closing without ending the
  session) so nothing in the test itself performs a clean shutdown either.
- Extra-confidence manual step, cheap to run in an orchestration session and worth doing
  whenever the task's own "How to test" section explicitly asks for it: spin up a *second*,
  independent instance of the real server on a scratch port (not the one the automated
  suite's test-runner manages), drive it with a minimal raw `ws` client script, wait for one
  autosave tick, then `kill -9 <pid>` (not `SIGTERM`, not a graceful stop) and re-`cat` the
  output file. Clean up the scratch meeting/file and temp scripts afterward so the manual
  probe leaves no trace in the repo's tracked `transcripts/` directory.

## Implications for Jengo

- This is the concrete instantiation of the VERIFICATION GATE for the "must survive a
  crash" task shape specifically — a build+test pass alone proves the code compiles and the
  happy path works, neither of which is what a crash-durability DoD item is actually
  asking about. Don't accept "the interval is set up correctly, therefore it will survive a
  crash" as self-evident; prove the write actually already happened *before* the kill, not
  merely that a timer exists.
- Reusable beyond this one repo: any task shaped like "checkpoint before commit",
  "persist working state periodically", "don't lose the draft on browser close" gets the
  same two-tier verification (poll-until-written automated test + real `kill -9` manual
  pass) rather than inventing a bespoke check each time.

## Connections to Existing Knowledge

- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — this session's
  Playwright run used the repo's own already-configured suite rather than a transient
  install, since jengo-live-meeting already has `@playwright/test` wired up; the transient-
  install pattern there is the fallback for repos that don't.
- `github-multi-account-workflow.md` — this same session hit (for the third confirmed time,
  same day, same repo, following directly from sibling task 604's session earlier that day)
  the stale-<github-org>-keyring-token gap; resolved via the same embedded-PAT-in-a-sibling-
  worktree technique already documented there. Not re-documented here — see that file's
  "Third confirmed occurrence" section.

## Actionable Takeaways

- When a task's own "How to test" section already specifies "kill the process without a
  clean end" — as task 605's did — treat that literally: don't substitute an
  abrupt-WebSocket-close-only test for it. Do both: the automated poll-until-written test
  AND, when feasible in an orchestration session (no interactive user needed, no shared
  resource at risk), an actual standalone `kill -9` pass for the ClickUp comment's stated
  evidence.
