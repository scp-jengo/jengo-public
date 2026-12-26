---
title: A stacked PR can show MERGED while its content never reached main (tier-repo Fase 2, task 5353)
source: task 5353 audit of the four jengo-*-owner tier repos, 2026-10-15
type: pattern
date_integrated: 2026-10-15
tags: [git, github, stacked-prs, merge-order, tier-repos, shared-account, audit]
relevance_to_jengo: Fase 2 of the tier-repo consolidation was split into stacked PRs and merged by the shared <github-org> account; two of them are MERGED on GitHub but missing from main.
---

# A stacked PR can show MERGED while its content never reached main

## What happened

Task 5353 (Fase 2 of the identity/system/knowledge/world tier-repo consolidation) used stacked PRs:
parent #5 (`base=main`) and child #6 (`base=<parent's feature branch>`). The parent merged into `main`
at 13:57 UTC; the child merged 11 minutes later into the feature branch, which had already been
merged. GitHub shows both as MERGED. The child's content (anomaly-layer.ps1 fix, closed ledger; for
knowledge: 18 files of restored content, ~2,200 lines) is not on `main`. Same for knowledge #5 and the
still-open world #3 (its base was a merged branch, so merging it would also have landed nowhere).

## Core claims

1. `state == MERGED` only means "merged into the PR's own base". For a stacked PR, check `baseRefName`.
2. GitHub retargets a child to the parent's base only when the parent branch is deleted at merge
   time. These repos keep the feature branches, so no retarget happened.
3. A merge by the shared `<github-org>` account is not evidence of a human decision. System #5 was merged
   14 minutes after an agent review note asked the owner to confirm, with no comment and no review.
   Its sign-off doc on main says "APPROVED by the owner", and no record of that exists on the task.

## Detection (read-only, ~1 call per PR)

    gh api repos/<o>/<r>/compare/main...<mergeCommitSha> --jq '"\(.status) ahead=\(.ahead_by)"'

`behind`/`identical` = contained in main. `ahead`/`diverged` = not on main. Then confirm with one
distinctive line from the PR on main (`grep -F`). `compare/<base>...<sha>` file list shows what is stranded.
Also list merged PRs with `baseRefName != main`.

## Recovery without touching the originals

Fresh clone, branch off `origin/main`, `git cherry-pick -n <stranded commit>` (one commit per child, not the
merge commit), drop anything main already covers (here: older credential-scrub commits superseded by the
5368 scrub), secret-scan the added lines, push, PR to `main`. Left out on purpose: deletions
(`.gitkeep`) when the dispatch says no deletions without approval.

## Prevention

- Merge a stack bottom-up and retarget the child to `main` (`gh api -X PATCH repos/<o>/<r>/pulls/<n> -f base=main`)
  BEFORE or immediately after merging the parent. Or delete the parent branch at merge so GitHub retargets.
- After any stacked merge, run the compare check above on every merge SHA before reporting "all merged".
- Treat "approved on <date>" inside a PR body or a docs file as a claim, not a record. Look for the
  approval on the task. If it is absent, ask for confirmation and say that the merge already happened.

## Connections

- `git-fetch-two-refs-fetch-head-is-first-ref.md`, `taskmanager-5263-epic-autocascade-pr309-notice-only-feedback-abc-open.md` (other "PR looks done, is not" cases)
- Related tickets: 5365 source of truth, 4989 central repos
- Rule 4 in `rules/zero-tolerance.md` (agent status ceiling) was changed by the same unreviewed merge
