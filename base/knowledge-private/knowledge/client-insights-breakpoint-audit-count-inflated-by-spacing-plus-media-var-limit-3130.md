---
title: a client Insights breakpoint audit "33 values" was spacing-variant inflation, plus CSS media queries can't consume var()
source: JengoWork task 3130, PR #1512 (a client-platform)
type: pattern
date_integrated: 2026-09-17
tags: [css, media-queries, design-tokens, audit-decomposition, a client-platform]
relevance_to_jengo: recurring class of task ("N breakpoints/colors/values scattered across the codebase, consolidate to M") on any CSS-heavy project Jengo maintains
---

# a client Insights breakpoint audit: 33 values was inflated, plus a real CSS limitation

## Core Claims

1. A human-authored CSS audit claiming "N distinct breakpoint values" can be inflated by counting literal *string* variants (`max-width:640px` vs `max-width: 640px`) as separate breakpoints, not just distinct pixel values. Re-measuring task 3130's audit (181 `@media` blocks, "33 different breakpoints") found only 27 distinct **numeric** pixel values — the 33 figure exactly reproduced once counting whitespace-sensitive literal `min/max-width` token strings instead of normalized numeric values.
2. CSS media queries cannot consume a custom property (`var(--x)`) inside a feature value (`@media (max-width: var(--bp))` is not valid in any shipping browser, and this codebase has no build step / PostCSS `@custom-media` polyfill). A "define breakpoints as tokens" Done-when item on a plain-CSS (no preprocessor) codebase can only be satisfied as *documentation* (a `:root` custom property + a comment convention at each call site), not as a literal working substitution.
3. A "consolidate N breakpoints to 4" task at this scale (181 blocks, 13 files, live commercial site with dense hand-tuned pixel history) is audit-scale work, not a single mechanical find-and-replace — the same conclusion already reached independently for the sibling CSS-duplication audit (task 3132, see [[a client-insights-css-audit-3132-naive-count-3x-overstated-dead-code-shipped]]).

## Key Concepts

- **Spacing-variant inflation**: an audit script/manual count that doesn't normalize whitespace before deduping will overcount by roughly (number of value-pairs with both a spaced and unspaced form present in the codebase). Always re-derive the audit's own headline number before trusting it as a literal work-item count.
- **`@custom-media`**: a Media Queries Level 5 draft feature, not implemented in any shipping browser; only reachable via a PostCSS plugin. Its absence means "breakpoint tokens" on plain CSS are a documentation/discipline convention, never an enforced single source of truth the way color/spacing `var()` tokens are.
- **Deliberate exception vs. drift**: not every near-duplicate breakpoint value is accidental. Two confirmed genuine exceptions found in this codebase: (a) a value pinned to an external system's own fixed breakpoint (WordPress core's 782px admin-bar collapse, unrelated to the site's own design system), and (b) a value that was the *result* of an earlier bug fix (ticket 869e373da consolidated a 767/768 1px-inconsistent zone onto 767 specifically) — collapsing either back into the "nearest" canonical value would silently reopen a previously-fixed bug or desync from an external system.

## Architecture / Mechanism

Verification technique used to trust a pure-formatting CSS refactor with zero manual per-file diffing:
1. Regex-extract every `@media` header (careful: the naive regex `@media[^{]*\{` false-positives on the LITERAL WORD "@media" appearing inside a `/* comment */` elsewhere in the file, greedily matching to the next real `{` far away and picking up unrelated pixel values from `min-height: min(100svh, 940px)`-style declarations — use a regex that requires the condition to be well-formed `(feature: value)` groups, not free text).
2. Before/after: identical `@media` block count, identical brace-depth, per file.
3. A real CSS parser (`pip install tinycss2`, confirmed available with zero other setup) reports 0 parse errors on every edited file — stronger than brace-counting alone, since it also catches things like an Edit tool call that accidentally closes a `/* comment */` block early (which happened once during this session: a large documentation comment got truncated mid-way by an errant `*/`, turning the rest of the comment into invalid loose CSS text — `tinycss2` caught it immediately where the earlier "comments balanced" `count('/*')==count('*/')` heuristic alone did not, since the counts still happened to match at the FILE level even though the specific PAIRING was wrong).
4. `git diff` reviewed to confirm only `@media` header lines changed (no declaration bodies touched).

## Implications for Jengo

- On any future "N breakpoints/colors/spacing-values scattered across the codebase, consolidate to M" task: measure first with normalized (numeric) values, not literal strings, before quoting the audit's own headline count back to a human — but also reproduce the human's literal count via the whitespace-sensitive token-string method, since matching it exactly (33 both ways) is strong evidence the methodology is right and worth stating in the PR/comment for credibility.
- Don't promise a `var()`-based breakpoint "token system" as a literal working mechanism on a codebase with no CSS build step — say explicitly that it's documentation-only, and that every call site must still hardcode the literal number.
- For a large (100+ call site) value-consolidation ask on a live commercial site: ship the safe, zero-risk part (formatting normalization, token documentation, explicitly-resolved deliberate exceptions) in one small reviewable PR, and decompose the risky per-component value remapping into separate follow-up tasks with file:line evidence — same pattern as 3132 → 3564-3567. Don't attempt a single "big bang" PR that blindly remaps ~150 call sites without per-component visual verification.

## Connections to Existing Knowledge

- [[a client-insights-css-audit-3132-naive-count-3x-overstated-dead-code-shipped]] — same design-baseline-2026-09-10 audit series, same decomposition pattern (safe PR now + evidence-cited follow-ups).
- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] — same general principle of finding a lightweight, already-available tool (there: Python's playwright; here: `tinycss2`) instead of assuming a check is impossible.

## Actionable Takeaways

- When a task cites an audit's numeric claim (counts, percentages), re-derive it before either trusting it blindly or dismissing it as wrong — the "inflated by spacing duplicates" explanation here is a *specific, falsifiable* mechanism, not a vague "the audit was probably off."
- `pip install tinycss2` is a fast, dependency-light way to get a real CSS parse-error check in any Jengo session without a Node/build toolchain.
- Grep any newly-written multi-line CSS comment for balanced `/*`/`*/` — an Edit tool replacement mid-comment is an easy way to accidentally truncate it, and a bare `count('/*') == count('*/')` check at file level can still pass even when the actual pairing is broken (it caught this specific bug by producing an odd overall imbalance, but in principle a different mistake could preserve the count while still breaking the pairing — the CSS-parser check is the one that's actually reliable).
