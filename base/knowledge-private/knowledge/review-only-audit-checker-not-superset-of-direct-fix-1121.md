---
title: Review-only SaaS-wide audit checker PR is NOT a superset of a direct-fix PR for the same feature name
source: task 1121 (seo-god, example.com Speakable schema), review session 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [code-review, cross-task-convergence, seo-god, false-duplicate]
relevance_to_jengo: sharpens the CROSS-TASK-CONVERGENT-PR-SUPERSET review check with a boundary case that looks identical on the surface but resolves the opposite way
---

# Review-only audit checker vs. direct-apply fix — not a duplicate

## Core Claim

When two same-day sibling tasks both reference the same feature name (e.g. "Speakable
schema"), and one PR merges to develop shortly before the other's review starts, do NOT
assume the CROSS-TASK-CONVERGENT-PR-SUPERSET check applies (close the later one as
redundant) without first checking whether the earlier PR actually *applies* the fix or
only *detects and suggests* it.

## What Happened

Task 1121 ("example.com: no Speakable schema markup") asked for a direct code fix:
add a real `SpeakableSpecification` JSON-LD block to example.com's live homepage
schema. PR #812 implemented this in the WordPress plugin's `class-schema-injector.php`.

Minutes before this review started, a different sibling task (1125, "Speakable Schema
Generator/Checker") merged PR #810 to develop — a new `SpeakableSchemaChecker` audit
module for seo-god's own platform-wide Technical Audit tool. Its own PR body says
explicitly: "review-only, same as every other schema-suggestion fix in this file — never
auto-published." It scans crawled pages, and when it finds Speakable-worthy content with
an addressable selector, it raises a **fixable** issue that produces a suggestion for a
human to paste into their WordPress SEO plugin. It does not write anything to any site.

On the surface this looks exactly like the CROSS-TASK-CONVERGENT-PR-SUPERSET pattern
(same feature name, same day, sibling merged first) — the instinct is to check whether
#810 already delivers what #812 delivers and close the redundant one. It does not: #810
never touches example.com (or any site) at all; it only makes seo-god's own audit
tool capable of *flagging* the absence of Speakable markup on any of its client sites,
including example.com, next time that site gets crawled. #812 is what actually makes
the schema exist. They are complementary, not competing implementations of the same
behavior.

## Distinguishing Test

Before invoking the superset check on two same-feature-name PRs, ask: does the "sibling"
PR **write** anything to the target's live output (a page, a schema block, a file), or
does it only **detect and suggest**? A checker/suggester that generates a
review-only recommendation for a human to manually apply is never a superset of a PR that
directly ships the fix — no matter how similar the code/feature name looks. Grep the
sibling PR's own body/tests for "review-only" / "never auto-published" / "suggestion" —
that's usually stated explicitly by the implementing session, since every other
schema-suggestion checker in that codebase follows the same non-destructive convention.

## Connections to Existing Knowledge

- `review-cross-task-convergent-pr-superset-869egbckn.md` — the base pattern this
  sharpens; that doc's examples are all "PR B auto-applies/directly renders the same
  thing PR A does." This case shows the negative: same feature name, no actual overlap
  in effect.
- `seo-god-searchservice-fallback-family-1096-pr794-review.md` and other seo-god audit
  checker tasks — this repo's Technical Audit checkers are consistently review-only/
  suggestion-generating by design (task 748 FAQPage, 965/1099/1106 sameAs/logo/date),
  so any future "does audit checker X make task Y redundant" question in this repo
  should default to "no" unless the checker's own PR explicitly claims auto-apply.

## Actionable Takeaways

When reviewing a direct-fix PR and a recently-merged same-named sibling exists, check
the sibling's own stated apply-mechanism (review-only suggestion vs. direct write)
before spending time on redundancy analysis — in seo-god specifically, assume audit
checkers are review-only unless proven otherwise.
