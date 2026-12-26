---
title: A same-day sibling PR's conditional gate can flip a deletion-only "fix" into a regression
source: a client Insights review, task 869ejc16r / PR #1069, 2026-08-15
type: pattern
date_integrated: 2026-08-15
tags: [code-review, merge-conflict-adjacent, sibling-pr, wordpress, gating-logic, a client-platform]
relevance_to_jengo: adds a new review-checklist branch to the ClickUp REVIEW workflow prompt — this is the 43rd+ numbered "run BEFORE forming verdict" branch, and the first one specifically about a *conditional gate* (not a whitelist/snapshot/hook) going stale from a sibling PR's fix.
---

# A same-day sibling PR's conditional gate can flip a deletion-only "fix" into a regression

## Core Claims

1. A PR whose diff is a pure, scope-exact *deletion* (removing a duplicated section) can still ship a full regression — not a partial gap, a complete removal of the user-facing feature — if a same-day, already-merged SIBLING PR (different ClickUp task) added a conditional gate elsewhere in the codebase whose condition assumed the deleted code still existed.
2. `git`'s mergeable/conflict check is structurally blind to this: the deleting PR and the gating PR touch completely different files with no overlapping line ranges, so `gh pr view --json mergeable` reports MERGEABLE and there is nothing for a human/reviewer to notice via diff alone.
3. The tell is temporal + causal, not textual: check whether ANY sibling task/PR that touched the SAME feature area merged to the base branch between this PR's diagnosis being written and its HEAD commit being created. A stale diagnosis (correct when written, wrong once a concurrent branch's own fix landed) is a specific, checkable failure mode, not a vague "did I miss something."

## Key Concepts

- **Deletion-only fix ≠ safe fix.** The existing review protocol already has an ADJACENT-FIX-REGRESSION CHECK (new code reintroducing a documented anti-pattern) and a REFACTOR-VS-CONCURRENT-FEATURE-ADDITION check (merge conflict resolution dropping a concurrent feature) — but both assume the danger is inside the diff or inside a git-flagged conflict. This case has neither: the PR's own diff is clean, and there is no conflict, because the two PRs' changes are in disjoint files with a *logical*, not textual, dependency.
- **Conditional-gate coupling.** `footer.php`'s `$bi_footer_has_own_closing_cta = is_front_page() || is_page_template(...) || ...` is a boolean condition whose truth for `is_front_page()` was ADDED specifically because `front-page.php` had its own copy of the same section. The gate and the gated-against code are coupled by meaning, not by any git-visible reference (no function call, no shared constant, no import) — nothing short of tracing the actual runtime logic reveals the coupling.
- **Two independently-correct-looking PRs, incompatible when composed.** PR #1068 (task 869ejb40f round 3): "stop the footer's own copy from double-rendering on pages that already have one." PR #1069 (task 869ejc16r): "remove the homepage's own copy, footer's copy becomes the sole instance." Each is internally consistent and solves its own task's stated bug. Composed, they null each other out: footer's copy still excludes itself from the homepage, and the homepage's own copy is now gone → zero instances instead of one.

## Architecture / Mechanism

Concrete repro found in review, a client-platform (WordPress theme + React SPA mirror):

- `front-page.php:1338` — the homepage's own `<section class="bi-reg-bar">...</section>` ("Continue exploring — Ready to explore the a client Register?").
- `footer.php:59-64` — site-wide copy of the same section, added by PR #1065 (round 2) unconditionally, then GATED by PR #1068 (round 3) via `is_front_page() || is_page_template('page-bcc.php') || ...` specifically to avoid double-rendering on pages (incl. the homepage) that already had their own version.
- PR #1069 removes `front-page.php:1338`'s section entirely (task 869ejc16r's stated fix: "footer.php's copy... is the sole remaining instance") — but never touches `footer.php:59`'s `is_front_page()` clause.
- Net effect on the homepage after merging #1069 on top of already-merged #1068: `is_front_page()` is still true → footer's own copy still suppressed → **zero** "Continue exploring" bands, not one.

