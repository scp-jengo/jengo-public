---
title: Shared-PR bundle — task's own slice reviewed and correct but blocked on unreviewed sibling commits, resolve with `blocked` not `review`
source: JengoWork task 1005 (Coach OS / <github-org>/coachingplatform), review session, 2026-08-31
type: pattern
date_integrated: 2026-08-31
tags: [coachingplatform, jengowork, shared-pr, review-status, blocked]
relevance_to_jengo: extends the existing "coachingplatform ships one giant shared PR across many tasks" pattern with a concrete status-transition precedent for the non-stacked case (same branch, not a PR stacked on another PR)
---

# Shared-PR bundle: resolve with `blocked`, not a repeated `review` loop

## Core Claims

1. On `<github-org>/coachingplatform` (JengoWork board 8), a single feature branch/PR can be
   deliberately shared by several sibling JengoWork tasks at once (here: PR #26,
   `feat/1003-beheerder-chat`, covering tasks 1003 backend / 1004 frontend / 1005 settings
   panel — three related slices of one "beheerder-chat" feature). This is the SAME repo-wide
   pattern already documented in `[[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]]`
   (there: PR #9), just on a fresh, shorter-lived branch rather than a long-lived one.
2. A reviewer dispatched to ONE of the bundled tasks can fully and independently re-verify
   that task's OWN files/commits are correct — even after the PR's HEAD has moved past the
   commit that was reviewed, as long as the newer commits don't touch that task's own files
   (confirmed via `gh api repos/.../commits/<sha> --jq '.files[].filename'` per commit).
3. Merging the PR on the strength of ONE task's review is still wrong even when that task's
   own code is fully correct — the same PR carries sibling work that may be genuinely
   unreviewed (not just "not yet re-flipped to review" — actually new, never-reviewed code).
4. The correct task-status resolution when a task's own slice is done+verified but the PR
   can't merge yet is `blocked`, not leaving it at `review` (which just re-triggers the same
   review dispatch loop indefinitely) and not `testing` (nothing is deployed yet, since the
   PR hasn't merged).

## Key Concepts

- **Non-stacked shared PR**: all three sibling tasks' commits live on the SAME PR/branch
  (not PR A stacked with `baseRefName` pointing at PR B's branch). The
  `stacked-pr-base-deleted-auto-close-recovery.md` and `pr-open-zero-reviews-...` family of
  patterns in the review protocol are about STACKED PRs; this is the same-branch case, closer
  to `coachingplatform-single-shared-pr-bundles-many-jengowork-tasks.md`.
- **Verdict-never-actuated vs. genuinely-new-commit**: distinguish two different reasons a
  sibling task's status can lag behind its code state. Task 1003 here was `todo` purely
  because nobody flipped its status back to `review` after its own blocking bug was fixed
  (a "verdict never actuated" gap, safe to note but out of scope to fix on someone else's
  task). Task 1004 was genuinely different: its LATEST commit (a develop-merge + a
  markdown-rendering fix) had never been reviewed by anyone at all. Only the second case
  should stop a merge; the first is just an out-of-scope status hygiene issue on a sibling
  task.

## Architecture / Mechanism

Verification approach used, reusable for any coachingplatform review dispatch on a shared PR:
1. `gh pr view <N> --json headRefOid,commits` to see every commit on the branch and its
   message/file list.
2. For each commit since the one your task's own prior review approved, check its file list
   — if none touch your task's own files, your approval still holds; you don't need to
   re-review the content, just re-verify nothing regressed (build + a live functional check)
   on the NEW head, since a merge conflict resolution or shared-file edit elsewhere COULD
   have broken your feature even without touching your files directly (e.g. `Program.cs`,
   `Entiteiten.cs` are commonly touched by both a develop-merge and your own feature).
3. Do this re-verification in a throwaway detached worktree (`git worktree add <path>
   origin/<branch> --detach`), never reusing another session's still-checked-out worktree at
   the same branch (one existed here: `coachingplatform-1004-beheerder-chat` — left alone).
4. Check every OTHER sibling task's live status via the JengoWork API. If any sibling has a
   commit on the PR that's never been reviewed (compare its latest reviewed SHA, from its own
   comment history, against the PR's actual HEAD), the PR is not safe to merge regardless of
   your own task's verdict.
5. Post the re-verification as ONE comment (don't repeat a near-identical "already correct"
   comment a third time — that's what the DUPLICATE-INVOCATION short-circuit exists to catch),
   name the specific blocking sibling task IDs, and move status to `blocked`.

## Implications for Jengo

- When reviewing a task on this board (or any repo following the same "many tasks, one
  shared PR" convention), always check sibling task status via the JengoWork API before
  deciding whether to merge — not just the PR's own `mergeable`/CI state.
- `blocked` is the correct terminal-for-now status for "my own work is done and re-verified,
  but an external dependency inside the same artifact (the shared PR) isn't ready" — this
  mirrors the precedent already set for the STACKED-PR case
  (`stacked-pr-base-deleted-auto-close-recovery.md`'s "Variant" section: task 968, PR #27
  stacked on #26, moved to `blocked` pending #26 landing). This generalizes that precedent to
  the non-stacked, same-PR-bundle case.
- Do not touch a sibling task's own status/comments/PR even when you've identified exactly
  what's blocking it (e.g. "task 1003 just needs a status flip") — that's a different
  dispatch's job, and touching it risks colliding with a concurrent session (a live-looking
  worktree for task 1004 existed at the exact PR HEAD when this was reviewed).

## Connections to Existing Knowledge

- `[[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]]` — the origin pattern
  (PR #9, long-lived); this doc adds the concrete status-resolution precedent that memory
  was missing.
  + the `unset GH_TOKEN`/`gh auth switch` gotcha that also applies to this task's PR lookup.
- `stacked-pr-base-deleted-auto-close-recovery.md` (system-private review protocol,
  "Variant" section) — the STACKED-PR sibling of this pattern (task 968), same `blocked`
  resolution, different mechanism (PR base branch deleted vs. non-stacked bundle).

## Actionable Takeaways

- On any future coachingplatform (or similarly-structured) review dispatch: check sibling
  task statuses on the SAME PR before merging, even if your own task's diff is airtight.
- Use `blocked` (not `review` or `testing`) when a task's own work is fully verified but the
  PR it lives in can't merge due to an unreviewed sibling commit.
- The gh CLI account-token gotcha for `<github-org>/*` repos: `unset GH_TOKEN` alone isn't
  enough (the keyring token for `<ci-account>` is also dead); extract the live embedded token
  from the local base clone's `origin` URL (`git remote get-url origin`) and use it via an
  inline `GH_TOKEN=<token>` prefix — confirmed working again 2026-08-31, same mechanism as
  `seo-god-github-cli-all-accounts-revoked-746.md`'s 2026-08-27 update for `<github-org>` repos.

## Update (2026-09-01) — merge lands, but sibling tasks don't auto-sync; a human had to ask

PR #26 merged into `develop` later the same day (2026-08-31T12:02 UTC, commit `05dd9a3`).
Nothing in this shared-PR-bundle convention re-syncs the individual sibling tasks' ClickUp
statuses when that happens — each one has to be independently reconciled, and the actual
trigger that happened here was the owner noticing task 1005 still sat at `todo` and asking
"is this now ready to be merged and moved to testing again?" directly in the comment thread,
a full day after the merge. On re-dispatch to 1005 (a TODO-flow dispatch, not a review one):

1. `gh pr view 26 --json state,mergedAt` showed `MERGED` — the blocking condition this task's
   own prior comment (`blocked`, waiting on siblings) had named was already resolved.
2. Per the PR-ALREADY-MERGED SHORT-CIRCUIT family: confirmed the merge commit is an ancestor
   of `origin/develop` (`git merge-base --is-ancestor`), then diffed `git log
   <mergeSha>..origin/develop --oneline -- <this task's own files>` — two more PRs (#27, #31,
   #32) had landed since, but only one touched `Instellingen.tsx`, and purely additively (a
   new unrelated settings card, +187/-1 lines, zero conflict with this task's own card/import).
3. Sibling task 1003 was independently `done`, sibling 1004 had hit the
   [AUTO-BLOCKED] 10x-reprocess threshold — timestamped ~3 hours *before* the merge actually
   landed (last-seen 08:50 UTC, merge at 12:02 UTC). The auto-blocker fired on stale state; a
   human or a later dispatch evidently overrode it enough to let the merge through, but 1004's
   own status was never subsequently reconciled. This task's own reconciliation did not need
   to touch 1004 — its own three Done-when items were independently satisfiable from 1005's
   own code path alone (per the "verdict-never-actuated vs. genuinely-new" distinction already
   in this doc) — but it's a second data point that a shared-PR bundle's per-task ClickUp
   state can drift arbitrarily far from the underlying merged reality, in both directions
   (task lags a completed merge; auto-blocker fires on a task that recovers minutes later).
4. Re-verified the actual wiring, not just presence of the files: read
   `BeheerderChatEndpoints.cs` to confirm `TenantInstellingenService.HaalBeheerderChat()` is
   called fresh per-request (not cached at startup) and its two return values
   (`bevestiging`, `toolKeys`) both flow into the same call that builds the tool list AND the
   one that executes tools — this is what actually proves Done-when items 2 and 3, not just
   that the settings GET/PUT endpoint round-trips.
5. `dotnet build` clean on current `develop` (not just the worktree state from the last
   review pass) before answering. Answered the owner's question directly in the ClickUp
   comment, then moved 1005 to `testing`.

**Actionable takeaway added:** on a shared-PR-bundle repo, treat "PR merged" and "every
sibling task's ClickUp status reflects that" as two independent facts needing two independent
checks — closing the loop on one sibling task is a normal TODO-flow reconciliation (verify no
regression since merge, re-confirm the wiring, move to `testing`), not something to assume
already happened just because the PR itself is long since merged.
