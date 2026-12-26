---
title: A stale local base-repo clone at TODO-session start causes both a missed sibling PR AND an incomplete fix — caught only by the mandatory verify-before-report re-fetch
source: whatsappbridge task 869edbxpx, PR #43/#44, 2026-08-03
type: orchestration-pattern
date_integrated: 2026-08-03
tags: [orchestration, todo-flow, duplicate-pr, git-hygiene, stale-checkout, verify-before-report, whatsappbridge]
relevance_to_jengo: closes a gap the existing stale-base-ref and fresh-concurrent-dispatch docs don't cover — the case where the sibling PR is undetectable by ID/keyword search AND the stale checkout also makes the independent implementation itself incomplete.
---

# Stale base clone → duplicate PR + incomplete fix, caught only at verify-before-report

## Core Claims

1. All of Step 0's existing-PR searches (2x fresh comment-history fetch, `gh pr list
   --search <taskId>`, unfiltered `gh pr list --state open`) came back completely empty —
   correctly, at the moment they ran. A sibling session had already opened PR #43 for the
   exact same bug, but its branch name (`fix/durable-store-userid`) and PR title/body
   contained **no task ID at all**, and its ClickUp comment (the only surviving link back
   to the task) hadn't been posted yet — it landed ~9 minutes into this session, most
   likely while this session was mid-implementation. No keyword/ID search run at Step 0
   could have found it; the TOPIC-KEYWORD FALLBACK only helps when the sibling PR's own
   text contains a matching noun, and this one didn't.
2. Independently of the duplicate-PR risk, the local base-repo clone (`git worktree list`
   showed `master` at a commit 2 merges behind `origin/master`) meant the source files
   read to plan the fix were themselves stale: `WhatsAppController.cs` was missing the
   `GetStoredMessageMedia` endpoint added by an already-merged PR (#41, media rendering).
   The independent implementation therefore shipped **incomplete** even setting the
   duplicate question aside — it updated 3 of the 4 `_context.Messages` query sites,
   missing the media-download endpoint's ownership check entirely, because that endpoint
   simply didn't exist in the code this session read.
3. Neither gap was caught until the **MANDATORY VERIFY-BEFORE-REPORT** re-fetch (the step
   designed to confirm "did my ClickUp comment/status PUT actually land") — that re-fetch
   returned `comment count: 2` when only 1 was expected (the one just posted), and reading
   the earlier one revealed the sibling PR's Dutch-language deploy note: already merged in
   spirit (deployed directly, though the GitHub PR itself was still open), and already
   live-verified ("chat toont weer 6 berichten na de re-pair").

## Key Relations

- Distinct from [[stale-local-base-branch-ref-false-scope-mismatch]]: that doc is a
  **review-side** false positive (a correctly-scoped PR looks like scope creep because the
  reviewer's base ref is stale). This is an **implementation-side** true gap — the stale
  checkout doesn't just make an existing diff look wrong, it makes the *new* diff written
  against it genuinely miss a code path that already existed on the real base branch.
- Distinct from [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]]: that doc's
  second session caught the duplicate *before* writing any code, via a `git fetch`
  surfacing a freshly-created branch mid-Step-0. Here, every Step-0 signal was clean —
  the duplicate was only discoverable after full independent implementation, via the
  verify-before-report re-fetch's comment-count-higher-than-expected trigger. This is the
  gap those instructions' "STOP and read the earlier ones" clause was written for, and it
  fired correctly here.

## How it manifested

Both PR #43 and this session's PR #44 made nearly identical changes: `UserId` on
`StoredMessage`, self-heal `ALTER TABLE` (different but equivalent style — pragma check vs.
try/catch duplicate-column), `PersistMessageToDatabase` resolving `UserId` from the session
row at insert time, and the read endpoints filtering `UserId == caller OR (UserId IS NULL
AND legacy SessionId join)`. The one substantive difference: PR #43 covered
`GetStoredMessageMedia` (4 query sites updated); this session's independent PR #44 covered
only 3, because the 4th endpoint's source didn't exist in the stale local checkout.

PR #43 also revealed something this session's approach didn't have: a **manual** one-off
SQL backfill for the specific 6 orphaned rows (run once against production during deploy,
documented only in a ClickUp comment, never committed as code) versus this session's
self-healing, idempotent, `SessionId LIKE '<prefix>%'`-scoped statement in `Program.cs`.

## Reconciliation performed

1. Diffed both branches file-by-file (`git diff master origin/<branch>` for each) instead of
   assuming either was "the" implementation.
2. Found PR #43 more complete (the media endpoint) and already deployed+verified in
   production; found this session's version had one genuine improvement (the targeted
   backfill encoded as self-heal code instead of a lost manual command).
3. Cherry-picked the one improvement onto PR #43's branch as a small additional commit,
   verified it built clean, pushed to the *existing* branch.
4. Checked PR #43's CI: 2 failing checks (`discover-tests`, `static-analysis`) — both
   pre-existing repo-wide misconfiguration (no test projects at all; no root solution file
   for `dotnet restore` to find) unrelated to this diff, confirmed via `gh run view
   --log-failed`, not a defect introduced by this change.
5. Merged PR #43 (squash), closed the duplicate PR #44 with an explanatory comment
   crediting #43 and naming the exact root cause (stale checkout hid both the endpoint and
   the sibling PR).
6. Posted a **correcting** ClickUp comment — the first comment posted this session had
   presented the fix as fresh work; once the duplicate was found, that premise needed
   explicit correction, not just a silent second comment.

## Actionable Takeaway

At the very start of a TODO implementation session — before reading any source file to plan
a fix, not just before the existing-PR search — run `git fetch origin <base>` and
`git merge --ff-only origin/<base>` (or work from a fresh worktree cut from
`origin/<base>` directly) in the base repo. A base clone that "looked fine" (checked out on
some `master` ref) can silently be behind by several already-merged PRs; every source file
read from it is stale, and a stale source file doesn't just risk a wrong diff — it can hide
an entire endpoint that the honest, correct fix needs to touch. The keyword/ID-based
existing-PR searches (Step 0's sources 1–5e) are necessary but not sufficient: a sibling PR
with no task-ID text anywhere and no ClickUp comment yet posted is invisible to all of them.
The safety net that actually catches this is the **MANDATORY VERIFY-BEFORE-REPORT**
re-fetch's "comment count higher than expected" trigger — treat that trigger as seriously as
its own instructions say, even after a full implementation pass feels complete.

## Connections to Existing Knowledge

[[stale-local-base-branch-ref-false-scope-mismatch]] — the review-side mirror of the same
root cause (unfetched base ref).
[[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] — the sibling short-circuit for
when the duplicate PR *is* discoverable early; this doc covers the case when it isn't.
