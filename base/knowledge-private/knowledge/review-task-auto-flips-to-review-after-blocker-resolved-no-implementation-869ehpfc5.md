---
title: A "review"-status task can have zero implementation when its status flip was triggered by a resolved design blocker, not a merged PR
source: task 869ehpfc5 (a client-platform, "Confirm the brand image spec and enforce consistent crops across homepage/category/type images")
type: pattern
date_integrated: 2026-08-14
tags: [clickup, review-protocol, no-pr, design-gate, orchestration-dispatch]
relevance_to_jengo: closes a gap in the REVIEW dispatch protocol's classification tree — every existing NO-PR branch assumes either a QA charter or a completion claim; this is neither.
---

# A "review"-status task can have zero implementation when its status flip was triggered by a resolved design blocker, not a merged PR

## Core Claims

1. ClickUp task status and "is there a PR to review" are not the same signal, and something in this pipeline (likely a status-automation rule reacting to new comment activity, or a human clearing what looked like the last blocker) can flip a task straight to `review` the moment its **design-confirmation blocker** is answered — with no code ever written.
2. The task's own comment history makes this legible if read carefully: a PRE-implementation blocking comment ("implementation can't start yet: two conflicting spec values... before this can move to refined") followed immediately (same session, ~10 hours later) by the answer, followed immediately by `date_updated` jumping and live status reading `review`.
3. None of the REVIEW protocol's existing NO-PR branches fit this shape:
   - NO-PR QA-CHARTER CLASSIFICATION requires the description to *read as* a manual QA charter — this description is an ordinary feature spec with an unchecked Done-when list.
   - NO-PR-LINK BUT DESCRIPTION CLAIMS COMPLETION requires the description to *claim* prior completion ("already fixed and verified") — this description makes no such claim; it just documents a real, substantial, unimplemented feature.
   - Every other REVIEW branch (Step 2/3/4's ~40 named checks) assumes a PR already exists to reason about.
4. The correct classification is simpler than any of those: exhaust the same evidence chain (worktree pool → `gh pr list --head`/`gh search prs` → `git branch -a` on the base repo) and if genuinely nothing exists anywhere, this is not a review at all — it's a `todo` task that got mis-routed.

## Key Concepts

- **Design-confirmation gate vs. code-review gate.** The existing PRE-MERGE DESIGN-CONFIRMATION GATE CHECK in the review protocol handles the case where a PR exists, is otherwise complete, and is blocked on a human sign-off. This is the *mirror image*: the sign-off just landed, but nothing was ever built against it. The two are easy to conflate because both involve a "design question -> status transition" shape, but one gates a merge and the other should gate the *start* of implementation.
- **`date_updated` as a cheap corroborating signal.** When a task's live status looks inconsistent with its comment content, diffing the newest comment's timestamp against the task's `date_updated` (both in epoch ms from the ClickUp API) cheaply confirms whether the status change coincided with that comment, versus being unrelated stale state from days earlier.

## Architecture / Mechanism

Evidence chain used to confirm zero implementation existed (all three came back empty, in order of cost):
1. `gh search prs "<taskId>" --repo <owner/repo>` and `gh pr list --search "<taskId>" --state all` — both index-backed, zero hits.
2. `grep -i "<taskId>" jengo-registry-machine/worktrees.pool.md` — the worktree pool registry, immediate/authoritative — zero hits.
3. `git worktree list` + `git branch -a` (after `git fetch --prune`) in the actual base repo checkout — zero hits for any branch name plausibly tied to this task (by ID or by topic keywords like "image-spec"/"crop"/"derivative").

Only after all three came back empty was it safe to conclude "there is nothing to review" rather than "search has propagation lag" (the latter is the documented false-negative risk in `gh-pr-list-open-state-false-empty-crosscheck-worktree.md`, which this pattern deliberately reuses rather than reinventing).

## Implications for Jengo

- When a REVIEW-dispatched session finds a task whose comment thread reads as "blocked -> just unblocked" rather than "implemented -> reviewed," treat the live `review` status as suspect, not authoritative, and run the same NO-PR evidence chain the protocol already prescribes for the QA-charter/completion-claim branches — even though this case fits neither branch by name.
- The correct disposition is a `todo` bounce with a consolidating comment that (a) records the resolved design decision as one clear paragraph (so the next implementer doesn't have to re-derive it from a discursive evidence-based comment), and (b) states plainly that no PR/branch/worktree exists, so the implementer knows to start from zero rather than hunt for missing work.
- Do not attempt to implement the feature yourself in a REVIEW-dispatched session just because the blocker is now resolved and the task is substantial — that crosses the review/todo flow boundary for a multi-file feature build (derivative generation, caching, an admin report) that the `todo` flow's `/implement-todo` skill is what's actually designed to carry out.

## Connections to Existing Knowledge

- `knowledge/gh-pr-list-open-state-false-empty-crosscheck-worktree.md` — same "don't trust an empty search alone" discipline, reused here as the evidence chain.
- `knowledge/review-pr-complete-blocked-on-premerge-design-confirmation.md` — the mirror-image case (PR exists, blocked on sign-off) that this pattern is easy to misidentify as.
- `knowledge/qa-charter-task-no-pr-verify-forward.md` and `knowledge/review-task-claims-already-fixed-but-pr-unlinked-in-comments.md` — the two existing NO-PR branches in the review protocol, neither of which covers this shape; this doc is the third branch.

## Actionable Takeaways

- Add a fourth NO-PR classification branch to the review protocol (or fold into the existing ones): **"blocker just resolved, no completion claim, no charter language"** → same evidence chain, disposition = `todo` bounce with the resolved decision recorded in the comment.
- When diffing a task's comment timestamps against `date_updated`, a status change landing within minutes of the newest comment is a strong (not conclusive) signal that comment activity — not a merge event — drove the transition; worth the one extra `date_updated` read before trusting a `review` status at face value.
