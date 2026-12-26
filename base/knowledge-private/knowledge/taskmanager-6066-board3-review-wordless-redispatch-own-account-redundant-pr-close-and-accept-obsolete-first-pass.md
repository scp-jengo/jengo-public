---
title: Board 3 review - wordless re-dispatch of a redundant own-account PR - close it and accept obsolete on the first pass
source: JengoWork task 6066 (taskmanager PR #578), same day as tasks 6068 and 6074
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, board3, review-lane, redundant-pr, review-input, accept-obsolete]
relevance_to_jengo: a review session parked an action it could do itself in review input, costing a human round trip and a second dispatch
---

# Wordless re-dispatch of a redundant own-account PR

## What happened
- Task 6066 ("merge PR review") pointed at PR #578, a "-merged" re-merge of a feature (sprint MCP tools, task 5600) that PR #400 had already shipped and #403/#428 had carried to main. Net diff against develop: 0 files.
- The first review session verified the whole checklist, then moved the task to `review input` with `**What I need from you:** Please close PR #578 ... and confirm this task can be closed`. It left the PR open "for its owner".
- The PR author was `<github-org>`, the same GitHub account Jengo uses, so the owner it deferred to was the agent itself. The ask handed a human a one-command action.
- the owner moved the task `review input -> review backlog` with NO comment (the agent was re-assigned). The dispatch prompt (TODO template) still held the original stale description.

## Decisions
1. A wordless move back from `review input` is the human handing the ask back: do what was asked. Closing a PR is reversible, so close with `gh pr close --comment` and keep the branch (token from `git credential fill`, inline `GH_TOKEN`).
2. Re-verify before acting, cheaply and read-only: `gh api repos/<o>/<r>/compare/develop...<head> --jq '{files:(.files|length)}'` gave 0, `gh pr list --state all --search <upstream task id>` listed the merged PRs, and `contents?ref=develop` showed the files and registrations. No worktree needed because nothing is edited.
3. Exit via `accept obsolete` (agent-settable from `review backlog`, 200 and no `err`), never `review ready` (would dispatch a tester) or `execute backlog` (would re-implement shipped work). Post the task comment first, then ONE status PUT, then GET the task and comments to confirm.
4. Leave scores alone: `review_confidence` was already set by the first session (non-null, same verdict), `implementation_confidence` belongs to an implementing stage and nothing was implemented. The `[TASK_SCORES: ...]` line lists no fields.

## Avoidable cost
For a redundant PR authored by our own account, the first review pass should do steps 1 and 3 itself. `review input` is for a decision only a human can make; "close my own redundant PR" is not one, and the hop cost one human round trip plus a second dispatch.

## Connections
- taskmanager-6068-board3-review-redispatch-bare-approved-close-redundant-pr-exit-accept-obsolete-not-review-ready.md (same exit, triggered by a one-word "approved")
- taskmanager-5972-board3-review-lane-agent-moves-review-ready-lands-testing-backlog-todo-template-reaches-review-dispatch.md (review lane moves)
- needs-input-human-override-requests-decision-options-not-rediagnosis.md
