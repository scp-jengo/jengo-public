---
title: Complementary sibling PR merges mid-review, fixing a different layer of the same bug
source: task 869ehd33r (a client Insights, PR #962), 2026-08-12
type: pattern
date_integrated: 2026-08-12
tags: [code-review, merge-conflict, a client-platform, wordpress-sync, sibling-pr]
relevance_to_jengo: recurring review-time trap in a codebase with fast-moving sibling PRs on the same feature area
---

# Complementary sibling PR merges mid-review, fixing a different layer of the same bug

## Core Claim

When a review starts on a PR that fixes one mechanism behind a reported bug, and a
DIFFERENT sibling PR (different task, different branch) merges to develop mid-review
fixing a DIFFERENT mechanism behind the *same* reported bug, the resulting merge
conflict can look alarming (`mergeStateStatus: CONFLICTING`) while being both
mechanical to resolve AND requiring real analysis to confirm the two fixes are
complementary, not redundant or contradictory.

## What Happened

Task 869ehd33r: "starring a different main image on a category/type doesn't show up
as a change in the sync screen, and the direction label is wrong." PR #962's own
diagnosis: `CompareTypesAsync`'s direction logic compared `type.UpdatedAt` against
WordPress's own `post_modified`, which `wp_update_post()` bumps on every push
(including the push applying the very edit being compared) — so a just-synced change
was misclassified `wp_newer` and landed in a UI bucket that only offers "pull," never
"push." Fixed by switching to a Hazina-write-only `last_synced_at` checkpoint,
mirroring how `CompareCategoriesAsync` already worked correctly.

While this review was underway, sibling task 869ehd38e (PR #964, unrelated ClickUp
task, same repo) merged to develop. Its own fix: `SetMainPhoto`/`UploadPhoto`/
`DeletePhoto` on `FlexTypesController`/`FlexCategoriesController` never called
`_wpVisibility.PushTypeVisibilityAsync` — so starring a photo updated Hazina's DB but
never triggered any WordPress push at all, silently, until an unrelated field edit
happened to also flip a dirty flag.

Both PRs are legitimate, independent fixes for the SAME user-reported symptom
("starring a photo doesn't sync"), attacking two different mechanisms:
- PR #964: adds an immediate best-effort auto-push on star (fixes the *common* case
  outright — no manual sync-screen visit needed at all).
- PR #962: fixes the *fallback* case — when the auto-push fails (network hiccup, WP
  down; the push call is wrapped in try/catch that swallows and logs), the item must
  still land in the sync screen with the CORRECT direction (`hazina_newer`, offering a
  push button), not silently misclassified into a pull-only bucket.

## Why This Wasn't a Real Conflict

`gh pr view` reported `mergeStateStatus: CONFLICTING` because both PRs modified
`AGENT_PROGRESS.md` (an append-only shared log — the standard, always-expected
conflict in this repo's convention). A `git merge-base` diff of the PR branch against
develop's two new commits showed ZERO file overlap on the actual code — PR #964
touched `FlexCategoriesController.cs`/`FlexTypesController.cs`/
`CategoryPhotosPanel.jsx`/`TypePhotosPanel.jsx`; PR #962 touched
`WordPressSyncService.cs`/`SyncRoutes.php`/`TypeCPT.php`. Git's own conflict detection
correctly found only the mechanical `AGENT_PROGRESS.md` hunk.

## The Real Verification Work

The mechanical conflict resolution (keep both log entries) was trivial. The actual
review work was tracing whether the two fixes' RUNTIME INTERACTION was safe:
1. Read `PushTypeToWordPressAsync` (what #964's new call actually invokes) to confirm
   it sends `HazinaImageUrl = type.ImageUrl` in its push payload.
2. Read `sync_type`'s route handler (`SyncRoutes.php`) to confirm it writes BOTH
   `hazina_image_url` and (thanks to #962) `last_synced_at` on every push.
3. Conclude: after a successful auto-push (#964), the sync-screen comparison (#962)
   will see `imageMatch == true` and `last_synced_at` fresh — correctly `in_sync`, no
   longer "pending" at all. After a FAILED auto-push, #962's direction fix is what
   keeps the item correctly landing in the "Update in WP" bucket instead of the
   dead-end "Update Hazina" bucket.
4. This confirmed the two PRs are additive/complementary, not one superseding the
   other and not one silently undoing the other's invariant.

## Distinguishing This From Related Patterns

- **Not `CROSS-TASK-CONVERGENT-PR-SUPERSET`** (see harness review protocol): that
  pattern is two PRs producing the SAME user-visible outcome via overlapping/
  redundant work, where one fully subsumes the other. Here the two outcomes are
  different (auto-push vs. correct-fallback-classification) and both are needed for
  the task's full Done-when.
- **Not `STOWAWAY SEMANTIC DUPLICATE`**: no shared resource (index/table/constant)
  defined twice at runtime — the two PRs touch disjoint code paths entirely.
- **Not a real merge conflict at all** at the code level — only the append-only log
  file collided, which is expected and mechanical in this repo.

## Actionable Takeaway

When a merge conflict appears mid-review against a fast-moving `develop` in a
codebase with many concurrent per-task sessions (a client-platform pattern), don't
stop at "resolve the textual conflict and re-run tests." First identify what the
NEW sibling commits actually changed (`git merge-base` diff, not the misleading
divergent-branches `compare` endpoint — see
`knowledge/pr-open-zero-reviews-head-sha-already-ancestor-of-active-branch.md` for a
different trap with the same compare-endpoint gotcha). If the sibling touches the
same feature area as the PR under review, trace whether their runtime behaviors
interact (one calls a function the other changed, one writes state the other reads)
before concluding "no file overlap = safe." Here it happened to be safe and
complementary; a different pairing could just as easily have been one PR's fix
silently undoing the invariant the other PR's fix depends on.

## Connections to Existing Knowledge

- [[a client-changes-stats-scoping-869eh9tm6]] and other same-day a client Insights
  review sessions — same repo's habit of many concurrent per-task worktrees landing
  on develop within minutes of each other.
- Review protocol's `CROSS-TASK-CONVERGENT-PR-SUPERSET` and `STOWAWAY SEMANTIC
  DUPLICATE` checks — this is a third, distinct shape in the same family
  ("concurrent sibling work on the same feature area"), worth checking alongside
  those two rather than assuming only overlap or redundancy are possible.
