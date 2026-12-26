---
title: TaskManager 4823 TODO re-dispatch after the owner moved feedback -> todo - the stacked parent (4822) was parked on an A/B/C ask the owner had already answered, an agent can leave `feedback` only for todo/busy, and a comment posted before a refused PUT states a move that never happened
source: JengoWork task 4823 (board 3), TODO session 2026-10-18 19:02Z, PRs <github-org>/taskmanager#496 (child, 4823) and #437 (parent, 4822)
type: pattern
date_integrated: 2026-10-18
tags: [taskmanager, board-3, lane-transitions, feedback-lane, stacked-pr, stale-ask, comment-before-put, blocked-lane, redispatch]
relevance_to_jengo: a human moving a parked task to `todo` is not always "do more work" - first look at what the wait is really on; if it is a sibling task parked on a question that is already answered, fix THAT task's lane instead of re-asking the human for the same merge
---

# What happened

- 4823's PR #496 was finished, reviewed, approved (head 4e72e5f) and parked in `feedback` with "please merge #437 first". the owner did not merge; he moved 4823 `feedback -> todo` (19:02Z), which dispatched a TODO session. Nothing on the branch had changed (#496 still 37 commits ahead of #437 and 0 behind; #437 head fc0f656 unchanged and open).
- The AUTO-ADVANCE comment ("advanced to 'review' without re-running the handler", impl 82 >= 80) is NOT proof of a move: the live status stayed `todo`. Read the status field, not the comment.
- Develop moved again (8458de4 -> bf22bf6, task 5812). `git merge-tree --write-tree --name-only origin/develop origin/<branch>` for both PRs: the same three additive conflicts (AGENT_PROGRESS.md, BoardsController.cs, AppSidebar.tsx). Nothing new to build on #496.

# The real blocker was one task over

4822 (parent) sat in `feedback` with the ask "answer A/B/C on 4821" - but the owner had answered "B" six hours earlier (comment 27406 on 4822, 1792248303 < 1792269645 when the stale ask was written). After "B" the lane auto-advanced 4822 to `review`, the review handler fired 5 times and failed on a server restart (the "Starting up..." HTML page, task 5524), and no one retried it. A later session wrote the ask without re-reading the thread. So the human step everyone kept asking for ("merge #437") was blocked by a stale ask, not by the owner.

# Lane facts (read from `GET /api/boards/3/swimlanes`, field `allowedTransitions`)

- `feedback` -> `todo`, `busy` only. `PUT status=review` from feedback: HTTP 403 `transition from 'feedback' to 'review' is not in the allowed transitions configured for this lane` (same style as todo->review and review->needs input).
- `todo` -> `needs input`, `blocked`, `busy`. `blocked` is reachable from todo and carries no hold.
- So the cheapest agent lever on a parked sibling is `feedback -> todo`; that dispatches a TODO session on it, which is the legitimate place to merge develop into its PR and hand to review. Do not hop `feedback -> busy -> review` without doing the work.

# The slip worth keeping

I posted the comment on 4822 ("Moving this back to review") BEFORE the PUT, and the PUT was refused. Comment deletion is 405 on JengoWork, so a correction comment was the only fix (two comments for one event). Rule: the "comment before status PUT" order is only for gated moves into a human-input lane (task 5426 input_summary). For every other move, PUT first, read the response body for `err`, then write the comment that states the real outcome.

# What I did

1. Verified live state (PR heads, ancestry, merge-tree, 4822 thread, lane graph). No code, no worktree, no score change (impl 82 / review 76 were already human-approved and unchanged).
2. 4822: comment + `feedback -> todo` (verified by fresh GET) so its session merges develop into #437 and hands to review.
3. 4823: one `**What I need from you:** Nothing now; ...` comment with the context in `<details>`, `todo -> blocked` (dependency on another task, not a decision). Verified by fresh GET.

# Reuse

TODO dispatch on a task whose PR is done: (1) compare PR heads with the last reviewed SHA, (2) find what the wait is really on (here a sibling task), (3) re-read THAT task's thread against the dates of the human replies, (4) read `allowedTransitions` before promising a move, (5) PUT, check `err`, then comment, (6) park the dependent in `blocked` if no decision is needed from the human. Related: [[taskmanager-4823-review-redispatch-after-hold-approval-stacked-parent-unmerged-both-prs-conflict-same-files-feedback-gate-120-chars]], [[taskmanager-4823-projects-phase3-adopted-dead-session-stacked-pr496-baseline-set-diff-plain-household-template-legacy-folders-hole]], [[taskmanager-approved-hold-returns-task-to-todo-hop-todo-busy-review-lands-4969]].
