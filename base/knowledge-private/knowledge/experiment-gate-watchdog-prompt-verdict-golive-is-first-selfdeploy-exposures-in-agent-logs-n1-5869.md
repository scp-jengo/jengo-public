---
title: Judging a watchdog-prompt experiment - go-live is the first self-deploy containing the commit, exposures live in the agent logs, and a rare branch means n=1
source: JengoWork task 5869 (experiment-gate verdict for 2026-10-13-watchdog-advance-hold-short-circuit), 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [experiment-gate, verdict, watchdog, self-deploy, agent-logs, prompt-change, git-plumbing]
relevance_to_jengo: every `[experiment-gate]` task for a prompt string inside jengo-agi (Services/AgentCoordinator.cs) needs the same three answers - when did it go live, which sessions were exposed to it, and did the rare branch ever fire. The obvious searches (commit date, session.jsonl, grep of the prompt phrase) all give the wrong answer.
---

# Judging a prompt-in-code experiment (watchdog advance-hold short-circuit, commit 8737451)

## Core claims

1. **Go-live is the first self-deploy that contains the commit, not the commit date.** The commit is 2026-10-13 01:31 +0200, but
   self-deploy was dead after the 2026-10-12 22:39 bugcheck (see `jengo-agi-self-deploy-worktree-head-zero-filled-after-bugcheck-burns-throttle-5024.md`).
   First build containing it: v0.2.40 / cbd4a63, recorded 2026-10-13T13:27:52Z. Method: take the `Recording deployed commit <sha>` lines in
   `C:\deployed\jengo-agi\self-deploy-helper.log`, run `git merge-base --is-ancestor <experiment commit> <sha>` oldest-first (eaf6f1fd: no, cbd4a639: yes).
   Sessions started before that moment ran the old prompt and are not exposures.
2. **Exposures are in `C:\deployed\jengo-agi\logs\agent-<id>_<date>.log`, found by the header line `Type: ClickUpTask_WATCHDOG`** (24 logs 10-12..10-17,
   16 after go-live). `events/session.jsonl` had `session.completed` for only 7 of those 16: RATE_LIMITED sessions and sessions that skip Step I never
   log one. The header says `Status: RATE_LIMITED` even when the session finished and printed a full result (watchdog-4967), so do not discard those logs.
3. **Do not grep the logs for the prompt phrase or the field name.** `ADVANCE HOLD ACTIVE (the loop` matches 10 logs, nearly all sessions that Read/Edit
   AgentCoordinator.cs (the tool result contains the prompt); `advance_hold_stage` matches 287 files because every task GET prints it. Go header line ->
   task id -> the field's VALUE in that log's task GET (`None`/`null` vs a stage name) -> the Write/Edit/PUT sequence of the one log that matters.
4. **A trigger-conditioned branch fires rarely: 1 of 16 watchdog sessions met an active hold.** The precondition check itself ran in 16 of 16
   (`hold=$($t.advance_hold_stage)` in the transcripts), which shows the branch is read. State n=1 in the evidence; do not round it up to a trend.
5. **The one exposure (watchdog-4967, 2026-10-16, review_confidence 78 < 80) did what the expected effect says:** diagnosed from the knowledge doc plus
   task/comment/PR state (no source reading for the diagnosis), raised no score, parked the task on feedback with an A/B comment. The loop then stopped:
   8 todo/review dispatches in the ~4 h before, one stale review dispatch afterwards that made no change, nothing until the human approved (2026-10-17 06:26).
6. **The exposure also found a defect in the branch itself:** item D said "PUT feedback, then comment". The input_summary gate (task 5426) 422s a
   `feedback` move unless the newest comment leads with `**What I need from you:**`, so the session needed two comments. It fixed the order in the same
   session (commit "advance-hold D: input_summary comment before the feedback move"). A verdict of `worked` can coexist with a follow-up fix; name both.

7. **The log header `Time:` is when the log was WRITTEN (session end), not when it started.** Filter exposures by 'log written after go-live' (safe here: the
   nearest excluded logs ended 13:05 and 13:10, go-live was 13:27), and use the task comments' epoch `date` for what a session did when. The 4967 watchdog log reads
   18:39 but its two comments are 18:32.
8. **Closing a no-code gate task on JengoWork now takes two repairs before `testing` is accepted, in this order:** `review_confidence` (gate `review_confidence`,
   set it from your own verification) and an attached evidence file (gate `completion_evidence`: 'a merged PR carrying the task id, or for a task with no code an
   attached evidence file'; `POST /api/items/<id>/attachments`, multipart `file=@...`). Attach the file and set the score BEFORE the first testing PUT; here it cost
   two 422s. The gate nag text in `ExperimentGateService` only says 'close this task' - a candidate improvement: name `testing` + the evidence file there.

## Verdict rule used

`worked`: the expected effect observed in a real exposure, no counter-example, caveats stated (n=1, extra comment). `unknown` if there had been zero exposures
(a rare branch can legitimately never fire in the window). `failed` only with evidence the branch was tried and went wrong.

## When the disk is full (C: had 24-47 MB free)

`git clone --depth 1` of the knowledge repo fails with "No space left on device". The knowledge repo can still be edited without a checkout: read the file
raw (`gh api -H "Accept: application/vnd.github.raw" repos/.../contents/<path>`), append in memory, create blobs (Git Data API), a tree on top of main, a commit,
and fast-forward `refs/heads/main` (retry on 422 because other sessions append to the same files). The gate reads the LOCAL clone's `events/`, so also append
the verdict there and commit path-limited (`git commit -- events/session.jsonl`). Same fallback was used by the task 5853 review session the same night.

## Reuse

Next prompt-experiment verdict: (a) go-live from self-deploy-helper.log + `merge-base --is-ancestor`, (b) list `Type: ClickUpTask_<X>` logs after go-live,
(c) per log: is the trigger condition true (field value), (d) read the sequence of the triggered ones, (e) write n and the caveat in the evidence line.

Related: `experiment-gate-verdict-evidence-map-and-append-only-correction-5746.md`, `taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454.md`.
