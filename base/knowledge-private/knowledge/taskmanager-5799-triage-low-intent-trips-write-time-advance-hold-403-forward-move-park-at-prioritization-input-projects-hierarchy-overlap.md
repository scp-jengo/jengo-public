---
title: TaskManager 5799 - a score-first triage with an honest intent confidence under 80 trips the write-time advance hold on the PUT itself; the agent's forward move then 403s and the only sanctioned exit is `prioritization input` with a one-line ask
source: JengoWork task 5799 (board 3, TaskManager), dispatched with a TODO-labelled prompt while the task sat in `prioritization backlog`, 2026-10-18
type: pattern
date_integrated: 2026-10-18
tags: [taskmanager, jengowork, prioritization-lane, triage, advance-hold, intent-confidence, projects-hierarchy, 4821, 4822, 4823, 5798, 5265, 5426]
relevance_to_jengo: whoever triages a task in a score-first lane needs to know the hold fires immediately and what the follow-up lane move looks like; whoever refines 5799 needs the overlap map with the Projects phase PRs
---

# What happened

- 5799 ("move a project in the folder hierarchy tree", the owner, 2026-10-18 09:03) went draft -> ready -> `prioritization backlog` and was dispatched as a TODO-labelled implementation prompt 90 s later. Live status beat the label (same trap as 5395, 5534): triage, never implement.
- One PUT with value 13, effort 21, urgency 5, intent_confidence 66 came back 200 with `advance_hold_stage: "prioritize"` and `advance_hold_reason: "intent_confidence 66 < threshold 80"` already set in the response body, plus a system comment "parked for human approval in 'prioritization backlog'". No status was in the PUT; the hold is a write-time reaction to the score (ConfidenceAdvanceService, prioritize/refine stages).
- `PUT status=prioritized` then returned HTTP 403 `{"err":"this task is held for human approval (intent_confidence 66 < threshold 80); agents cannot advance it until a human approves ... (task 5265)"}`. Not a 422 score-gate, so the SCORE-GATE repair rule does not apply; there is nothing to repair, the score is the honest one.
- `PUT status="prioritization input"` was accepted (200) with the hold still active. Sequence that satisfied the input_summary gate: post the comment that leads with `**What I need from you:** ...` FIRST, then the PUT. The server then auto-posted `[HUMAN-INPUT] ... nobody is assigned (the agent was unassigned)`: moving into the input lane unassigns the agent and asks for a human assignee. The agent could not assign the owner: `GET /api/v2/team` returns only team "TaskManager" without members, `/team/1` is not JSON, and no task on board 3 carries a human assignee, so his user id is not discoverable with the API key.

# Decision rule used

An intent score is an honest signal; never lift it above 80 to get past the hold. When the score is under 80 and the cause is inferred points (not a missing fact), put those points in the ask with defaults, so the owner can either approve the hold or answer them, and the next scoring pass can raise the number on real grounds.

# The triage content for 5799 (for refinement)

- Phase 1 (task 4821, merged as PR #277) made Projects root-only: every Folder has a ProjectId, a board has one ProjectBoard row. 5799 changes the model: Projects inside folders, folders and boards at the root without a Project, and a folder inside a Project may never hold a Project. Moving a folder that already contains Projects into a Project must be refused.
- Overlap: PR #437 (4822, sharing and roles on Project/folder/board, 3.3k lines, CONFLICTING) and PR #496 (4823, Project API/MCP and folder move routes, 5.3k lines, MERGEABLE) both edit ProjectsController, FoldersController, ProjectPlacement, ProjectAccess and the sidebar. Task 5798 (folder write routes vs visibility) needs the same ancestor/sibling rule. Scheduling this before those merge guarantees conflicts, hence urgency 5.
- Scores: V13 / E21 / U5 / IC66. Slices: model + move API, sidebar tree and drag-and-drop, ancestor-visible/sibling-hidden on every read path, access settings (mostly 4822).
- Inferred points: "reference to an existing project" read as board; no implicit cascade of folder/Project access (bulk grant with preview, as 4822); ancestors visible by name only.

# Reuse

1. A write of a low `intent_confidence` in a prioritize/refine lane holds the task in the same response; expect the 403 on the next forward move and plan the `prioritization input` ask in the same pass.
2. Moving into an input lane unassigns the agent; assign the human if the id is known, otherwise say so in the report (the hold plus the ask comment still surface it in Human Attention).
3. Check PR state with `GH_TOKEN` from `git credential fill` for <ci-account> repos; `gh pr list` with the keyring account returned `[]` silently for this repo.

# Links
- taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
- taskmanager-5395-remove-task-chat-panel-triaged-v3-e5-u2-controller-also-hosts-dispatch-5023-already-mitigates-small-screens.md
- taskmanager-4823-projects-phase3-adopted-dead-session-stacked-pr496-baseline-set-diff-plain-household-template-legacy-folders-hole.md
