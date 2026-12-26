# TaskManager MCP workflow actions (4769): two review-time lessons

Task 4769 / PR #258 (<github-org>/taskmanager): MCP tools `get_available_actions` + `invoke_action`
over `GET/POST /api/items/{id}/actions[/{key}]` (task 4488). Reviewed, merged, moved to testing.

## 1. A 202 reply that omits a field the wrapper derives a flag from

`WorkItemsController.InvokeAction` posts the caller's comment (lines ~635-645) BEFORE it delegates to
`Move`. When the policy engine answers `REQUIRES_APPROVAL`, `Move` returns
`202 { approvalId, status: "pending_approval", message }` - no `commentPosted`, no `fromLane/toLane`.
The MCP tool mapped `commentPosted === true` straight to `comment_posted`, so a pending-approval call
reported `comment_posted:false` although the comment was already on the task. An agent that trusts that
flag retries, the server returns the existing approval id (idempotent) but posts the comment again.

How to check in a wrapper review: for every output flag a tool derives from the server reply, read the
server's non-200 success branches (202/204) and see which fields they actually carry; a side effect that
runs before the branch point is still true on that branch. Fix used: `res.commentPosted === true ||
(pending && Boolean(comment))`, plus a test for the 202 + comment case.

The fake-API test harness (mirrors the controller by hand) cannot find this on its own: the test author
wrote the 202 fixture without `commentPosted` and asserted only `pending_approval`. Reading the real
controller branch by branch is what surfaced it.

## 2. Review -> testing PUT now needs YOUR OWN comment first (comment gate)

The review prompt's Step 3 orders `PUT status=testing` then `POST comment`. With the comment gate live
(task 750, `VerifyGateService.CheckCommentGate`) leaving `review` returns
`422 { gate: "comment", missing: ["comment"] }` until the acting account has posted a comment on the task
("a comment written by someone else does not count"). The 422 is not a rate limit or a score-gate miss:
one repair attempt = post the verdict comment, then PUT `{"review_confidence":N,"status":"testing"}`.
Do NOT loop the PUT (I did 4 identical tries before reading the body - harmless but wasteful).
Order that works: merge -> POST comment (verdict + confidence rationale, one comment) -> PUT score+status.

Related: [[comment-gate-lane-to-lane-persisted-anchor-gap-750-pr147]],
[[comment-gate-off-session-drift-round3-pr162]],
[[fail-open-empty-list-used-as-ground-truth-in-diff-gate-750]].

## Environment notes from this session

- Default `gh` keyring tokens were all dead; the CI account's fine-grained PAT is stored in the vault (fetch it with the vault tool, never print it) and passed as `GH_TOKEN`.
- Knowledge repo `origin` had a stale embedded credential (pull 401s); pushes went through an SSH remote instead.
