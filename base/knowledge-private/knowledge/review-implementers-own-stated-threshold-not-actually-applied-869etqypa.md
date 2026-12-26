---
title: Implementer's own stated numeric-exclusion threshold not actually applied consistently
source: task 869etqypa / PR #1287+#1304 (a client-platform, 1px letterspacing token conversion)
type: discovery
date_integrated: 2026-09-02
tags: [review-pattern, a client-platform, css, letterspacing, tokens, sub-threshold-cutoff]
relevance_to_jengo: adds a new numbered check to the review-task prompt's growing checklist; also documents a concrete git gotcha (push-to-deleted-branch-resurrects-it) hit during the same session
---

# Implementer's own stated numeric threshold not actually applied consistently

## Core Claims

1. An implementer's own AGENT_PROGRESS.md note stating a numeric exclusion rule ("values
   below the 0.16em threshold are ordinary tracking, not the wide-label system") is a claim
   to verify against the REAL classification criteria, not a fact to inherit — the numeric
   cutoff can be picked ad hoc and not actually match the property that makes an element
   "wide-tracked-label" in the first place.
2. On a client-platform, the real classification criteria for "this is a tracked label/button
   that belongs on the `--bi-ls-overline`/`--bi-ls-button` token" is structural
   (`font-family: var(--f-label)` + `text-transform: uppercase`), not the numeric
   letter-spacing value itself — a 0.14em element with both properties is exactly as much
   a "tracked label" as a 0.32em element with both properties.
3. `git push origin <local-branch>:<remote-branch-name>` succeeding with output containing
   `[new branch]` for a branch name that WAS the head of a just-merged PR is not proof the
   commit landed anywhere real — GitHub silently recreates a deleted branch ref rather than
   rejecting the push, and a just-merged PR's `head.sha` does not update in response (the PR
   object is frozen once merged).

## Key Concepts

- **Structural classification vs. numeric threshold**: two ways to decide "does this rule
  belong to the design-token sweep" — (a) does the value fall in some numeric range, (b)
  does the rule share the same font-family + text-transform + semantic role (button, badge,
  eyebrow, tab, nav) as rules already known to belong. (b) is the ground truth; (a) is a
  proxy that can silently diverge from it.
- **Concurrent-merge-then-push-to-stale-branch-name**: a variant of the already-documented
  concurrent-merge race (see `concurrent-worktree-dispatch-detection.md`,
  `stacked-pr-base-deleted-auto-close-recovery.md`) — but those describe the OTHER session's
  action auto-closing/reshaping YOUR PR. This is the mirror case: while reviewing PR A, you
  push a fix directly to PR A's own branch, but a concurrent session has already merged PR A
  and deleted its branch moments earlier. Your push doesn't fail — it silently resurrects
  the branch name with your commit on top of the PRE-merge tip, orphaned from the real merge.

## Key Relations

- A documented threshold in an implementer's own notes → is a CLAIM about what the sweep
  covers, not proof of coverage.
- Structural criteria (font-family + uppercase) → is the actual determinant of "wide tracked
  label", independent of the numeric letter-spacing value at the time of the sweep.
- `git push` exit-code-0 to a named branch → does NOT prove the commit reached the PR that
  branch used to back, if that PR merged (and deleted the branch) in the window between your
  last `gh pr view` check and your push.

## Architecture / Mechanism

The reviewed PR (#1287) converted the bulk of wide-tracked-label/button letter-spacing rules
across 6 theme CSS files to `var(--bi-ls-overline/button, 1px)`, using a stated rule ("a full
threshold sweep >=0.16em"). Grepping the post-merge develop tree for the same font-family +
uppercase structural signature turned up ~30 further rules at 0.14em/0.15em — genuinely
identical in kind to hundreds of already-converted 0.16em-0.32em rules, just below the
implementer's own chosen cutoff. Two already-documented decorative exceptions
(`.bi-lb__counter`, `.bi-reg-footer-tagline__text` — non-uppercase, non-`--f-label`) were
correctly excluded by BOTH the numeric and the structural test, confirming the numeric
threshold wasn't arbitrary noise — it was just miscalibrated against the real boundary.

Separately: mid-review, a concurrent session merged the same PR (shared between two sibling
ClickUp tasks per an explicit human "fold these together" instruction) with `--delete-branch`
while this session was mid-checkout applying a 2-line comment fix. The subsequent
`git push origin <local>:fix/869etqyp2-outline-button-dark-border` succeeded and printed
`[new branch]` — GitHub happily recreated the just-deleted ref — but `gh pr view 1287
--json headRefOid` kept reporting the OLD (pre-merge) SHA indefinitely, because the PR object
is frozen the instant it merges. Confirmed via `gh api .../pulls/1287` → `state: MERGED`,
`issues/1287/events` showing `merged` then `closed` then `head_ref_deleted`, all timestamped
moments before the push.

## Implications for Jengo

1. When reviewing any PR whose own progress notes state a numeric/enum-based inclusion or
   exclusion rule for a sweep-style fix (letter-spacing, color, spacing token migrations,
   font-size scale conversions), re-derive the REAL classification criteria from a few
   already-converted examples and re-run the sweep against THAT, not the implementer's
   stated cutoff. A repo-wide grep against the structural signature (a shared property
   combination, a shared parent selector pattern) is cheap and catches drift the numeric
   threshold missed.
2. After pushing any fix directly to a PR's own branch during review, ALWAYS re-verify via
   `gh api repos/<owner>/<repo>/pulls/<N>` (`state`, `head.sha`) — not just a successful `git
   push` exit code — before trusting the fix landed. If `state == MERGED`, the push created an
   orphaned branch; recover by branching fresh off the new `origin/develop` tip and opening a
   follow-up PR instead.
3. `git push origin <local>:<name>` reporting `[new branch]` for a name you did NOT invent
   yourself (i.e., a name that's supposed to already exist) is itself a signal worth pausing
   on — it usually means the branch was deleted since you last checked, which is exactly the
   concurrent-merge race.

## Connections to Existing Knowledge

- `knowledge/concurrent-worktree-dispatch-detection.md` — the general concurrent-session race
  family this is a variant of.
- `knowledge/stacked-pr-base-deleted-auto-close-recovery.md` — a sibling variant where the
  OTHER session's merge closes YOUR PR (not a push you make to a branch that's already gone).
- `knowledge/review-fail-open-default-reopens-same-day-safety-fix-869edvxrr.md` and the wider
  family of "review checks" embedded directly in `AgentCoordinator.cs`'s `BuildReviewTaskPrompt`
  — this finding is added there as the next numbered check.

## Actionable Takeaways

- Added a new numbered review check ("SUB-THRESHOLD-CUTOFF-NOT-STRUCTURALLY-VALIDATED CHECK")
  to `BuildReviewTaskPrompt` in `jengo-agi`'s `AgentCoordinator.cs`.
- When resurrecting/pushing to a branch name during a live review session, treat `[new
  branch]` in the push output as a prompt to re-check `gh api .../pulls/<N>` state before
  trusting the push landed anywhere real.
