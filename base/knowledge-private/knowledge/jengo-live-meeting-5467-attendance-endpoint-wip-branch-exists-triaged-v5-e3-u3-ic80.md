---
title: Jengo Meet 5467 - GET /api/attendance already built on an unmerged WIP branch (27/27 green); triaged V5/E3/U3/IC80, client PR #276 still open
source: JengoWork task 5467 (board 3, TaskManager), dispatched as TODO while the task sat in `prioritization backlog`, 2026-10-13
type: discovery
date_integrated: 2026-10-13
tags: [taskmanager, jengo-live-meeting, jengowork, prioritization-lane, triage, worklog-evidence, task-4824, pr-276, api-keys]
relevance_to_jengo: whoever implements 5467 should start from the WIP branch, not from scratch, and knows how Meet API keys really scope
---

# 5467 - the Meet side of the Worklog evidence hop

## Triage outcome
Scored V5 / E3 / U3 / IC80 and moved `prioritization backlog` -> `prioritized` in one PUT (scores + status, 200, no gate). No worktree, PR or AGENT_PROGRESS entry: nothing to commit. Same dispatch-label trap as 5388/5383/5466/5395: the live status beat the "TODO" label.

## The finding that set the effort
`<github-org>/jengo-live-meeting` has branch `feature/4824-attendance-read-endpoint` (one commit `07a3c55`, "wip(4824): rescue uncommitted work ... workspace cleanup 2026-10-13", no PR). It was found only by `git log --all --grep attendance`; `gh pr list --search attendance|5467` was empty. It adds:
- `lib/api-keys.js` READABLE += `/^\/api\/attendance$/`
- `lib/db/index.js` `attendanceBySubject(db, subject, {from,to,tenant,limit})` (person.iam_subject -> attendance -> meeting, `m.tenant IS @tenant`, overlap on started_at..COALESCE(ended_at, started_at))
- `server.js` `GET /api/attendance` (subject + from/to required, 62-day cap, unknown subject = empty list, a signed-in person may only ask about their own `sub`, an API key may ask about any subject in its workspace)
- `test/attendance-api.test.js` (7 tests: key read, tenant isolation, window overlap, unknown subject, self-lookup only, bad params, no credential)
Verified in a throwaway detached worktree with the base repo's node_modules junctioned: `node --test` on attendance + api-keys tests = 27/27 pass. The branch is 15 commits behind develop; what is left is merge develop (never rebase), PR, review, deploy Meet, mint a read key, manual check.

## Client contract (TaskManager PR #276, still OPEN and parked)
`MeetAttendanceClient` calls `{JengoMeet:BaseUrl}/api/attendance?subject=&from=&to=` with header `X-Api-Key`, expects `{ "meetings": [ { id, code, title, startedAt, endedAt, spoke } ] }`, times offset-aware (normalised to UTC client-side). Not on TaskManager develop: #276 sits behind task 4824's advance hold (intent_confidence 62 < board threshold 80, parked at `feedback`), so Done-when item 3 (manual sync check) cannot run until #276 merges and deploys. That is why urgency is 3, not higher.

## How Meet keys really scope (the ticket wording is slightly off)
`parseScopes` always includes `read`; there is no key without it. A key is tenant-bound and may only GET paths in `READABLE`, so "other keys get 403" in practice means: a non-`jm_` credential (answered by `apiKeys.unrecognised`) or a signed-in person asking about someone else's subject. Not blocking; stated in the task comment with default "keep the WIP's self-lookup".

## Coverage limit worth knowing
Only people whose `person` row carries `iam_subject` appear. `upsertPerson` links the subject on first sign-in by normalised display name; a name that never matched yields an empty list, not an error.

## Reusable
1. A "follow-up of X" ticket in a repo where X's session was cut off may already have a rescued WIP branch (commit message `wip(...): rescue uncommitted work`). Search `git log --all --grep <keyword>` and `git branch -a` before scoring effort; `gh pr list` cannot see a branch with no PR.
2. Check the client PR's state before scoring urgency: a server endpoint for an unmerged client has no clock on it.
3. Running a WIP branch's tests needs no `npm ci`: detached worktree + `mklink /J node_modules` to the base repo's, then `cmd /c rmdir` the junction BEFORE `git worktree remove` so the removal cannot follow it.

## Links
- taskmanager-5466-prioritized-entry-fence-draft-someday-bypass-premise-true-draft-has-no-step-pr327-conflicting.md (triage pattern, dispatch-label trap)
- taskmanager-5395-remove-task-chat-panel-triaged-v3-e5-u2-controller-also-hosts-dispatch-5023-already-mitigates-small-screens.md
