---
title: Bundled PR blocked by a sibling task's asset gate — extract a scoped fix instead of waiting
source: task 869etvaa6 (a client Insights, footer section swap), review session 2026-09-02
type: pattern
date_integrated: 2026-09-02
tags: [review, bundled-pr, split-pr, worktree, a client-platform, clickup]
relevance_to_jengo: A reusable resolution for a review-dispatch task whose only linked PR bundles its own complete work with a DIFFERENT, blocked ClickUp task's incomplete work in the same commit(s) — closes it without waiting on the blocker and without shipping the blocker's known defect.
---

# Bundled PR blocked by a sibling task's asset gate — extract a scoped fix instead of waiting

## Core Claims
1. A single PR can legitimately bundle two ClickUp tasks' work (one implementer, one session, two related asks) even when the tasks have no dependency on each other — confirmed here: PR #1289 title was literally `feat: footer section swap + stacked vector logo (ClickUp 869etvaa6, 869etw58z)`.
2. When one bundled task is blocked on something an agent cannot resolve (here: task 869etw58z needed a corrected SVG asset from the designer — wrong word-stacking order, confirmed via a prior session's headless-Playwright SVG render check), merging the whole PR to unblock the OTHER, complete task would ship the known-wrong asset live.
3. The correct resolution is neither "wait for the blocker" (starves the complete task indefinitely) nor "merge the bundle anyway" (ships a known defect) — it is: read the diff, isolate the hunks belonging ONLY to the unblocked task, replay them onto a fresh branch off the current default branch, verify independently, and merge that as its own scoped PR. The original bundled PR stays open, untouched, owned by the still-blocked sibling task.
4. This was pre-anticipated by a PRIOR session reviewing the OTHER (blocked) task: its own memory note explicitly wrote "PR #1289 also bundles unrelated sibling task 869etvaa6 (footer section reorder), which looks complete on its own — whoever merges PR #1289 for that task should know it also carries this blocker's known-wrong asset." That forward-looking note is what let this session skip straight to the extraction instead of re-discovering the blocker from scratch.

## Key Concepts
- **Bundled PR**: one PR, one branch, whose commit(s) implement two or more ClickUp tasks' worth of changes, usually because they touched the same file(s) in the same work session.
- **Scoped extraction**: recreating only a subset of a PR's diff on a clean branch off the current default branch (not off the bundled branch — that would still carry the blocked half's commits in history even if the file ends up looking right).
- **Sibling-task blocker**: the reason the whole PR can't merge belongs to a DIFFERENT task's acceptance criteria, not this one's.

## Key Relations
- This is the mirror image of the existing CROSS-TASK-CONVERGENT-PR-SUPERSET pattern (two tasks' PRs converge on overlapping work, one becomes redundant) — here the two tasks' work is genuinely disjoint (different files: `footer.php` section order vs. `main.css` + the `<img>` src), they just happen to ride the same PR.
- Related to the existing SCOPE CHECK pattern (a PR silently carries more than its task's estimate) but inverted: here the EXTRA scope is a second task's *legitimate*, deliberately-linked work, not an accidental base-branch sync.
- Related to `a client-footer-stacked-logo-869etw58z-needs-input-wrong-asset-order.md` (the sibling task's own knowledge note, which predicted this exact situation).

## Architecture / Mechanism
1. Fetch the bundled PR's full diff (`gh pr diff <N>`).
2. Identify which hunks belong to which ClickUp task by reading the PR title/body (both task IDs were named explicitly) and by which files are touched (footer.php's *reorder comments* vs. footer.php's *logo `<img>` tag* + `main.css`'s logo sizing rule — two independent concerns living in the same file).
3. `git worktree add` a fresh branch off `origin/develop` (never off the bundled PR's own branch).
4. Manually re-apply only the unblocked task's hunks (small enough here to hand-edit; for larger diffs, `git checkout <bundled-branch> -- <file>` then manually revert just the other task's lines is an alternative, but must be diffed against develop afterward to confirm no bleed-through).
5. Run the same independent verification the review protocol always requires (`php -l`, grep for adjacent-sibling CSS rules that might depend on element order, check for a client-side/React mirror that would also need the reorder) — do not assume the extraction is safe just because it's "obviously" a subset.
6. Open a new PR against develop, get CI green, merge.
7. Leave the original bundled PR **open and untouched** — it is now owned entirely by the still-blocked sibling task; closing or editing it would be scope creep into a task this session isn't reviewing.
8. Comment on ClickUp naming both the new PR and the fact that the old one still carries the sibling's blocker.

## Implications for Jengo
- Before treating "the linked PR is blocked" as a reason to bounce a review task to `needs input`/`blocked` or wait, check whether the block is a REAL property of THIS task's own acceptance criteria, or a different task's problem riding the same branch. `gh pr view --json title,body` naming a second ClickUp ID is the tell; diff the touched files for genuinely separable concerns before concluding extraction is safe.
- This is cheap when the two concerns sit in visibly separate hunks (different files, or clearly-delimited comment blocks within one file, as here). It would be materially riskier if the two tasks' changes were interleaved inside the same function/logic — that case would need a harder judgment call about whether extraction is even correct, not just mechanical.
- Existing CSS infrastructure can make an extraction safer than it looks: here, `main.css` already had BOTH `.bi-reg-bar + .site-footer` and `.bi-bcc-sticky-section + .site-footer` margin-collapse rules from an earlier, unrelated task (869ejc16t) — meaning the section-order swap needed zero CSS changes of its own, which is exactly why it was cleanly separable from the logo/CSS half of the bundle.

## Connections to Existing Knowledge
- `a client-footer-stacked-logo-869etw58z-needs-input-wrong-asset-order.md` — the sibling task, which forecasted this extraction.
- `review-cross-task-convergent-pr-superset-869egbckn.md` — the mirror-image pattern (overlapping, not disjoint, bundled work).
- `coachingplatform-single-shared-pr-bundles-many-jengowork-tasks.md` — a related but distinct shape (many small tasks sharing one PR by convention, not two independently-blocked/unblocked concerns).

## Actionable Takeaways
- When a review task's linked PR bundles a second ClickUp task and that second task is independently confirmed blocked (check its live status + its own knowledge notes before assuming), don't default to waiting — check whether the two tasks' diffs are separable, and if so, extract-and-ship the unblocked one as its own PR immediately.
- Always extract onto a fresh branch off the CURRENT default branch, never off the bundled branch (avoids carrying the blocked commits' history, and avoids the extraction silently picking up whatever else moved on the bundled branch in the meantime).
- Leave the original bundled PR alone — it belongs to the still-blocked task's owner to resolve or close once the real blocker (here: a corrected asset from the designer) clears.
