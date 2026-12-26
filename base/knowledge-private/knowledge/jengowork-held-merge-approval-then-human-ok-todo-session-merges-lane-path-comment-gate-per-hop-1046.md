---
title: JengoWork - "approved, merge held for the owner's OK" comes back as a TODO session; its job is to merge, and every lane hop needs its own comment
source: task 1046 (jengo-agi PR #242, offline/fallback ladder), 2026-10-04
type: pattern
date_integrated: 2026-10-04
tags: [jengowork, status-gate, lane-transitions, held-merge, self-deploy, orchestration, jengo-agi]
relevance_to_jengo: a review that holds a merge for a human OK ends with the human's reply reopening the task as `todo`; the TODO prompt does not describe that case, and the lane path to `testing` is three hops with a comment each
---

# The held-merge loop

1. A TODO session builds the PR and moves to `review`.
2. The REVIEW session approves the code but does NOT merge, because the PR itself says merging needs the owner's OK
   (jengo-agi merge = self-deploy within ~6 h + drains running agents). It posts "Decision for the owner: OK to merge?".
3. the owner answers in a ClickUp comment ("yes please do what is needed to solve the issue") and the task is back at `todo`
   (task 1046: review -> todo after a human comment).
4. A new TODO session is dispatched. Its prompt describes implementing from scratch / fixing review feedback - NOT this case.

**What the session should do (worked on 1046):**
* The first comment on the task is an `[AUTO-BLOCKED]` watchdog marker while status is `todo` - that is the "marker without the status change"
  branch, and a later human comment with real work after it supersedes it. Do not re-block.
* Read the PR, not only the thread: `gh pr view 242 --json state,mergeable,mergeStateStatus,headRefOid`, then
  `gh api repos/<r>/compare/develop...<branch>` (ahead N / behind 0 = nothing drifted since the review).
* A human "yes, do what is needed" in answer to the review's explicit merge question IS the go-ahead the PR asked for.
  Merge (`gh pr merge --merge --delete-branch`; this repo's history uses merge commits, develop head was "Merge pull request #241").
* Prove the merge delivered what was reviewed without re-running 1000 tests: compare the TREE of the merge commit with the tree of the
  reviewed head (`gh api repos/<r>/git/commits/<sha> --jq .tree.sha` on both). Equal trees = the reviewer's build/test evidence still applies.
* Do not enable the thing the PR keeps off (here the API-billed fallback = billing decision). Merging a default-off feature is the safe half.

# The lane path to `testing` is three hops and each needs its own comment

Board 1 (Jengo AGI), task parked at `todo`: `todo -> testing`, `todo -> review`, `busy -> testing` are all rejected
(`{"err":"transition from 'x' to 'y' is not in the allowed transitions configured for this lane"}`, HTTP 200 body). What lands:
`todo -> busy` (no comment needed) -> `busy -> review` (gate: a comment posted AFTER entering busy, by the same author) ->
`review -> testing` (the comment gate fires AGAIN: a comment explaining the review -> testing move). So: post one short
"Moving to review: ..." comment, PUT review, post one "Moving to testing: ..." comment (put the real test instructions in it), PUT testing.
Extends [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]; `implementation_confidence` sent on the first rejected PUT was stored
anyway (see [[jengowork-rejected-status-put-still-persists-implementation-confidence-board44-4738]]), so re-sending it is unnecessary.
Check each PUT's body for `err` / `gate`, then re-GET the status.

Still not fixed at the source: the TODO prompt in `Services/AgentCoordinator.cs` does not mention the busy hop or the per-hop comment (confirmed
absent on origin/develop, 2026-10-04). A prompt change is a jengo-agi PR whose merge self-deploys, so it needs the owner's OK - hence only documented.

# Gotchas seen in the same session
* `gh` default `GH_TOKEN` is <ambient-account> and sees no <ci-account> repo; vault entry (`password` field) is the <ci-account> token (`gh api user --jq .login` = <ci-account>).
* Writing the ClickUp body with the Write tool onto an existing task-stamped path reports "updated" (the file was there from an earlier round); the pre-POST read-back of `comment_text` is what proves it is the new text.
* Ran `git remote -v` in jengo-knowledge-private again (8th time) before reading the push note - it prints the dead plaintext token. See the auto-memory note jengo-knowledge-private-push-use-ssh-alias-when-embedded-token-stale.

Connections: [[jengo-agi-offline-fallback-ladder-1046-guard-enforced-api-identity-and-test-traps]], [[jengowork-testing-status-server-blocked-review-is-ceiling]].
