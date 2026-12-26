# Human / AGI co-working protocol: assigned or busy tasks are hands-off (task 5039)

Agreed by the owner in the 07-10 meeting (HNTKC8) for humans who change code alongside Jengo. Canonical
text for the team: `docs/human-agi-coworking.md` in <github-org>/jengo-agi (PR #252, merged 2026-10-07). This note is
the knowledge-base copy so agents and the team find it without opening that repo.

## The rules (humans)

1. **Claim the task before the first commit**: put it in your name (assignee) and set it to `busy`.
2. **One branch + one PR per task.** Branch `feat/<id>-short-name`, id in the PR title. If one coherent piece of work
   spans several tasks, use one branch/PR and write it down in **every** task involved
   (`Done together with tasks 4801 and 4802 in PR #123`).
3. **Put the PR link in a comment** on the task as soon as the branch is pushed (draft is fine).
4. **Hand over explicitly**: finished -> `review` (or `testing` once merged); take your name off only if you want Jengo
   to continue (a task with a human name is never reviewed by Jengo). Stopping unfinished -> comment what is left,
   status back to `todo`, name removed.

## What Jengo does (enforced in code, not in prompts)

| Situation | Behaviour | Where |
|---|---|---|
| Any assignee other than Jengo's own identity | never queued; re-fetched live right before an agent starts and dropped if a human appeared (task 1182). Unknown self identity fails safe: everyone counts as human | `OrchestrationService.HasHumanAssignee`, poll filter + pickup guard |
| Task is `busy` | not polled: every project's `MonitoredStatuses` is `backlog`/`todo`/`review`; a queued item whose live status turned `busy` is dropped at pickup | `JengoWorkMonitor.PollForNewTasksAsync`, `ExpectedLiveStatusesForWorkType` |
| Task is `testing` / `refined` | human-owned lanes, never polled or dispatched | `TaskBoardStatuses.HumanOwnedStatuses` |

Jengo marks its own sessions the same way: it assigns itself for the session (`OnWorkPickedUp`) and moves the task to
`busy`; `busy` + only Jengo = an agent session is running. A task showing a human and Jengo is the human's.

## Traps

* The `busy` exclusion is **config-backed**, not a hard constant: it holds because no project lists `busy` in
  `MonitoredStatuses` (checked live 2026-10-07 across 62 projects). `HumanOwnedStatuses` only strips `testing` and
  `refined`. The assignee rule is the hard guard, which is why rule 1 asks for the name AND `busy`.
* A human who edits code **without** claiming the task is invisible to the picker. The branch-reconciliation scan
  (branches ahead of develop with no PR) is the safety net, not a substitute.
* A human assigned to a `todo` task still parks it: assignee wins over status.
* A doc that cites "where it is enforced" can name a real symbol that governs something else. PR #252 first cited
  `ActivePolledStatuses` (loop-tracking scope only) for the `busy` row; the real gate is the per-project
  `MonitoredStatuses` list. Check what a cited symbol is actually used for before approving the citation.

## For agent sessions

If a live re-fetch of your task shows a human assignee, or it sits at `busy` with a human on it, the task is theirs:
do not start work, do not self-assign over them, and comment on the task only if you hold information they need.
Announcing this protocol to the team is the owner's call (agents never message the team directly).

Related: [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]],
`jengo-agi-dispatch-pr241-review-comment-before-move-outbox-node-scoped-results-di-validate-on-build-merge-is-deploy-1045`.
