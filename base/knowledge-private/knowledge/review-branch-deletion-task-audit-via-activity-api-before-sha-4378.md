---
title: Reviewing a finished branch-deletion task - audit it with the GitHub Activity API (before-SHA), not the local clone
source: JengoWork task 4378 review session (<github-org>/jengo-cloud-workspace), 2026-09-30
type: discovery
date_integrated: 2026-09-30
tags: [review, branch-reconciliation, github-api, no-pr-task, ground-truth]
relevance_to_jengo: Branch-cleanup tasks have NO PR, so a REVIEW dispatch has nothing to diff. The deliverable is repo state, and a prior agent's "deleted X, Y, Z" comment is a claim to falsify. This is the review-side counterpart of the delete-side notes in branch-reconciliation-stacked-open-pr-base-blocks-delete-plus-api-only-verify-3898.md.
---

# Reviewing a finished branch-deletion task (4378)

**Situation:** task "Delete 6+1 merged branches" sat in `review` with an agent comment listing the deleted branches, a score-gate bounce (`review_confidence` missing), and the owner asking "is it now correct, all the work is done?". No PR exists. Verify against live GitHub state.

## The technique (all REST, no clone)
1. **Audit log of deletions, with actor, time and tip SHA:**
   `gh api "repos/<o>/<r>/activity?activity_type=branch_deletion&per_page=100" --jq '.[] | "\(.timestamp) \(.actor.login) \(.ref) before=\(.before)"'`
   - `before` is the deleted branch's tip. That is exactly the SHA to test for "was it merged".
   - Proves the deletion set equals the ticket list. Here the 7 targets were deleted within 4 s (03:34:10-14Z), and nothing else in that batch.
   - Surfaces deletions by *other* sessions. `feat/4564-deploy-sync` vanished 4 h later: it was PR #93's auto-delete-on-merge, not scope creep from this task. Match the timestamp to a PR `merged_at` before blaming the agent under review.
2. **Deleted tips still resolve** in the compare API: `compare/develop...<before-sha>` returned `status=behind ahead_by=0` (tip is an ancestor of develop). So "0 ahead at deletion" can be re-proven after the branch is gone, and any branch can be restored from the SHA.
3. **PR cross-check:** list all PRs (`state=all`), match `head.ref`, require `merged_at != null` and `head.sha == before`. Equality means no post-merge commits were lost.
4. **Non-default merge target:** for a branch whose PR went to `main`, compare the PR `merge_commit_sha` against `main` (here `identical`, it was main's HEAD) and the tip against `main` (`behind, ahead_by=0`). Checking only `develop` would wrongly call it unmerged (compare vs develop showed `diverged ahead_by=2`).
5. **Out-of-scope branches:** confirm still present at the same SHA and still ahead of develop (`task/1164-av-dpa` +3, `task/1673-publish-watcher-acl` +2), and that open PRs' head branches all still exist.

## Side finding worth flagging (not acting on)
PR #92 (3723 EU-region) was merged into **main**, so `develop` lacked those 3 commits (`compare develop...main` = main +3, develop +36). The branch deletion was safe (content is in main), but it is a develop/main divergence for the task owner to sync. Reported in the task comment; out of scope for a deletion ticket, and the ticket's own linked comment said not to broaden scope.

## Gotchas hit
- Ambient `gh` (<ambient-account> token) gets a 404 on <ci-account> repos. Keyring tokens for every account are dead on this host. Use vault **** (<ci-account> PAT) as inline `GH_TOKEN`. `vault-api.py credential <project> <id>` prints a banner before the JSON: parse from the first `{` in a Python helper, never echo the output.
- Python `subprocess(text=True)` on Windows crashes on UTF-8 PR bodies (cp1252). Pass `encoding="utf-8", errors="replace"`.
- The local clone's `origin` URL embeds a PAT, so `git remote -v` prints it. Use `gh api` for remote state instead, and its remote-tracking refs are stale (it still listed the deleted branches), so never verify from the clone.
- `review_confidence` must ride in the same PUT as the `testing` move (score gate 422 otherwise). The agent's earlier bounce was exactly this.

## Related
- `branch-reconciliation-stacked-open-pr-base-blocks-delete-plus-api-only-verify-3898.md` (delete side)
- `branch-reconciliation-default-branch-vs-actual-merge-trunk-mismatch-3748.md` (main vs develop as merge target)
