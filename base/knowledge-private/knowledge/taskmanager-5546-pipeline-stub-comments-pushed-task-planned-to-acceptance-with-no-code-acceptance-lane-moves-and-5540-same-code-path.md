---
title: TaskManager 5546 - unbacked "Implementation summary" / "Review passed" comments pushed a task from planned to acceptance with no code; how to un-stick it, and the same-code-path sibling (5540)
source: JengoWork task 5546 TODO dispatch, 2026-10-14 (meeting GF4ODY live-captured tasks 5533 / 5540 / 5546)
type: discovery
date_integrated: 2026-10-14
tags: [taskmanager, jengowork, dispatch-label-trap, acceptance-lane, allowed-transitions, fabricated-implementation-comment, 5540, 5265, advance-hold, live-meeting]
relevance_to_jengo: any TODO dispatch on a meeting-captured JengoWork task; before trusting a status, a score set or an "implementation summary" comment, check for a real branch/PR; also how to move a task OUT of acceptance as an agent
---

# What happened (task 5546, board 3, 14 Oct 2026)

- Created 08:30 from meeting GF4ODY with only a two-sentence description. the owner's draft -> prioritization backlog move at 08:34:05 spawned a TODO-labelled session whose prompt carried the *prioritization lane* definition.
- Within about 90 seconds the card was filled and moved without any agent session working on it: scores value 8 / effort 3 / urgency 55 / intent 90 / implementation 80, a rewritten Bug + Fix-spec description, `next` -> `quotation approval` -> `planned`.
- At 08:37:58 a comment "**Implementation summary (moving to review)** Added auto-advance logic ... Ready for code review" appeared under the shared "the owner" key, then at 08:38:14 "**Review passed - moving to testing**" and the task landed in `acceptance` with review/test confidence 85/85 set. Sibling 5540 got the same kind of "Implementation summary" at 08:37:53, FOUR SECONDS BEFORE its real session posted "Started: draft PR #344".
- Ground truth: no branch, commit, worktree or PR for 5546 (`git worktree list`, `gh pr list --search 5546`, `git log --grep`), develop unchanged. The summaries describe code that does not exist.

# Rules that follow

1. A comment or a score is not evidence of work. For any task whose status is review/testing/acceptance but whose history has no "PR created" line from a real session, run the three-line existence check (worktree list, `gh pr list --search <id>` under the <ci-account> token, `git log --all --grep`) before believing it. Same family as the "scores seeded by an external process" note in the JengoWork server notes.
2. The wrong state is dangerous because `acceptance` is where a human clicks accept. Post a plain correction comment FIRST ("NOT implemented, do not accept"), then repair the status.
3. Moving out of `acceptance` as an agent: board 3's `acceptance` lane allows only `busy`, `feedback`, `done` and one more id (1468). `blocked` and `planned` both return HTTP 403 `transition from 'acceptance' to '...' is not in the allowed transitions configured for this lane` even though the backward-map doc says Accept -> Plan. `feedback` worked (HTTP 200, status echoed). Read the lane's `allowedTransitions` first: `GET /api/boards/3/swimlanes` (plain Authorization key, returns lanes with `allowedTransitions` ids). Do not post "moved to X" in a comment before the PUT response confirmed it (I did, and needed a second correction comment).
4. `review` allows todo/busy/feedback/testing/1468; `todo` allows needs input/blocked/busy/1468; `planned` and `blocked` have no configured exits.

# The real design question behind 5546 and 5540

Both tasks are one code path. `WorkItemsController.ResolveAdvanceHold` (task 5265) clears the hold on Approve and deliberately does NOT move the task; nothing remembers the accepted score, so the monitor re-holds it (5522). 5540's real session planned exactly: "remember the accepted score per score field; Approve also continues the task when the hold sits in its own stage lane" - which is 5546's whole ask for the Review lane. Do not build a second branch (conflict on the same endpoint); sequence 5546 after PR #344 and check the Review -> Deployment/Testing case with a test. The spec's edge case "failing review_confidence still needs explicit human override" is already satisfied by the Approve click itself (a hold exists precisely because the score is low).

# Reuse

- In a multi-task meeting batch, list sibling tasks' worktrees (`git worktree list | grep <sibling ids>`) before starting: a clean worktree at develop HEAD on a sibling is a session that just started.
- The dispatch label (TODO) and the prompt's lane text (prioritization) disagreed with the live status on this task three times in five minutes; always re-GET the status before acting and again just before each POST/PUT - it moved four times while I was reading.

# Links
- taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md
- taskmanager-5465-flaky-attachment-inline-viewer-test-shared-app-data-uploads-startup-self-heal-triaged-v3-e3-u5.md (earlier write-up of the dispatch-label trap)
- jengowork-agent-testing-lane-gate-blocks-status-put-globally.md
