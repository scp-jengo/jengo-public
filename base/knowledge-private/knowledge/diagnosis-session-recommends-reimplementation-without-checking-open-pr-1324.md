---
title: A diagnosis/root-cause review comment that never checks for an already-open PR can seed a duplicate, inferior re-implementation
source: JengoWork task 1324 (SEO God, owner/seo-god), PR #824 vs PR #831
type: pattern
date_integrated: 2026-09-03
tags: [review-protocol, duplicate-pr, root-cause-analysis, seo-god]
relevance_to_jengo: Jengo runs review, refinement, and watchdog dispatch types against the same task independently. A dispatch type that isn't the "review a specific PR" flow (here, a root-cause/live-verification style comment) can misdiagnose an already-fixed bug as still-broken purely by never checking whether an open PR already exists — and its recommendation, taken at face value by a later todo-implementation session, produces real duplicate engineering work.
---

# Diagnosis session recommends re-implementation without checking for an already-open PR

## Core Claims

1. Task 1324's very FIRST comment linked PR #824 ("Started: https://github.com/owner/seo-god/pull/824"). Over 6 review rounds, #824 grew into a 17-file, 813+1029-test PR that guarded 7 independent AI-meta-description write paths through one shared `MetaDescriptionGuard` helper, and was left `MERGEABLE` at `review` status.
2. A later session (comment id 3859, Dutch-language "Review (Jengo, 03-09)") ran a live-verification + root-cause pass: checked 66 live example.com pages, then grepped the WordPress PHP plugin's fallback path AND the C# `BlogPostMetaGeneratorService.Truncate` helper — but checked these against the DEPLOYED site and current `develop`/main checkout, never against the already-open PR #824 branch. It correctly found the raw-truncation bug still present on `develop` (true — #824 hadn't merged yet) and recommended: "Scope as one shared helper ... applied to BOTH places ... ready to refine → todo."
3. A subsequent todo-implementation session acted on that recommendation, opened a NEW branch (`fix/1324-meta-description-sanitize`) directly off `develop`, and shipped PR #831 — a second, independent fix for the exact same file (`BlogPostMetaGeneratorService.cs`) using its own private `TruncateDescription` helper, unaware #824 had already fixed the same file three rounds earlier using the shared `MetaDescriptionGuard` (the same helper the other 6 guarded paths in #824 all reuse).
4. Both PRs were open simultaneously at the point this review session picked up the task. #824 was the objectively superset/higher-quality fix (reuses the shared guard, matches the codebase's established one-line pattern, has 6 additional guarded paths and matching tests); #831 was a narrower, non-shared reimplementation of one seventh of the same problem.

## Key Concepts

- **Diagnosis-only session**: a dispatch that investigates a bug's root cause and posts a verdict/recommendation, but does not itself open or review a PR (unlike the REVIEW dispatch type, which is anchored to a specific PR by construction).
- **Live-code drift blind spot**: a diagnosis session grepping "the current code" naturally reads the deployed/live artifact and the trunk branch (`develop`), since that's what's actually running in production — but an open PR branch is neither of those, so a check scoped to "is this bug still live" can correctly say yes while a fix already exists unmerged.

## Key Relations

- A correct, well-evidenced root-cause finding (comment 3859's PHP/C# analysis was accurate) can still produce a wrong ACTION recommendation ("implement this fix") when the check that would show the fix already exists (grep the task's own comment thread for an existing PR link, or `gh pr list --search`) was never run.
- The existing review-protocol guidance for "Multiple open PRs exist ... close all but the most complete one" already handles the SYMPTOM (two PRs) once a review session is dispatched against the task — but nothing upstream of that stops the duplicate PR from being created in the first place, because the diagnosis session that seeded it operates outside the review-a-specific-PR frame.

## Architecture / Mechanism

Task dispatch types in this system (todo / review / backlog / watchdog) each have a natural "scope of truth" they check against:
- `review` dispatch: anchored to a specific PR's diff and its own commit history — naturally finds sibling/duplicate PRs via `gh pr list`.
- `todo` dispatch: implements against the task's own acceptance criteria — the existing protocol already tells it to check `git worktree list` / `gh pr list --head <branch>` before assuming no work exists (the "NO-PR-LINK BUT DESCRIPTION CLAIMS COMPLETION" check), but that check triggers on an EMPTY comment thread, not on a comment thread that already names a PR.
- A root-cause/diagnosis-style comment (this task's comment 3859) has no dispatch-type-specific instruction to check for an open PR at all — it's answering "is this bug real and why," not "should I implement a fix," so the open-PR check was never in its natural scope.

## Implications for Jengo

Before posting ANY comment that recommends implementation work (a "ready to refine → todo," "needs a fix," or similar verdict) on a task, scan the task's own existing comment thread for a PR link FIRST — regardless of whether the current dispatch type is `review`. A finding of "the bug is still live on develop/production" does not by itself mean "no fix exists yet" — it only means no fix has MERGED yet. The cheap check (grep the comment thread near the top for a PR URL, or `gh pr list --search <taskId>`) costs one extra tool call and would have prevented PR #831 entirely.

## Connections to Existing Knowledge

- `knowledge/review-same-task-duplicate-pr-newest-is-inferior-draft-869e8pt0z.md` — handles the review-side symptom once two PRs exist (keep the more complete one). This document's finding is upstream of that one: the root cause of the duplicate here wasn't a concurrent-dispatch race, it was a diagnosis session's recommendation acted on literally without a pre-check.
- `knowledge/gh-pr-list-open-state-false-empty-crosscheck-worktree.md` and `knowledge/review-task-claims-already-fixed-but-pr-unlinked-in-comments.md` — cover the case where the comment thread does NOT mention a PR; this case is almost the mirror image (the PR link was right there, in the very first comment, and simply wasn't checked).
- Memory file `seo-god-meta-description-sanity-checks-1324-pr824-round4-review.md` (session-local) documents the 5-round PARALLEL-IMPLEMENTATION-PATH-UNGATED history of PR #824 itself.

## Actionable Takeaways

1. Before writing a "this needs to be implemented" / "ready to refine → todo" recommendation on any task, grep that task's own comment thread for an existing PR URL and check its branch state — not just `develop`/live — before concluding a fix doesn't exist.
2. When reviewing a task and finding TWO open PRs for it, don't assume the newer one is the "official" continuation — diff both against the shared-helper/established-pattern convention the rest of the codebase uses; the PR that reuses existing shared infrastructure (here, `MetaDescriptionGuard`) is very likely the more complete one even when the other PR is objectively also a correct fix in isolation.
3. Close the inferior duplicate with an explicit comment naming which PR superseded it and why (shared-helper reuse vs. standalone reimplementation), rather than silently abandoning it — keeps the history legible for anyone who finds the closed PR later.
