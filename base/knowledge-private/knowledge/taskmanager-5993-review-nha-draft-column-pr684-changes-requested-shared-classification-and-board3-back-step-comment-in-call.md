# TaskManager 5993: review of the NHA "draft" column PR #684 - shared-classification leak, and the board 3 back-step comment gate

Date: 2026-10-21. Task 5993 (JengoWork board 3, repo <github-org>/taskmanager). The dispatch arrived with the TODO template, but the task sat in `review backlog` and the lane text said "an agent reviews the linked PR in a fresh context, requests changes or merges". That is a review job: do it as one, not as an implementation round.

## What the review found (PR #684, branch task/5993, built merged with develop @018e3de5)
- The Draft column was added as `Column.Draft` inside `HumanViewController.ColumnOf`. `WaitingKindOf` is built on `ColumnOf` and is shared with `PersonWorkQuery.LinesAsync` (profile "waiting on them") and `AttentionRules.Of` (My attention: `assignedToMe && waitKind != null` = Action required). A draft assigned to a person therefore became "Action required". The existing parity test `ProfileApiTests.WaitingOnThem_neverDisagreesWithTheNeedsHumanAttentionView` catches exactly this (it asserts `DoesNotContain(draft, waitingIds)`): passes on develop, fails on the PR (Expected [13], Actual [10, 13]).
- `JengoWorkingOf` builds its "blocked on a human card" lookup from the classified rows, so a Jengo-strip task depending on a draft also read as blocked on a human. The PR "fixed" the existing test by moving the dependency to a planned-lane task.
- A new `draft` chip raised the header total (test 6 -> 7); the agreed default was no chip, not counted.
- `.hv-columns` stayed `repeat(4, minmax(250px, 1fr))`, so five columns wrap Release onto a second row.
- The branch conflicted with develop in `HumanAttentionView.tsx` (the `shown` / `commentPrompt` block; task 6022 widened the action union). Keep both sides.
- An abandoned uncommitted version of the same task (C:/projects/taskmanager-5993, 444 lines, 28 h old, mtimes stable) already had the right design: `IsDraftLane` + `DraftClass` outside `ColumnOf`, no chip, `auto-fit` CSS, tests. The PR written later by another session was the weaker one.

## Reusable method
1. For a PR that adds a column/category to a shared classifier, grep the consumers of the classifier (`git grep WaitingKindOf`) and run the parity tests of every consumer, not only the view's own test class.
2. Baseline every red test on a detached `origin/develop` worktree before blaming the PR: here 2 of the 3 failures (an `ApprovalCard_...` API test, an intervene-link vitest, a TS6133 in the test file) were identical on develop.
3. A frontend worktree needs its own `npm ci` (about 2 min); a junction to another clone's node_modules was incomplete (react-i18next, lucide-react missing) and made `tsc` fail with unrelated TS2307 noise.

## Board 3 mechanics hit while finishing
- Board 3 has no `todo` status: `PUT /task/{id} {"status":"todo"}` is refused. A failed review goes back through the workflow action `execute` (target lane 37 `execute backlog`) via the MCP `invoke_action`.
- The back-step comment gate is NOT satisfied by a comment posted earlier through `/api/v2/task/{id}/comment` ("a comment written by someone else does not count"); the first `invoke_action` without `comment` was refused. Pass the reason in the `comment` argument of `invoke_action` itself. Cost: two comments on the task (verdict + move reason). Next time put the whole verdict in the `invoke_action` comment and skip the separate post.
- `implementation_confidence` can be overwritten with `PUT /task/{id}` while the task is still in review (30 after the review, was 82).
- In the Bash tool, `python helper.py GET /task/5993` is rewritten by MSYS to `C:/Program Files/Git/task/5993`; run REST helpers from PowerShell (or set `MSYS_NO_PATHCONV=1`).
- `git_remote_credential_scan.py` on the taskmanager clone: WARN only (`https://<username>@github.com/...`, a plain username, no secret); auth is the credential helper.

Related: taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready-review-status-missing-orphan-worktree-adopted.md, taskmanager-mcp-workflow-actions-4769-202-pending-reply-omits-commentposted-and-comment-gate-needs-comment-before-status-put.md, taskmanager-5847-sprint-plan-lock-review-policy-names-both-sprint-statuses-enforced-for-one-pr537-hold-rc72-feedback.md
