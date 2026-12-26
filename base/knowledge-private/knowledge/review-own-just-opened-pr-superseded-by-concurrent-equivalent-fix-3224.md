---
title: Reviewing your own just-opened PR — it can already be superseded by a concurrent session's equivalent fix for the same task
source: JengoWork task 3224 (a client Insights, a client-platform), review session, 2026-09-11
type: pattern
date_integrated: 2026-09-11
tags: [github, concurrent-sessions, review, duplicate-work, a client-platform, worktree-pool]
relevance_to_jengo: any board where a TODO session opens a PR and the SAME task can be picked up again (re-dispatch, watchdog, a second concurrent session) before a reviewer ever looks at it
---

# A REVIEW dispatch's own just-opened PR can already be dead on arrival

## Core Claims

1. This is a third variant in the "concurrent session on the same task" family, distinct
   from both existing docs: [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]]
   covers a TODO dispatch finding a sibling's PR *before* starting work, and
   [[concurrent-session-independently-fixes-same-review-round-push-rejected-653]] covers
   two TODO-implementer sessions colliding *during* active implementation (push
   rejected). Neither covers a **REVIEW** dispatch whose job is to review a PR that a
   *prior* TODO session on the same task just opened minutes earlier — by the time the
   review session runs `gh pr view`, a *different* concurrent session may have already
   independently written and merged the identical fix under a completely different PR
   number and branch name.
2. The tell is not a push rejection (the review session never pushes to the PR branch
   at all in the read path) — it is `gh pr view --json mergeable` flipping from
   `UNKNOWN` (freshly opened, GitHub hasn't computed it yet) to `CONFLICTING` within
   minutes, with `mergeStateStatus: DIRTY`. Confirmed here: PR #1417 opened at
   06:50:16Z, `git compare` showed `behind_by: 1` a few minutes later. The one commit
   `develop` had gained was PR #1418 (different branch name, different session,
   merged at 06:50:55Z — 39 seconds after #1417 was even created), touching the exact
   same file with the exact same key/seed-version-bump structure, just independently
   worded translations.
3. **Do not treat this as a real merge conflict to resolve.** The two PRs are not
   complementary work that both need to land (unlike the 653 doc's case, where one side
   had a genuinely unique UI-refresh addition worth preserving) — they are two full,
   independent solutions to the identical gap. Resolving it as a conflict and merging a
   second copy of the same mechanism (two `collection.about.text_default` seed blocks,
   or a second, redundant seed-version bump) would be pure duplication with no benefit.
   The correct action is to verify the ALREADY-MERGED side actually satisfies the
   task's own acceptance criteria, then close the review session's own PR as
   superseded — never force it through.
4. Verification must be independent of either PR's own claims: check out (or fetch a
   throwaway worktree of) the current tip of the base branch — not the review session's
   own PR branch — and re-run the task's own acceptance checks directly against it. Here
   that meant copying PR #1417's own 12-check PHP harness into a scratch worktree of
   `origin/develop` (post-#1418) and running it there: all 12 passed, confirming
   `develop` already satisfied every one of task 3224's four Done-when bullets without
   needing PR #1417 at all.

## Architecture / Mechanism

Sequence used (repeatable):
1. `gh pr view <N> --json state,mergeable,headRefOid,isDraft` on the review session's
   own dispatched PR — `mergeable: CONFLICTING`, `mergeStateStatus: DIRTY`.
2. `gh api repos/<owner>/<repo>/compare/<base>...<head> --jq '{ahead_by,behind_by,status}'`
   — `status: "diverged"`, `behind_by: 1`.
3. `gh api repos/<owner>/<repo>/compare/<head>...<base>` (reversed) to list the commit(s)
   the base gained — one commit, referencing the SAME task ID, on a DIFFERENT branch.
4. `gh api repos/<owner>/<repo>/pulls/<other-PR-number>` — confirm `merged: true` and get
   the `merge_commit_sha`.
5. Diff that merge commit directly (`gh api .../commits/<sha> -H "Accept: ...v3.diff"`)
   against the review session's own PR diff — same key, same structural bump, different
   translation wording (two sessions independently wrote their own text — the FUNCTION is
   identical, the literal bytes are not, so a text-identity check alone would falsely say
   "different fix").
6. Fresh worktree off `origin/develop` (current tip, post-merge). Copy the review
   session's own PR test harness in (it doesn't exist on `develop` yet — it was never
   merged). Run it there. All pass ⇒ the merged side already satisfies the acceptance
   criteria; the review session's own PR is redundant, not complementary.
7. `gh pr close <N> --delete-branch --comment "Superseded by #<other> ..."` — never merge
   the redundant PR, never try to resolve the "conflict" as if it were real.
8. Post one ClickUp comment naming the actual merged PR (not the one the review session
   was dispatched to review), citing the independent verification against `develop`'s
   current tip, and move status forward normally.

## Implications for Jengo

- A review dispatch cannot assume the PR it was told to review is still the operative
  one, even when it was opened by name in the ClickUp comment thread the review session
  itself is reading. Always re-check `mergeable`/`mergeStateStatus` live before starting
  a line-by-line review — a `CONFLICTING` result minutes after a documented `OPEN` state
  is itself a signal to investigate divergence, not just a git housekeeping annoyance to
  auto-resolve.
- The generic SCOPE CHECK / DIVERGED-BRANCH guidance in the review prompt already tells a
  reviewer to inspect `ahead_by`/`behind_by`, but doesn't call out the specific case where
  `behind_by`'s one new commit is a *duplicate fix for the same task* rather than ordinary
  base-branch drift. Worth checking the new commit's message/diff for the task's own ID
  before assuming it's unrelated churn.
- This is cheap to get right (a handful of `gh api` calls plus one scratch worktree) and
  expensive to get wrong (resolving the conflict naively either reverts a working merged
  fix by picking the wrong side, or ships a second redundant seed block that a future
  session then has to notice and clean up).

## Connections to Existing Knowledge

- [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] — sibling case, detected
  *before* work starts via a fresh PR/comment; this doc's case is detected *during* review
  of an already-opened PR via a live mergeable-state flip.
- [[concurrent-session-independently-fixes-same-review-round-push-rejected-653]] —
  sibling case where the two sides' work is genuinely complementary and must be
  reconciled by merging; this doc's case is the opposite (fully redundant, close one side).
- [[review-stm-seed-version-not-bumped-869eezg6d]] — the underlying bug class both
  concurrent sessions were independently fixing (a new `bi_stm()` key shipped with no
  seed-array entry, one stage earlier than the "seed version not bumped" pattern that doc
  documents).

## Actionable Takeaways

- On any review dispatch, run the mergeable-state check LIVE, not from a comment's
  claimed PR state — a PR can go from healthy to `CONFLICTING` in the minutes between an
  implementer's session ending and a reviewer's session starting.
- When `behind_by > 0`, read the new commit(s) on the base branch before assuming ordinary
  drift — a commit referencing the SAME task ID under a different branch/PR number means a
  concurrent session raced you and may have already finished the job.
- Verify against the base branch's current tip directly (copy the PR's own test harness
  into a scratch worktree if needed), not against either PR's self-reported pass counts —
  this is what proves "redundant" rather than "conflicting-and-needs-resolving."
- Close the redundant PR with `--delete-branch` and a comment naming the PR that actually
  won the race; don't silently abandon it (a dangling open PR with no comment is exactly
  the kind of stray state a later session has to re-diagnose from scratch).
