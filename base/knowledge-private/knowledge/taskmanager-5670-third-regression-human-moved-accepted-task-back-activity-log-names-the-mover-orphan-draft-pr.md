---
title: Third regression of a finished task (5670): the "Automatic fire retry" label hides a HUMAN move, plus an orphan draft PR from a sibling session
source: JengoWork task 5670 TODO dispatch, 2026-10-20 (board 3, TaskManager)
type: failure-mode
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, fire-retry, misfire, human-acceptance, activity-log, orphan-draft-pr]
relevance_to_jengo: A TODO dispatch for a task that is merged and human-accepted is a regression, not work. The prompt's "Moved by: Automatic fire retry" names the retry, not the person who actually moved the card; read the activity log before deciding who to ask.
---

# What happened

Task 5670 (human forward move accepts below-threshold scores) shipped on 16 Oct: PR #457 merged
(`4173869`), the owner set `human_acceptance = tested_accepted` on 17 Oct, and the release to main
(build 736) contains it. On 20 Oct the dispatch read "acceptance -> execute backlog, Moved by:
Automatic fire retry (task 5524)".

`GET /api/items/5670/activity` (not documented in the prompt; returns the full lane history, newest first)
showed the real sequence: **a team member a team member** moved acceptance -> execute backlog at 06:56 from a UI
session with no comment; the retry re-fired that event at 07:21 and jengo-agi assigned the agent.
So this regression is a HUMAN move the retry merely replayed, which changes what to ask: the question is
"was this on purpose?", addressed to the mover, not "who undid this?".

Same family as `taskmanager-5602-second-stale-fire-retry-regression-decision-task-check-human-acceptance-before-any-forward-move.md`
and the 5621 note; this is the third instance in two days.

# What I did (the routing that worked)

1. Read `human_acceptance` first (`tested_accepted`) -> regression, do not implement.
2. Verified instead of trusting the old comments: `git merge-base --is-ancestor` for the merge commit on
   `origin/develop` and `origin/main`, grep for the hook (`AcceptBelowThresholdScoresOnHumanMoveAsync`) in
   `TransitionEventService.cs` on develop (later commits 5802/5806/5848 touched the file), then re-ran
   `ConfidenceAutomationApiTests` in a throwaway detached worktree of `origin/develop`: 29/29.
3. Posted ONE comment in the `**What I need from you:**` format, then `PUT status = "execute input"`
   (works from `execute backlog` on board 3; plain `needs input` does not exist there). The server then
   auto-posted "[HUMAN-INPUT] nobody is assigned", so also `PUT {"assignees":{"add":[4],"rem":[]}}`
   (user ids: `GET /api/users`; a team member a team member = 4, the owner = 1).
4. Emitted `HUMAN_ONLY:` in the final stdout to extend the re-dispatch cooldown.

# New facts worth keeping

- **Orphan draft PR from a sibling session.** Two sessions worked this task on 16 Oct under different
  branch prefixes (`feature/5670-...` opened as a draft by the "Started:" step, `feat/5670-...` actually
  shipped as #457). The draft (#449, only an AGENT_PROGRESS.md stub) stayed OPEN for four days. A search by
  task ID shows both; `gh pr list --state all --search <id>` is how to spot it. Close it with a comment
  naming the PR that shipped; do not delete the branch.
- The execute-backlog dispatch is cheap to resolve if the order is: status/acceptance -> activity log ->
  `merge-base --is-ancestor` -> one test run. No worktree edits are needed; remove the verification
  worktree afterwards (`git worktree remove --force`).

# Candidate harness fixes (not made: shared jengo-agi checkout, no orchestration rebuild without permission)

- TODO prompt: add the STALE-FIRE-RETRY-REGRESSION short-circuit already proposed in the 5602 note, and tell the
  agent to read `/api/items/{id}/activity` to see who really moved the card.
- Retry mechanism (task 5524): skip the re-fire when the task carries `human_acceptance` and the move was
  backward out of `acceptance`, or at least label the original mover in the transition context.
