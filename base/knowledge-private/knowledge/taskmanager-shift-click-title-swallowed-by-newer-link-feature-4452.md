---
title: A later, unrelated feature PR silently regressed an older feature by reusing the same click target
source: TaskManager JengoWork task 4452, PR #233
type: discovery
date_integrated: 2026-09-30
tags: [regression, merge-conflict, click-handler, react, testing, taskmanager]
relevance_to_jengo: recurring failure class across the whole fleet — check for it before trusting "no open PR" / "clean git history" as proof a symptom is unexplained
---

# A later feature PR can silently swallow an older feature's click handling with zero conflict marker

## Core Claims

1. Task 4053 (Sep 27) added Shift+click range-select to task cards, wiring the card TITLE's
   click handler (`if shift/ctrl/meta -> onToggleSelect else -> start editing`) as one of the
   click surfaces.
2. Task 4045, developed in parallel and merged around the same time, replaced the title
   `<button>` with a plain `<span>` (an unrelated change: title editing moved to a dedicated
   pencil icon). The merge resolved with **no conflict marker** — git's line-based 3-way merge
   didn't consider the two edits to the same JSX block "overlapping" even though one edit's
   entire *purpose* (the button's onClick) was the other edit's target.
3. Result: the merge silently kept 4045's plain element and dropped 4053's
   shift/ctrl-key-aware click handler for the title specifically. The outer-card-div click
   handler (a *different* code path 4053 also touched) survived fine, masking the loss —
   checkbox-based selection and "click empty card space" selection kept working, so nobody
   noticed a real regression had landed.
4. Two days later, task 4451 turned the title into a real `<a href>` for new-tab support,
   whose `onClick` called a shared `inAppLinkClick()` helper with no shift-key awareness
   either — compounding the same gap rather than creating a new one.
5. The regression was **already sitting in the repo's own test suite** the whole time: 4 of 6
   tests in `BoardView.test.tsx`'s "Shift+click range selection (task 4053)" describe block
   were failing on `develop`, targeting a CSS class (`.card-title-button`) that no longer
   existed anywhere in the source. Nobody had run the full suite (or looked past a "some
   pre-existing failures, not my problem" shrug) between the 4045/4053 merge and this task.
6. The user-visible symptom (JengoWork task 4452: "not all selected cards show a selected
   state" during a 100+ task bulk-selection) was reported ~2 days after the compounding PR
   (4451) shipped — consistent with 4451 being the proximate trigger that made the long-dormant
   gap suddenly costly (title became a much larger, harder-to-avoid click target once it grew
   its own dedicated new-tab affordance, or simply because that was the week someone did a
   large bulk-select for the first time since the silent regression landed).

## Key Concepts

- **Non-overlapping-lines merge ≠ non-overlapping-behavior merge.** Git's default merge
  strategy only flags a conflict when the same LINES are touched by both branches. Two
  branches can each rewrite the exact same *element* to serve two different purposes (4045
  changes what tag it is + why you'd click it; 4053 changes what happens when you click it
  with a modifier key) and still merge silently, because the diff hunks technically don't
  overlap byte-for-byte.
- **A click-handler regression can hide behind an alternate working path.** The outer
  `.card` div's click handler in this file independently duplicates modifier-key handling
  (`if ctrl/meta/shift -> select`) for clicks landing on "empty" card space. That path kept
  working after the merge, so manual QA clicking anywhere-but-the-title never surfaced the
  gap. Only a *specific* click target (the title text) was broken.

## Architecture / Mechanism

`git log -S "<unique string from the losing side>" -- <path>` is the tool that actually
surfaces this class of bug: it walks history for commits that changed the OCCURRENCE COUNT
of a literal string, independent of surrounding context — exactly what's needed to trace
"where did this class/attribute/handler that a test still references actually go missing,
across however many merges happened in between."

## Implications for Jengo

- **When a task's own test suite already contains failing tests that look topically related
  to the reported bug, treat that as a near-free root-cause shortcut, not background noise.**
  Run the specific test file FIRST, before writing any new code — a red test whose `describe`
  block names the exact feature area ("Shift+click range selection") is often the fastest path
  to ground truth, faster than manual browser reproduction.
- **Before accepting "verified: X open PRs, Y merged commits, nothing explains this" as proof a
  symptom is unexplained, check whether a recent, topically-unrelated PR touched the SAME
  DOM/click-handling surface.** The regression-introducing commit here (4451) had a commit
  message entirely about new-tab support — nothing in its title, body, or diff summary
  mentioned selection at all. A keyword search for "select" across recent commit history to
  the changed file would have missed it; only tracing the actual click target through history
  found it.
- **A merge with "no conflict" is not evidence the merge is behaviorally correct** — it only
  means git's line-diff heuristic didn't detect textual overlap. For any JSX element that
  carries more than one active behavior (click handler doing double duty for both "edit" and
  "select", as here), a parallel-branch edit to that element is a conflict in spirit even when
  git doesn't flag one syntactically.

## Connections to Existing Knowledge

- Same family as [[taskmanager-4361-canonical-service-claim-grep-all-mutation-sites]] (grep
  every mutation site before trusting a "canonical" claim) and
  [[merged-pr-feature-silently-reversed-by-later-commit-869eg29f6]] (a later, unrelated commit
  can silently undo an earlier shipped feature with no error anywhere) — all three are variants
  of "the git history contains the answer, but only if you trace the SPECIFIC code surface
  through EVERY commit that touched it, not just the ones whose message mentions your bug."

## Actionable Takeaways

- On any "some cards/rows/items don't behave consistently" bug report, before hypothesizing a
  React state/virtualization bug, check whether the affected UI surface has MULTIPLE
  overlapping click/keydown handlers for different features (select vs. edit vs. navigate) on
  the same element — and trace each one's modifier-key handling individually through
  `git log -S`, not just the current file content.
- Always run the full existing test file for a component before writing new code against it —
  a pre-existing red test in the exact same feature area is a shortcut to root cause, not noise
  to route around.
