---
name: sinema-branch-reconciliation-3395-wrong-head-pr-masks-real-fix
description: Task 3395 (Sinema, 3 flagged branches) - 2 were the usual squash-merge false positive, but the 3rd had a genuinely real unmerged fix masked by an existing PR opened from the wrong head branch (empty diff)
metadata:
  type: project
---

Task 3395 flagged 3 branches on `<github-org>/sinema` as ahead of `develop` with no open PR. Resolved
directly in the BACKLOG session per the established pattern
([[backlog-reconcile-ticket-vs-code-execute-directly-not-spec-3004]],
[[branch-reconciliation-resolved-inline-backlog-plus-cherry-pick-obsolescence-3171]]): investigate
each branch, execute the decision, one consolidating comment, move straight past `refined`.

## 2/3 were the usual squash-merge false positive

`feat/3151-generation-approval` (PR #44) and `feat/agent-production-sessions` (PR #43) were both
already MERGED, and `git merge-base --is-ancestor <mergeCommitOid> origin/develop` confirmed both
merge commits are ancestors of develop. The branches still showed "ahead" because their own
pre-merge commits are never literal ancestors after a squash/regular merge - the content is there,
the branch's own commit objects aren't. Deleted both.

## New variant: a broken PR (wrong head branch) can hide a genuinely real unmerged fix

`task/3185-approved-prompt-provenance` looked like it might be a 3rd instance of the same false
positive - a PR existed (`#46`, titled after the same task number) - but it wasn't. PR #46's head
was `main`, not `task/3185-approved-prompt-provenance`. `main` at that point was just a
"Release: merge develop into main" commit with zero net diff against develop, so PR #46 showed
**zero changed files** - a structurally empty PR that nonetheless carried the right-sounding title.
The actual fix commit (`f86f154`, a real 3-file diff with 2 new tests) lived ONLY on
`task/3185-approved-prompt-provenance`, was not an ancestor of `main` or `develop`, and was at real
risk of being silently deleted as a "false positive" if this PR's existence had been trusted at
face value.

**Detection method that catches this:** don't stop at "a PR with a matching name/number exists" -
check `gh pr view <n> --json headRefName,baseRefName` and `gh pr diff <n> --name-only`. An
open PR with an empty diff (or a `headRefName` that doesn't match the flagged branch at all) is not
evidence the branch's content is covered - verify the flagged branch's own unique commits
(`git log origin/develop..origin/<branch>`) are independently reachable from *some* ref that's
actually going to land, not just that a same-numbered PR object exists.

**Resolution:** closed the broken PR (explaining why in a PR comment: wrong head, empty diff),
then opened a correct PR (`#49`) from the actual branch. Branch was already 0 commits behind
develop, so no rebase/conflict resolution was needed - re-ran the test suite on the branch (212/212
pass, matching the fix commit's own message) before opening the PR, since a stale claim of "tests
pass" from a commit message is not itself verification.

## Status routing: `review`, not `testing` - because a fix genuinely needs review here

Earlier branch-reconciliation precedents (3004, 3391, jengo-agi 3171 partially) moved straight to
`testing` because *nothing* remained for a human to review - every branch was either a pure
doc/config reconciliation or a pre-existing merged PR. This task is different: PR #49 is a REAL,
unreviewed code change about to land on develop. Moving this one to `testing` would have skipped
the one review step that still has genuine value. Rule of thumb: `testing` when reconciliation
closes out with nothing left to review; `review` when reconciliation produces or surfaces a PR that
still needs a human's eyes before merging. Hit the `review`-lane score gate exactly like task 3171's
`implementation_confidence` finding - same repair-then-retry-once procedure applied.

See [[backlog-reconcile-ticket-vs-code-execute-directly-not-spec-3004]] and
[[branch-reconciliation-resolved-inline-backlog-plus-cherry-pick-obsolescence-3171]] for the base
pattern this task extends.
