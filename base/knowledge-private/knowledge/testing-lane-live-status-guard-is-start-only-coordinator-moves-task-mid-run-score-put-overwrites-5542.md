---
title: Testing-lane live-status guard is start-only - a coordinator can move the task mid-run and a late score PUT overwrites its test_confidence
source: JengoWork task 5542 testing-lane session (agent-b68b01), 2026-10-16
type: pattern
date_integrated: 2026-10-16
tags: [taskmanager, jengowork, testing-lane, live-status-guard, test_confidence, race, jengo-agi, tl-dr]
relevance_to_jengo: A testing dispatch takes 5-10 minutes; the sprint coordinator can advance the same task in that window, and every score/status write after that point lands on a task the lane no longer owns.
---

# What happened

- Testing dispatch started 15:29 (status `testing`, test_confidence 85 left over from a fabricated 14-10 run).
- 15:31 the sprint-8 coordinator posted its review comment, set review_confidence 84 / test_confidence 82
  and moved the task `testing -> acceptance` (the "advance hold cleared" comment confirms it).
- 15:35 my run re-GET'd the status AND did `PUT test_confidence=55` in the SAME command. The GET printed
  `acceptance` but the PUT had already been queued in the same script, so it landed anyway and replaced the
  coordinator's 82. Status was not touched; the monitor did not react (checked 45s later).

# Pattern

The prompt's LIVE-STATUS GUARD ("exit silently if live status is not testing") is only written for the START
of the session. A long verification (build, tests, probes) leaves a window where another actor moves the task.
A guard that is checked in the same shell command as the write cannot protect the write.

# Rule

1. Immediately before ANY write (score PUT, status PUT, comment), do a separate fresh GET and read
   `.status.status` plus the score you are about to replace. Decide on the output, in a new tool call.
2. If the status is no longer `testing`: do not write the score and do not route. Post at most ONE comment
   that says the task moved on, what you verified, and the score you WOULD have set; let the human or the
   stage that now owns the task decide. Never overwrite a score another session wrote after the dispatch began.
3. If a write already landed (as here): state the old and new value and the timing in the evidence comment,
   do not silently "restore" the old value (that is a second unreviewed write), and check once that the
   monitor did not react to the changed score.

# Task 5542 product findings (for the reviewer, not a failure)

- jengo-agi PR #278 (d2305b1) prefixes long orchestrator comments with an extracted `**TL;DR:**` line.
  Fail-open, idempotent, needs-input exempt; 16/16 + 136-test slice pass; clean rebuild 0 warnings.
- The card callout (`HumanViewText.Callout`, 280 chars, flattens markdown to one line) does include the TL;DR,
  but for house-style comments the extract repeats the first sentences, so the card shows the same text twice.
  The real value depends on dispatched agents writing a real TL;DR (prompt rule, not deployed, unverified).
- Nothing keys on how a comment starts: `[AUTO-BLOCKED]`/`[WATCHDOG]` are detected by "contains anywhere" in the
  agent prompts; TaskManager only matches `**What I need from you:**` (exempt from the prefix).
- Deployed `C:\deployed\jengo-agi\JengoAGI.dll` (13:19) predates the merge (15:26): no summarizer type in it.
  A positive-control string search on a fresh build is what makes that negative meaningful.

# Reuse

- To probe an `internal static` class in a built assembly without editing code: `[Reflection.Assembly]::LoadFrom`
  + `GetType(...).GetMethod(name, Static|Public|NonPublic).Invoke` from pwsh, with inputs written to a file.
- To test another repo's pure helper (here TaskManager `HumanViewText`) against real output: `git show
  origin/develop:<path>` into a scratch console project outside both repos (SDK 9 and 10 are both installed).

# Connections

- `jengowork-agent-testing-lane-gate-blocks-status-put-globally.md`, `jengowork-score-gate-review-confidence-required-for-testing-lane-transition-1616.md`
- `taskmanager-5541-bump-confidence-on-approve-already-covered-by-accepted-score-propose-obsolete-not-build.md` (same rework sprint)
- `backlog-livestatus-guard-*` notes (same guard idea, backlog lane)
