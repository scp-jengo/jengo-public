---
title: Concurrent-session race — stacked sibling PR merges into the branch you're reviewing, surfaces as a git push rejection
source: task 869cf620x / PR #623 (seo-god, Automated Technical SEO Audit with Fix-It Actions)
type: pattern
date_integrated: 2026-08-03
tags: [code-review, review-protocol, concurrent-sessions, git, stacked-pr]
relevance_to_jengo: extends the existing RE-CHECK LIVE STATE FIRST concurrent-session race guard in AgentCoordinator.cs BuildReviewTaskPrompt with a second, differently-surfacing variant
---

# Concurrent-session race — stacked sibling PR merges into the branch you're reviewing

## Core Claims

1. The existing concurrent-session race guard (RE-CHECK LIVE STATE FIRST) assumes the *other* orchestration session acts on the *same* PR you are reviewing — its detection method is re-running `gh pr view --json state,mergedAt` right before you act.
2. A different, easy-to-miss variant: the other session acts on a **different**, stacked PR whose base branch **is** the branch you are reviewing — and merges it directly onto that branch (not onto develop). Your own PR's `gh pr view` state stays `OPEN`/`mergeable: MERGEABLE` throughout — nothing about your own PR's API state changes.
3. This variant surfaces only when *you* try to push your own conflict-resolution or verification-merge commit and it's rejected as non-fast-forward. If you only "just re-push" (force, or fetch+rebase without inspecting what came in), you can ship a PR that now contains a sibling's new code you never reviewed.

## Key Concepts

- **Stacked PR**: a PR whose `baseRefName` is another PR's head branch rather than the repo's default branch — common in phased/multi-task chains.
- **Branch-level merge vs. PR-level merge**: GitHub lets any commit land on a branch via a normal PR merge even when that branch is itself the base of a PR still in review; the "still in review" PR's own state is unaffected by this at the API level.

## Key Relations

- Long review session (multi-minute build+test verification) → wide race window → higher chance a sibling session's stacked PR merges into your branch mid-review.
- `git push` non-fast-forward rejection during a review session → should be treated as a possible concurrent-merge signal, not just "branch moved, pull and retry."

## Architecture / Mechanism

Confirmed 2026-08-03, task 869cf620x / PR #623 (seo-god): this session was reviewing PR #623 (`feat/869cf620x-technical-seo-audit` → develop). Earlier in the same PR's own history, a properly-disclosed follow-up task (869ed27fw, "wire up remaining auto-fixes") had opened PR #631, stacked on `feat/869cf620x-technical-seo-audit` (since it needed classes that only existed on that branch). While this review session was mid-build/test verification after resolving a develop-merge conflict (a multi-minute window), a concurrent session merged PR #631 directly onto `feat/869cf620x-technical-seo-audit` itself.

This session's own `gh pr view 623` calls throughout stayed `state: OPEN`, `mergeable: MERGEABLE` — no signal there. The first hint was `git push origin feat/869cf620x-technical-seo-audit` failing with "Updates were rejected because the tip of your current branch is behind its remote counterpart." Fetching and diffing showed the sibling's merge commit sitting on top of this session's own work.

## Implications for Jengo

- Never treat a non-fast-forward push rejection during a review session as purely mechanical ("someone else pushed, just merge and re-push"). Treat it as a possible concurrent-merge event: `git log --oneline origin/<branch> -5` to see exactly what landed, then decide whether it's a routine rebase-behind-develop situation or genuinely new reviewable code (a merged sibling PR, new commits from another agent working the same branch).
- If it's new reviewable code, the FULL verification (build, both test suites, frontend build/test, migration-parity check) must re-run against the merged result before approving — the old pass/fail counts were measured against a snapshot that no longer exists.
- This is a different failure surface than the existing `gh pr view --json state,mergedAt` guard, so both checks are needed: one for "did someone else finish the PR I'm reviewing," one for "did someone else land new commits on the branch underneath me."

## Connections to Existing Knowledge

- Extends the existing RE-CHECK LIVE STATE FIRST section in `AgentCoordinator.cs` (jengo-agi `BuildReviewTaskPrompt`) — added as the "STACKED-SIBLING-MERGES-INTO-YOUR-BRANCH VARIANT" paragraph, commit 7504fac.
- Related but distinct from `knowledge/stacked-pr-base-deleted-auto-close-recovery.md` (that pattern is about a stacked PR's base being *deleted*, auto-closing it; this pattern is about a stacked PR being *merged into* the base you're actively reviewing).

## Actionable Takeaways

- Added the STACKED-SIBLING-MERGES-INTO-YOUR-BRANCH VARIANT paragraph to the live REVIEW-task prompt.
- In-session response when this happened: `git fetch` + `git merge origin/<branch> --no-edit`, resolved one AGENT_PROGRESS.md conflict, re-ran full build+test (771 backend + 53 frontend tests, up from 754+53 — confirming the sibling's new code was real and passing), then pushed and re-verified `gh pr view` before merging.