Detected by: reading the task's own technical notes (which cited only PR #1065/round 2, not round 3), then independently checking the worktree pool for related sibling tasks in the same feature area, finding task 869ejb40f (round 3, PR #1068) already merged ~90 minutes before PR #1069 was branched, and tracing `footer.php`'s actual current gating logic against the diff rather than trusting the PR's own comment claim ("footer.php's copy is the sole remaining instance").

## Implications for Jengo

- Add this as a new numbered "run BEFORE forming verdict" branch in the ClickUp REVIEW workflow prompt, distinct from the existing STOWAWAY/REFACTOR/ADJACENT-FIX checks: **whenever a PR's diagnosis or fix references "the sole remaining X" / "the only place Y happens now" for a shared UI element, feature flag, or gated section, grep sibling tasks in the SAME feature area (same task-title keyword, same file paths touched) merged to the base branch in the recent window, and re-trace the referenced code's CURRENT conditional logic — not just its presence — before trusting the claim.**
- This generalizes beyond WordPress `is_front_page()`-style gates: any feature flag, role check, environment check, or `if (someCondition)` wrapper that was added BECAUSE some other code existed is a live coupling point. Removing the "other code" without revisiting the gate is the same bug class as leaving a stale `remove_action()` priority literal (see `stm-get-base-permalink-stale-remove-filter-priority-after-sibling-merge.md`) — but one level more indirect, since there's no explicit priority/identity argument to grep for, just a boolean expression whose truth-conditions silently went stale.
- Practical detection heuristic for future reviews: when a PR's comment/diagnosis makes a positive claim about the CURRENT state of a file it doesn't touch ("X's copy stays," "Y is unaffected," "Z is still the only place this happens"), that claim is exactly as much a thing to verify as a stated root-cause about the PR's own diff — treat "I read the code and it currently does X" claims about untouched files with the same skepticism as claims about touched ones.

## Connections to Existing Knowledge

- [[merge-deletion-orphans-sibling-feature-and-stale-comments-869egbchf]] — same root pattern (a sibling PR's earlier change makes a claim in nearby code stale), but that case is a stale PROSE comment auto-merging cleanly; this case is a stale RUNTIME CONDITION with no merge conflict at all (different files entirely, not even adjacent lines in the same file).
- [[stm-get-base-permalink-stale-remove-filter-priority-after-sibling-merge]] — same shape (a suppression/gate mechanism keyed to another piece of code's exact state going stale when a sibling PR changes that other code), but that case is triggered BY resolving a merge conflict; this case has zero conflict — the two PRs' diffs never touch the same file.
- [[cross-task-convergent-pr-superset-869egbckn]] — related "two ClickUp tasks in the same feature area" scenario, but that pattern is about redundant/overlapping ADDITIVE work (a strict superset); this pattern is about two SEQUENTIAL, individually-correct fixes composing into a regression, not a superset.
- [[review-conditional-render-swaps-adjacent-sibling-css-target-869ejc16t]] — same `footer.php` `is_front_page()` guard, reviewed minutes later as the true sibling task off the same PR #1065 root cause. That review found the guard's OWN behavior (correctly skipping `.bi-reg-bar` on the homepage) defeats a different PR's adjacent-sibling CSS selector, rather than the guard itself going stale.

## Actionable Takeaways

- When reviewing a PR whose own diagnosis or code comment asserts something about the CURRENT state of a file it does not modify, independently re-derive that state from the current base branch before trusting it — the same rule the PRIOR-VERIFICATION-CLAIM'S OWN GROUND TRUTH NEVER RE-DERIVED check already applies to root-cause narrative fields, extended here to gating/conditional logic in adjacent files.
- Before reviewing any a client-platform PR that touches a shared cross-page UI section (footer CTA, hero band, stat strip), check the worktree pool / recent task history for OTHER same-day tasks touching the same section — this repo has an established pattern (documented across `a client-homepage-2026-08-10-review-batch-and-dual-render-sync.md`, `sibling-section-removal-orphans-positional-cta-869egbcg6.md`, and now this doc) of the homepage/footer CTA area being independently worked by multiple concurrent sessions within hours of each other.
