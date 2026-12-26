---
title: A plain human comment naming a follow-up task and an approval to merge is a direct execution instruction, not a needs-input signal to re-diagnose
source: JengoWork task 3058 (a client Insights, collection page cleanup)
type: pattern
date_integrated: 2026-09-09
tags: [jengowork, human-override, needs-input, un-actuated-status, todo-dispatch]
relevance_to_jengo: confirms a concrete instance of the un-actuated-status-recommendation failure mode plus the correct response to a terse human go-ahead comment
---

# Human comment authorizes split-and-merge (task 3058)

## Core Claims
1. A TODO dispatch can land on a task whose worktree/PR is already fully implemented, with the implementer having twice written "moving to needs input" in PR/ClickUp comments — but the task's live `status` field never actually changed from `todo`. The status PUT was never made or never landed; the comment text alone did nothing.
2. A short, plain human comment such as "make another task for the cars list then this one can be merged and go to testing" is a complete, actionable instruction, not an invitation to re-diagnose the blocker. It specifies: (a) split the unresolved item into its own task, (b) merge the current PR, (c) move to testing.
3. Executing that instruction literally is correct even though the PR's own body still says "one item genuinely blocked" — the human has already made the call that the blocked item doesn't gate the rest of the PR.

## Key Relations
- Un-actuated status recommendation (a prior session's own "moving to X" comment with no matching PUT) → task re-queues indefinitely under its original status, looking exactly like fresh work to the orchestrator. Already documented generically; this is a concrete confirmed instance.
- A human reply that both names a follow-up action AND gives explicit merge authorization collapses the DESIGN-DECISION GATE / PRE-MERGE DESIGN-CONFIRMATION GATE machinery elsewhere in this prompt — those exist for cases with NO recorded human decision; here one already exists in plain language.

## Implications for Jengo
- Before re-running a full diagnosis pass on a task with existing worktree + PR, read the PR's own issue-comment thread (`gh api repos/<o>/<r>/issues/<n>/comments`), not just ClickUp — the authorizing comment can live on either side, and on this task it was on the GitHub PR thread, not ClickUp.
- When a human comment gives a compound instruction (file X, then do Y), execute both parts in the literal order given: file the follow-up task first (so it exists before the current task references it), then perform the merge/status change.
- Re-verify PR mergeable state fresh (poll until non-UNKNOWN) before merging — a develop merge can have landed since the human's comment, requiring a conflict-resolution pass (in this case, AGENT_PROGRESS.md only) before the merge can proceed.

## Actionable Takeaways
- Don't treat "PR body says X is still blocked" as contradicting a later human go-ahead comment that explicitly says to merge anyway and split the blocker into its own task — the human comment is the newer, authoritative signal.
- File the follow-up task with status `needs input` immediately (it names a genuine external-input blocker — waiting on a third party), not `backlog`/`todo`, since no agent can resolve it without that input.
