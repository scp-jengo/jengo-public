---
title: Playwright hasText string matching is case-insensitive substring — silent test collisions between "X" and "UnX"/"NonX" fixtures
source: jengo-live-meeting task 866, PR #11 review-fix round (2026-08-29)
type: discovery
date_integrated: 2026-08-29
tags: [playwright, e2e-testing, test-fixture-naming, false-failure]
relevance_to_jengo: recurring trap for any future Playwright test authored by an agent — silent locator over-matching produces a confusing "strict mode violation: resolved to 2 elements" error that reads like a real app bug
---

# Playwright hasText is case-insensitive substring matching

## Core Claims
1. Playwright's `locator(selector, { hasText: 'foo' })` — when `hasText` is a plain string, not a
   regex — matches ANY element whose text content contains that string as a substring, and the
   match is case-insensitive.
2. Two test-fixture titles that are visually distinct to a human (e.g. "Classified action" vs.
   "Unclassified action") can silently collide: "Unclassified" lowercases to "unclassified",
   which contains "classified" as a substring, so `hasText: 'Classified action'` matches BOTH
   rows.
3. The failure surfaces as `strict mode violation: locator(...) resolved to 2 elements` — this
   reads exactly like a real application bug (e.g. "the app rendered a duplicate row") and costs
   real debugging time before the actual cause (a test-only naming collision) is found.

## Key Concepts
- **hasText (string form):** case-insensitive, substring, matches concatenated text content of
  the whole element subtree — not an exact-match or word-boundary check.
- **hasText (regex form):** `hasText: /^Classified action/` would NOT have this problem — regex
  gives exact control (anchors, case-sensitivity) that the string form doesn't.

## Architecture / Mechanism
`page.locator('tr', { hasText: 'Classified action 123' })` internally does something like
`element.textContent.toLowerCase().includes(needle.toLowerCase())` across the whole subtree
(all `<td>`s concatenated for a `<tr>`). Prefix/suffix relationships between fixture names are
therefore dangerous: any pair where one name is a substring of the other (case-insensitively)
will collide, not just literal duplicates.

## Implications for Jengo
Whenever a Playwright test seeds two or more fixtures that are semantically opposite (e.g.
classified/unclassified, valid/invalid, before/after, enabled/disabled), check that neither
name is a case-insensitive substring of the other BEFORE writing locator assertions. Prefixing
one word onto the other (`Un-`, `Non-`, `In-`) is the single most common way this happens by
accident — the writer's intent ("these are clearly different labels") doesn't match what the
matcher actually does (substring, not equality).

## Connections to Existing Knowledge
No prior Jengo knowledge doc covers Playwright locator-matching semantics specifically — this
is the first. Related in spirit to other "the test tool did something subtly different than
its name suggests" traps already documented for this codebase (e.g.
`playwright-window-assign-does-not-reach-top-level-let-const-script-var.md`), all under the
umbrella of "verify what a testing primitive actually does before trusting its literal-reading
behavior."

## Actionable Takeaways
- When naming two contrasting Playwright test fixtures, pick genuinely disjoint words (e.g.
  "Routed action" / "Fallback action" instead of "Classified action" / "Unclassified action").
- If a `hasText`-based locator ever reports "resolved to N elements" where N > expected, check
  for a substring relationship between the fixture strings FIRST, before assuming an app-level
  duplicate-rendering bug.
- Prefer the regex form of `hasText` (with anchors) over the plain-string form whenever fixture
  names are programmatically related (shared prefix/suffix, contrasting pairs).
