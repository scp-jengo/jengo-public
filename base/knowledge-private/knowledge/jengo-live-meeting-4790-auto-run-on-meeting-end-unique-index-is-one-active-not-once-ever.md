---
title: Task 4790 - auto-starting the Jengo run at meeting end: the button's unique index means "one active", not "once ever"; plus two traps found on the way
source: JengoWork board 6 task 4790, jengo-live-meeting PR #89, 2026-10-03
type: pattern
date_integrated: 2026-10-03
tags: [jengo-live-meeting, process-with-jengo, 4014, idempotency, unique-index, settings, api-key, ci-visibility]
relevance_to_jengo: turning a manual action into an automatic trigger changes what its duplicate guard has to promise; and a settings toggle in the UI proves nothing about the server
---

# The pattern

`jengo_run` has a unique index allowing one `processing` row per meeting (task 4014). That is the right guard for a button: it
stops a double press. It is NOT "once per meeting": after a run finishes or fails, the index lets the next start through. An
automatic trigger that fires on every end of a meeting needs the stronger promise, because the host's WebSocket `end` message is
not idempotent (a second `end` re-saves the transcript, re-runs the draft extraction, and reaches the trigger again).

Shipped shape (PR #89, `jengoRuns.startOnEnd`): refuse when the meeting has ANY run (`latestJengoRun`), check and insert in the
same tick (nothing awaited between them), keep the unique index as the backstop for concurrent ends. The mutation test that
matters: disable only the any-run check and the "end again after the first run failed" test goes red while the concurrent-ends
test stays green (the index still covers that one) - so the two guards need separate tests.

# Decisions worth reusing

- Run after the draft extraction settles, not beside it: the session reads the proposals and both write the draft store (the
  task 883 race, other direction). Chain `.then()` after the extraction's `.catch()` so it runs on failure too.
- "No API key may start it" read strictly: a meeting ended through the REST end route with an API key is not auto-processed
  (`endMeeting(..., {autoProcess:false})`). No new route. Written as an explicit judgement call in the PR so it is a one-flag flip.
- A server with no Jengo AGI address/key records a Failed run on the report instead of doing nothing: with no button press
  there is nobody to see the 503, so silence would recreate the original complaint.
- A report that is already open must keep looking for a short window (5 min after `endedAt`), or an auto-started run never
  appears without a reload; and it must refresh the result when a run goes idle -> done between two looks.

# Traps found

1. `autoExtractOnEnd` (settings.json + UI toggle "Off means nothing is extracted") is read by NOTHING on the server:
   `endMeeting` always extracts. A toggle existing in `DEFAULT_SETTINGS` and the settings page does not mean the server honours it;
   grep for the key in server code before building on it. Left unchanged (turning it into a real switch would change behaviour).
2. The <ci-account> PAT (vault) opens PRs and marks them ready, but has no checks access: `gh pr checks` (GraphQL
   statusCheckRollup), `check-runs` and `actions/runs` all 403. CI for a <github-org> PR cannot be read from this host with it, so
   state in the PR and the ticket that CI is unconfirmed rather than implying green. (Do not poll: it never changes.)

Related: [[jengo-live-meeting-4790-auto-tasks-after-meeting-gap-is-trigger-and-unset-agi-env-not-jm-key]],
[[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]] (todo->review was blocked here too on board 6:
busy first, then a comment after busy, then score + review in one PUT).
