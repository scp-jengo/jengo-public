---
title: Code-Inventory Audit Review Method
source: ClickUp task 869d7xu12 — pSEO velocity Step 2 publish-entrypoints audit, PR 479
type: pattern
date_integrated: 2026-05-10
tags: [code-review, audit, verification, false-confidence, line-citations]
relevance_to_jengo: applies any time Jengo reviews an inventory/audit doc that claims completeness; shapes the verification protocol so spot-checking what's listed isn't mistaken for verifying coverage of what isn't
---

# Code-Inventory Audit Review Method

## Core Claims

1. An inventory/audit document has TWO failure modes: incorrect entries and missing entries. Spot-checking cited line numbers only catches the first.
2. An audit's "checked but found read-only" list creates the most dangerous false confidence: a reviewer scanning that list assumes everything *not* listed (writer or non-writer) was never relevant. Files outside both lists are the blind spot.
3. Line-number citations within a single file can drift across method boundaries when the author refactors but doesn't re-verify. A cited `:603` may be inside a different method than the one cited.
4. Fire-and-forget DI scope helpers (`_scopeFactory.CreateScope()` inside `Task.Run`) hide WP/external writes from grep patterns matching the controller's main injected service field.

## Key Concepts

- **Coverage verification ≠ accuracy verification.** Accuracy = "is this row correct?" Coverage = "is the set of rows complete?" These need different methods.
- **Negative-list trap.** "Read-only / non-write controllers checked" lists create a closed-world illusion. Any file in neither list is invisible.
- **Method-boundary drift.** Line numbers can be syntactically valid yet semantically wrong (line is inside the file, but inside a different method).
- **Indirect-call invisibility.** Fire-and-forget helpers, callbacks, and reflection hide writes from straightforward greps on the canonical service field.

## Architecture / Mechanism

To review an audit/inventory doc, run two passes:

**Pass 1 — Accuracy (what the audit says is right):**
- Spot-check 5-10 cited line numbers. Confirm the symbol is on the cited line.
- Confirm cited line falls inside the cited method body. (The audit could say "Method X at :100" while citing a call at :603 that's actually in Method Y.)
- Spot-check headline structural claims (e.g. "service A does not call service B").

**Pass 2 — Coverage (what the audit doesn't say):**
- Run an INDEPENDENT grep for the call patterns the audit claims to enumerate (e.g. `_wordPressService\.|_wordPressSyncService\.`).
- Diff the file list from grep against the union of (writers list ∪ negative list) in the audit.
- For every file in grep but not in either list = missed entry point.
- For every controller mentioning the service interface, list its public methods and confirm each appears in the audit (or is correctly attributed to a non-write path).
- Search for indirect-call patterns: `_scopeFactory.CreateScope`, `Task.Run` blocks, private helpers that wrap the service.

## Implications for Jengo

- When reviewing any "I audited X" document, never accept the writer list as the universe. Always derive an independent list and diff.
- The negative list (the "checked but not a match" list) is a credibility signal but not a coverage proof. Treat it as a hint about author thoroughness, not as a substitute for an independent grep.
- For code-inventory PRs specifically: the canonical question is "what methods of interface I are called outside the listed callers?" — answer that with a grep, then map back.
- For Step-4-ready handoff docs: the cost of a missed entry point is the entire premise (Step 4 starts work without re-doing discovery). One miss = handoff fails.

## Connections to Existing Knowledge

- `expert-team-critique.md` — auditing a knowledge product is one specialization of expert-team review.
- `physicist-check.md` — Pass 2 (coverage) is the "constant interrogation" check applied to documentation: list the assumptions, derive each from an independent source.
- `feedback_expert_team_review_methodology.md` (memory) — the 7-lens review format already nudges toward sample-read + cross-cutting themes; this pattern fills in the specific grep-diff method for code-inventory class.

## Actionable Takeaways

When asked to review any code-inventory or audit document:

1. Read the document end-to-end, noting writer list, negative list, and headline structural claims.
2. Spot-check 5-10 line citations for both accuracy AND method-boundary residence.
3. Independent grep for the canonical call pattern, restricted to the file scope claimed.
4. Diff file set: `grep_files \ (writers ∪ negative_list)` = missed files. Read each.
5. For each missed file, list every public method that touches the call pattern; flag each as a missed entry point.
6. Search for indirect-call patterns inside listed files: `_scopeFactory.CreateScope`, `Task.Run`, private helper methods that wrap the canonical service.
7. Only then form a verdict.

If everything passes Pass 1 but Pass 2 finds even one missed entry, verdict = CHANGES REQUESTED with the specific list. Don't approve "almost complete" inventories — the value of an inventory IS its completeness.
