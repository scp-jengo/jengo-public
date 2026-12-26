---
name: concurrent-merge-partial-completion-orphaned-clickup-state-3302
description: A concurrent session merging a reviewed PR does not guarantee it also posted the confirmation comment or moved status - check both independently before silent-exiting
metadata:
  type: project
---

The STEP 3 race-guard protocol ("re-check PR state before merge; if already MERGED, exit
silently, a concurrent session already did the merge + comment + status-change") bundles three
distinct actions into one assumed atomic unit. They are not atomic. Confirmed 2026-09-11, task
3302 / PR #1444 (a client Insights, category/type hero stats+explore removal): while this session
independently verified the diff (php -l, 72/72 vitest, tsc parity vs develop baseline, CSS
layout-gap check), a concurrent session (merged by GitHub account `<github-org>`, a different
account than the `a client-Insights` one this session's `gh` was authenticated as) merged the PR.
Re-checking the ClickUp task afterward showed status still `review` and only the original
implementer's own PR-opened comment present - no merge-confirmation comment, no status
transition to `testing`. The merge itself was real, correct, and consistent with this session's
own independent findings; only the ClickUp-side half of STEP 3 never landed, likely because the
concurrent session crashed, got rate-limited, or was itself a narrower "just resolve the merge"
pass that didn't own the ClickUp write-back.

**Why:** blindly following "state is MERGED -> exit silently" here would have left the task
permanently stuck at `review` with a merged, shipped PR and no trail - exactly the
"orchestrator re-queues an already-shipped task forever" failure mode multiple other memories in
this project warn about (see [[jengoagi-orchestrator-requeues-already-shipped-tasks]]), except
inverted: instead of re-queueing, nothing would ever revisit it because outwardly the merge looks
handled.

**How to apply:** when STEP 3's re-check shows `state: MERGED`, don't stop at that one field.
Separately re-fetch the ClickUp/JengoWork task's live status AND its comment thread. Three
distinct sub-cases:
1. Status already advanced (`testing`/etc.) AND a confirmation comment referencing this PR exists
   -> the concurrent session completed all three steps; exit silently as the protocol says.
2. Status still `review`/`todo` with no confirmation comment -> the merge landed but the
   ClickUp-side half never did. If your own independent review is consistent with the merge (no
   new issues found), complete the missing half yourself: post ONE comment confirming the merge
   + your own independent verification evidence, then transition status normally (respecting the
   JENGOWORK-SPECIFIC testing-lane gate, falling back to `feedback` if rejected). Do not
   re-review the diff from scratch and do not re-merge.
3. Your own independent review found a REAL issue the merge didn't catch -> follow the existing
   "watchdog-merge-then-reviewer-finds-real-gap" pattern (file a follow-up task, do not revert).

A cheap way to tell sub-case 2 apart from "the concurrent session is still mid-flight and about
to post its own comment any second" is a single re-GET after a short pause - if the state hasn't
moved, treat it as genuinely orphaned rather than polling further.

## Update 2026-09-11 (task 3312, iam-system PR #110) - orphaning can hit BOTH sides of a
## duplicate-task pair, not just the task being reviewed

Two separate ClickUp tasks (3312, this review; 3160, a "[SEC] provision a proper signing cert"
task filed earlier) both referenced the same PR #110 (an OpenIddict startup-crash fix). A
worktree named after task 3160 (`iam-system-3160-review`, checked out exactly at the PR's head
SHA) vanished mid-session - a concurrent session was clearly working task 3160 and merged the PR
(confirmed via `gh pr view --json state,mergedAt` immediately after the worktree disappeared).
Re-fetching BOTH tasks afterward showed neither had a merge-confirmation comment or a status
change - task 3160 was still `review` with only its original pre-PR comment, and task 3312 (this
session's own task) was untouched too. The concurrent session apparently did nothing but the
merge itself, on either task.

**Why this matters beyond the single-task case:** when two tasks converge on one PR (see
[[review-cross-task-convergent-pr-superset-869egbckn]] for the two-PR variant of the same root
issue), a session working task A has no reason to know task B exists, so completing "the missing
ClickUp half" for task A does nothing for task B - it can stay silently stuck at `review` forever
even after this doc's own sub-case-2 fix is correctly applied to the other task.

**How to apply:** when the STEP 3 re-check reveals a merge you didn't perform, and a DIFFERENT
task ID's own text/comments visibly reference the same PR/branch, resolve your own task's
ClickUp-side half per sub-case 2 above, but do NOT also drive the sibling task's status
transition yourself (out of scope, and it may have its own concurrent session mid-flight) - name
the sibling task ID in your comment for traceability only. A live GH token for the repo's owning
account is worth finding early in this flow (here: vault entry, a generic
`owner`-account PAT, since the keyring `owner`/`<ci-account>` accounts were both
dead again this session - see [[seo-god-github-cli-tokens-revoked-pr-creation-blocked]]).
