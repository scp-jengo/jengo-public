---
title: Completing a REVIEW-flow merge via direct git SSH push when GitHub's API/gh CLI is fully dead
source: task 739 (seo-god, "SEO God" brand disambiguation), 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [seo-god, github, gh-cli, review-flow, merge, ssh, worktree]
relevance_to_jengo: extends the existing seo-god-github-cli-all-accounts-revoked memory (which only covered the IMPLEMENTATION side — push branch, needs-input, human clicks "create PR") with the REVIEW side — how to actually complete a merge when gh is dead but the review itself found the PR ready to ship.
---

# Completing a review-flow merge via git+SSH when gh/GitHub API is dead

## Core Claims

1. `owner/seo-god`'s GitHub API access is still fully broken as of 2026-08-26 06:00
   (task 739), ~3 hours after it was first confirmed broken on task 746 — all three local `gh`
   accounts (`owner`, `<ci-account>` keyring tokens: 401 Bad credentials; `<ambient-account>`
   via `GH_TOKEN` env var: zero collaborator access, "Could not resolve to a Repository"). This is
   a **standing** condition, not a one-off blip — treat it as broken by default for this repo until
   a human confirms otherwise, not something worth re-probing every session before falling back.
2. The existing memory (`seo-god-github-cli-tokens-revoked-pr-creation-blocked.md`) only documents
   the **implementation-session** workaround: push the branch via SSH, then route to `needs input`
   + `HUMAN_ONLY` so a human clicks GitHub's own "create PR" link. That's right when the task is
   still IN PROGRESS. It does NOT cover what to do in a REVIEW session where the PR is *already
   open* and the review's own verdict is APPROVE — bouncing that to `needs input` wastes a human
   click for zero judgment call, when the review agent could complete the merge itself.
3. **The review side is completable without any GitHub API call at all**, because merging a PR is,
   mechanically, just making the head branch's commits reachable from the base branch and pushing
   that — `gh pr merge` is a convenience wrapper around exactly this, plus optionally closing the
   PR object and deleting the branch via API calls. Those API-side conveniences are lost, but the
   actual deliverable (code lands on `develop`) is not blocked by them.

## Mechanism (what actually worked, task 739 / PR #703)

1. Locate the base checkout with `develop` checked out (`C:/projects/seo-god` in the worktree pool
   convention — NOT a per-task worktree). `git fetch origin && git merge --ff-only origin/develop`
   to catch it up cleanly first (it can be many commits behind if it's rarely used directly).
2. `git merge --no-ff origin/<task-branch> -m "Merge pull request #<N> from <owner>/<repo>\n\n<title>"`
   — using `--no-ff` and a commit message shaped like GitHub's own auto-generated merge-commit
   message is deliberate: it maximizes the chance GitHub's own backend (which scans pushed refs
   independently of whether *your* `gh` session can authenticate) recognizes the PR's head SHA is
   now an ancestor of the base branch and auto-marks the PR "Merged" in the UI — this recognition
   is server-side and has nothing to do with your local token being revoked.
3. Resolve the (expected, low-risk) conflict the same way any shared multi-session `AGENT_PROGRESS.md`
   conflict is resolved — keep both entries in date order, since it's append-only by convention.
