---
title: A branch's "ahead" commits can be SUPERSEDE, not real unmerged work — check the follow-up PR's own admission
source: JengoWork task 3747, jengo-live-meeting, 2026-09-19
type: pattern
date_integrated: 2026-09-19
tags: [branch-reconciliation, git, github-api, clickup-refinement, <github-org>]
relevance_to_jengo: prevents mis-scoping a genuinely-superseded branch as a "merge this" case in the branch-reconciliation shortcut
---

# A branch's "ahead" commits can be SUPERSEDE, not real unmerged work

## Core Claims

1. On `<github-org>/jengo-live-meeting`, task 3747's scan flagged `feature/recording-consent` as
   "2 ahead / 0 behind" of develop with no open PR — the classic "decide merge/supersede/
   abandon" case the reconciliation task template expects a human-style judgment call on.
2. The branch's own feature (recording consent) was already merged via PR #22. The 2 "ahead"
   commits were a *different*, later change (a deploy-secrets-from-vault fix, PR #25) that got
   merged into this now-dead branch instead of develop — a base-branch mistake.
3. Proof this was superseded, not lost work: the same author opened a follow-up PR (#27,
   `fix/vault-credentials-to-develop` → develop) whose own body states the mistake outright:
   "I opened #25 against feature/recording-consent... that stack had already merged into
   develop, so merging #25 into it changed nothing that deploys... My mistake in choosing the
   base." PR #27 redid the identical work correctly and was merged; a later PR (#31) refined it
   further.
4. A file-by-file diff (`git diff origin/feature/recording-consent origin/develop -- <file>`
   for every file the "ahead" commits touched) confirmed every one already exists on develop in
   an equal-or-more-evolved state — no unique content would be lost by deleting the branch.

## Key Concepts

- A raw ahead/behind count (or a GitHub compare link) only tells you commits differ — it says
  nothing about whether that content is *wanted* work or a dead end. Reading the commit
  messages and, crucially, any **follow-up PR that targeches the correct base**, can turn an
  apparent "2 commits at risk of being lost" into a confirmed SUPERSEDE with zero investigation
  risk, because the follow-up PR's own author-written rationale states the mistake plainly.
- This is a stronger signal than an independent code-diff alone: the fork's *own participant*
  already diagnosed and fixed the fork, in writing, in the PR body — reading that costs one
  `gh pr view --json body` call.

## Implications for Jengo

When a branch-reconciliation task's flagged branch has "ahead" commits with no open PR, before
defaulting to "merge it" (the seemingly obvious reading of a merge/supersede/abandon prompt),
check:
1. Does the branch's *original* purpose already have a merged PR? (grep PR list for the
   branch name as `headRefName` with state MERGED, ignoring PRs based on other branches.)
2. Are the extra/ahead commits about something unrelated to the branch's name/purpose? That's
   a signal they were opportunistically piggy-backed via a base-branch mistake.
3. Search open/merged/closed PRs whose body mentions the ahead commits' subject matter — a
   correcting follow-up PR, if one exists, usually says so directly.
If all three check out, it's SUPERSEDE: cite the equivalent commit(s)/PR on the base branch,
confirm via diff that nothing unique remains, then delete — no merge/rebase needed.

## Side finding: GitHub access for org-owned repos

Org-owned repos (this one included) can reject the ambient `GH_TOKEN` (scoped to another account,
so `gh repo view` fails with "Could not resolve to a Repository") and the git remote's
embedded HTTPS token can also go stale (401 "Password authentication is not supported"). Two
working fallbacks:
- `gh` / `gh api` calls: take the account's PAT from the vault and `export GH_TOKEN=<token>`.
- `git fetch`/`git push`: use a pre-configured SSH host alias for that account, no vault call
  needed, e.g. `git push git@<ssh-alias>:<org>/<repo>.git --delete <branch>`.

## Connections to Existing Knowledge

- `branch-reconciliation-verified-safe-cleanup-direct-backlog-execution-3628.md` — the shortcut
  this session executed; this doc adds the SUPERSEDE-via-misdirected-fix sub-case for the one
  branch that didn't fit the pure "already merged" list.
- `branch-reconciliation-default-branch-vs-actual-merge-trunk-mismatch-3748.md` — same-day
  sibling finding on a different repo (`jengo-cloud-workspace`): `defaultBranchRef` there was
  `main` but PRs targeted `develop`. This repo shows the identical mismatch (`defaultBranchRef`
  = `master`, but every PR's `baseRefName` = `develop`) — second confirmed occurrence, corroborates
  rather than changes that doc's guidance (spot-check `baseRefName`, don't trust `default_branch`).
- `simple-translation-manager-cross-fork-pr-<github-org>-fork-3520.md` — prior confirmation of the
  <github-org> SSH alias pattern, extended here from a fork-PR use case to plain fetch/push/delete.

## Actionable Takeaways

- Before writing "merge" as the default disposition for an "ahead, no PR" branch, spend one
  `gh pr view` call checking whether a later PR's body already confesses to a base-branch
  mistake involving this branch — it can turn a merge decision into a zero-risk delete.
- For any <github-org>-owned repo needing GitHub write access: vault for token-based `gh`
  calls, `user@example.com<github-org>` SSH alias for git fetch/push — no need to hunt for either
  again.
