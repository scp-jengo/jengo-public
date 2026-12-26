---
title: Task 5334 testing-failed - urgency is "required" only at the intake exit; 1,460 open tasks lack it, and the refinement skill still omitted it
source: TODO re-dispatch of jengo-agi task 5334 after the owner's "testing failed", 2026-10-12
type: discovery
date_integrated: 2026-10-12
tags: [jengo-agi, taskmanager, score-gate, urgency, grandfathering, refinement-skill, testing-failed, deploy-vs-restart]
relevance_to_jengo: a field can be "required" in code, prompts and the server and still look optional to a human, because three other places (skill docs, lane scope of the gate, legacy data) disagree
---

# What happened

PR #261 (urgency in the TASK_SCORES whitelist, prompts, experiment-gate creates) merged, was
reviewed (84) and independently re-tested (15/15). the owner then moved the task back with:
"i dont see the urgency as a required field yet, and a lot of tasks dont have it still".
The jengo-agi change itself was fine. The gap was around it.

# Findings (all measured 2026-10-12)

1. **The server gate is narrower than "required".** TaskManager `VerifyGateService.CheckScores`
   Gate 1 demands value+effort+urgency+intent_confidence only when a task LEAVES an intake lane
   (backlog / needs input) or is CREATED past one. Leaving a refinement-kind lane
   (refined / planned / someday / soon) still only needs effort - legacy tasks are grandfathered.
   Live scan of all 74 lists (5,202 tasks): todo/review/testing/acceptance = 558 tasks, 0 without
   urgency; but planned 423, someday 793, soon 6, blocked 104, busy 69, feedback 35,
   needs input 18, backlog 12 = 1,460 open tasks without urgency, 1,072 of them in
   planned/someday/soon with value AND effort already set (priority score = value x urgency /
   effort^2, so all of them score 0).
2. **The refinement SKILL was stale.** `AgentCoordinator.BuildBacklogTaskPrompt` tells the agent
   to "Read the refinement skill document ... clickup-refinement.md and follow its procedure".
   That file still said only Value/Effort(/Intent Confidence) were required and its Phase 4 PUT
   example omitted urgency, while the prompt's inline block (from PR #261) said urgency was
   mandatory. PR #261 fixed the embedded strings, not the document the prompt points at. Fixed in
   jengo-system-private 30515af (skills/clickup-refinement.md, skills/experiment-gate.md).
3. **Deploy is not restart.** The deployed `JengoAGI.dll` (mtime 2026-10-11 23:10 +0200) already
   contained the PR #261 strings, but the process only restarted 2026-10-12 13:06 +0200. For ~14h
   the old prompts kept running (tasks 5318 and 5358 were last updated in that window and carry
   value/effort/intent_confidence but no urgency - consistent with, not proof of, the old prompt).
   Check both: DLL mtime AND `Get-Process JengoAGI | StartTime`.

# Verification recipes (reusable)

- Is a TaskManager release live? `curl <internal-url>` returns
  `{version, sha}`; `git merge-base --is-ancestor <commit> <sha>` in the taskmanager repo.
- Does a deployed .NET dll contain a string? C# literals live in the #US heap as UTF-16:
  `python -c "b=open(dll,'rb').read(); print(b.find('text'.encode('utf-16-le')))"`; member names are
  ASCII. `grep -c` on the dll gives a false 0.
- Count tasks missing a score field: iterate `GET /api/v2/list/{id}/task?include_closed=true&page=N`
  for ids 1..130 (`/team/1/task` returns nothing on JengoWork).

# Handling the ambiguous "testing failed"

The comment names no mechanism. Per the "human override -> options, not re-diagnosis" pattern the
task went to `needs input` with a recommended default (A: AGI proposes urgency for the 1,072
tasks as a reviewable list, applied on a go, THEN tighten the TaskManager gate; B: tighten now,
no backfill; C: leave). Nothing was bulk-written: a mass urgency backfill is a judgment call on
shared prioritization data. the owner had already filed a draft (TaskManager board 3, task 5383,
"urgency is not calculated as part of the prioritization step"), so no duplicate was created.

# Trap hit while doing it

The Edit tool rewrote `skills/experiment-gate.md` with CRLF endings (index LF, tree was LF
before), turning a 7-line change into a 187-line whole-file diff. After ANY Edit in
jengo-system-private run `git ls-files --eol <file>` and `git diff --stat`; convert back with a
python bytes `.replace(b"\r\n", b"\n")`.

# Related

- jengo-agi-unscored-todo-creates-422-on-taskmanager-creation-gate-5334-5357.md
- taskmanager-score-field-extension-pattern-urgency-4478.md (the server-side recipe for a new score field)
- needs-input-human-override-requests-decision-options-not-rediagnosis-1513.md