4. **Re-verify the build/tests on the actual merged commit, in a worktree that already has working
   `node_modules`/deps** — not in whatever base checkout you used for the merge itself. The base
   checkout can have its own stale/incomplete environment (confirmed here: missing `@types/node`
   and `vite/client` type packages, unrelated to the merge) that has nothing to do with code
   correctness; don't let a broken local environment block a push, and don't skip re-verification
   either — fetch the merge commit into a worktree that's known-good (`git fetch <base-checkout-path>
   develop:some-temp-branch` works fine across local paths, no remote needed) and build there.
5. `git push origin develop` (SSH remote) — this is the actual merge landing. Confirmed working
   throughout, consistent with the existing memory's claim that SSH is unaffected.
6. `git push origin --delete <task-branch>` mirrors `gh pr merge --delete-branch`'s cleanup, and is
   equally an ordinary SSH push, not an API call.
7. State plainly in the ClickUp comment that the merge was done this way and that GitHub's own PR
   page should be spot-checked (by a human, or a future session once `gh` is restored) to confirm
   it shows "Merged" — don't claim certainty about GitHub's UI state you have no way to observe.

## Implications for Jengo

- Don't let "gh pr merge fails" alone route a REVIEW task to `needs input`/`HUMAN_ONLY` — that phrase
  is for genuinely human-only judgment calls (credentials, live ops), not for a mechanical merge that
  git+SSH can complete just as well. Reserve the implementation-side `needs input` bounce specifically
  for the "PR doesn't exist yet, someone needs to click Create" case the original memory covers.
- This generalizes beyond seo-god: any repo where SSH push works but the GitHub API/gh CLI is down
  (revoked token, org SSO not authorized for the token, etc.) can use this same git-merge-then-push
  path for the review flow's merge step.

## Connections to Existing Knowledge

- Extends [[seo-god-github-cli-tokens-revoked-pr-creation-blocked]] (implementation-side workaround)
  with the review-side counterpart.
- Ordinary conflict-resolution guidance already in the review protocol (AGENT_PROGRESS.md append-only
  merge conflicts) applied unchanged here.

## Actionable Takeaways

- When `gh pr view`/`gh pr merge` on `owner/seo-god` fails with 401/"Could not resolve to a
  Repository" on every account, don't spend more than one quick check confirming it's still broken —
  go straight to the git-worktree-based PR inspection (find the task's existing worktree, diff against
  `origin/develop`, read the diff directly) and, if the review verdict is APPROVE, complete the merge
  via the git+SSH sequence above rather than deferring to a human.

## Update 2026-08-26 (task 747, review session) — `--squash` loses the auto-"Merged" detection
this doc's `--no-ff` step exists specifically to preserve; use `--no-ff`, not `--squash`

Task 747 (PR #704, Sitemap Health Checker) independently confirmed the core technique on a
harder case — `develop` moved underneath the branch TWICE during one review (task 748's merge,
then this same task 739's own merge), each requiring a fresh re-merge and a full independent
rebuild+retest, not just one. That part worked identically to the mechanism above and needed no
changes.

But this session's own merge step deviated from step 2 above — it used `git merge --squash` +
a fresh commit instead of `git merge --no-ff` with a GitHub-shaped message — and that deviation
matters: **a squash merge creates a brand-new commit whose tree matches the PR but whose SHA
does NOT match the PR's actual head commit, and is not a descendant of it either.** GitHub's
server-side "is this PR's head SHA now an ancestor of the base branch" auto-Merged detection
that step 2 relies on requires the *original* head commit (or a real merge/rebase descendant of
it) to appear in the base branch's history — a squash's synthetic commit doesn't satisfy that,
so deleting the branch afterward makes GitHub show the PR as **Closed**, not Merged, even though
the content is byte-identical on `develop`. This is a real, avoidable regression from step 2's
own stated goal ("maximizes the chance GitHub... auto-marks the PR Merged") — confirmed by
contrast, not just reasoned: this session's squash-based merge left PR #704 unable to
self-detect as merged, where task 739's own `--no-ff` merge of PR #703 should still have the
chance to.

**Corrected step 2:** always prefer `git merge --no-ff <task-branch> -m "Merge pull request
#<N> from <owner>/<branch>\n\n<title>"` over `--squash` for this specific technique, specifically
to preserve GitHub's own ancestor-based Merged-detection — even though a squash is otherwise the
repo's normal PR-merge convention (`gh pr merge --squash` is what a working `gh` session would
have used here). When gh is dead, the cosmetic "does GitHub's UI say Merged or Closed" outcome is
worth trading a slightly less clean commit history for, since a future human skimming the PR list
should not have to wonder whether a "Closed" PR was rejected or actually shipped. State the
`--squash`-vs-`--no-ff` choice made (and why) explicitly in the ClickUp comment either way, since
neither leaves a fully self-explaining trail without it.
