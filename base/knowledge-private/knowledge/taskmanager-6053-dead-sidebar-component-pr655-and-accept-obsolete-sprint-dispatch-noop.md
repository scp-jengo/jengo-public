---
title: TaskManager 6053 - spec cites a dead component; sprint start re-dispatches a task sitting in the human 'accept obsolete' lane
source: JengoWork task 6053 (board 3), dispatches of 2026-10-21 and 2026-10-22 (sprint 35 and 36 starts)
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, jengowork, dead-code, sprint-start, accept-obsolete, no-op-dispatch]
relevance_to_jengo: a merged PR can be 100% dead code; a sprint start can queue human-lane work for an agent
---

# Two traps seen on task 6053 ("Tasks + ideas" nav link broken)

## 1. The spec named a file that is not rendered

The ticket cited `frontend/src/Sidebar.tsx:388-399` (two buttons both calling `onSelectView('approvals')`). That component is dead:
`App.tsx` mounts `AppSidebar`; the only importer of `Sidebar.tsx` is `Sidebar.test.tsx`. The live sidebar has no "Tasks + ideas" item
and the deployed bundle has no "ideas" string at all (the label was a speech-to-text garble from meeting S2NHMU).

An earlier dispatch implemented the spec literally anyway: PR #655 (merge 08182b0d, commit 6e9e736c "fix Tasks + ideas nav link") added
a `Tasks + ideas` button to the dead file. Git history now says the task was fixed, the screen did not change, and the label exists
only in dead code (origin/develop 48ffd8af, Sidebar.tsx:398).

**Check before editing a UI file named in a spec:** `git grep -n "from './<Component>'"` (importers) and what `App.tsx` mounts.
If the only importer is a test file, the component is dead - report that instead of editing it. A merged PR is not evidence the
visible bug is gone.

## 2. Sprint start dispatches a task that is parked in `accept obsolete`

Activity on 6053 shows the pattern twice (sprint 35 at 03:48Z, sprint 36 at 18:50Z on 2026-10-22):
`plan backlog -> execute backlog` (the move that fires the TODO dispatch) followed 0.3 s later by
`execute backlog -> accept obsolete` ("sprint N started - resumed in accept obsolete"). The task's real state is a human-approval lane
(`approve_obsolete` is human only), so there is nothing for an execute agent to do.

Correct handling: verify live status via `get_task`/`get_available_actions`, confirm nothing changed in the repo, then exit with no code,
no status move and no new comment (the previous dispatch's comment already states the facts; a duplicate is noise). Do not call
`approve_obsolete` or `obsolete` yourself, and do not "fix" the dead file to make the ticket look done. The sprint's own plan-lock
(`sprint_plan_lock`) also blocks moving the task back to refine/plan until it is unassigned from the sprint.

Related: [[taskmanager-obsolete-action-zones-4772-refined-agentpermitted-premise-false-preview-parity-gap]],
[[jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958]].
