---
title: SEO God publish-entry-points audit (task 312, PR #790) — fifth stale-citation recurrence, plus a new failure shape (grouped rows never widened)
source: task 312 (JengoWork board 5), review session 2026-09-17
type: discovery
date_integrated: 2026-09-17
tags: [review, docs-audit, merge-conflict, seo-god, citation-drift]
relevance_to_jengo: a docs-only PR whose entire purpose is 100% line-citation accuracy is exactly as vulnerable to sibling-PR-landing-during-review drift as a code PR — reviewers must re-verify citations after resolving ANY merge conflict, not just re-check the PR's own diff
---

# SEO God publish-entry-points audit — fifth stale-citation recurrence

## Core Claims

1. Task 312's audit doc (`docs/PUBLISH_ENTRYPOINTS_AUDIT.md`) had already been rejected/re-drifted
   FOUR times before this session, each time because the codebase moved under the PR while it sat
   waiting for review. This session hit the identical failure mode a FIFTH time: 3 commits landed
   on `develop` between when Revision 3 was drafted and when this review started, one of which
   (task 3373/PR #884) added a new `IWebsiteConnector` method (`SetSocialImageMetaOverrideAsync`)
   ahead of several already-documented methods in `WordPressService.cs`, shifting their line
   numbers by the method's own line count (mechanical, deterministic drift — not random noise).
2. **New failure shape found this round, distinct from plain line-number drift:** two "grouped"
   table rows (SC9/MC8 in Section D, each covering a trio of always-throw technical-fix methods
   for the Shopify/Medusa connectors) had silently fallen behind the INTERFACE they describe.
   Revision 3 added two new interface methods (`EnableFeedDiscoveryLinkAsync`/
   `EnableSecurityTxtAsync`) to the Seam-1 (`IWordPressService`) table, but never touched the
   Section-D grouped rows describing the SAME methods' Shopify/Medusa (always-throw) implementations
   — because a grouped row's line RANGE technically still "resolved" (no out-of-range error), it
   silently under-counted its own methods for two full revisions with no automated check able to
   catch it (a grouped row's citation validity and its completeness are two different properties).
3. A cheap automated citation-checker (~40 lines of Python: regex-extract every
   `[label](path#Lline)` markdown link, resolve the target file, grep a window around the cited
   line for a method-name hint pulled from the same markdown line) caught all the real drift in
   under a minute, with ~6 false positives (all cases where the citation correctly points at a
   NESTED call inside the labeled method, not the method's own declaration — verified manually).
   This is a much cheaper and more reliable check than "does the file have at least N lines"
   (which is what this task's own prior revisions' "scripted check" claims amounted to, and which
   is why it kept shipping "0 issues" while real drift sat in the doc).

## Key Relations

- A doc whose entire deliverable IS citation accuracy is exactly as exposed to
  concurrent-merge-during-review drift as a code PR's line-number-dependent logic — the
  MERGE-COMBINES-EF-ENTITIES-INTO-NEW-CYCLE-CRASHES-NATIVE-OPENAPI-style "two independently
  correct PRs compose into something wrong" pattern from the review checklist applies here too,
  just with the "wrong" being a stale citation instead of a runtime crash.
- Resolving a merge conflict is necessary but NOT sufficient for a docs-audit PR — the conflict
  markers only flag lines BOTH sides touched; a sibling PR inserting new code BEFORE an existing
  citation's target line produces zero conflict (non-overlapping edits) while still invalidating
  the citation.
- "Every citation resolves to a valid file:line" is a much weaker check than "every citation's
  target line actually contains the claimed symbol." The former only catches a citation pointing
  past end-of-file; the latter catches the far more common case of a citation pointing at the
  WRONG (but still valid) line.

## Implications for Jengo

- When reviewing a stacked/long-lived docs-audit PR that goes CONFLICTING during review, treat
  the merge as a trigger to re-run a citation-accuracy pass on the WHOLE doc (or at minimum every
  file touched by the newly-landed commits), not just resolve the textual conflict and re-check
  the PR's own prior claims.
- When a doc's convention includes "grouped" rows (one row covering N methods that share identical
  behavior, e.g. "always throw NotSupportedException"), treat that row as a checklist to re-verify
  whenever ANY sibling table elsewhere in the same doc gains a new entry describing one of those N
  methods' underlying interface — a grouped row is a second point of truth that doesn't
  automatically stay in sync with the primary table.
- Prefer writing the ~40-line citation-checker script (extract markdown links, grep a window around
  the cited line for a method-name hint) over trusting a prior session's own "scripted check ...
  0 issues" claim — that claim's own methodology (file-exists + line-count check only) has a
  demonstrated false-negative rate on this exact doc across at least two revisions.

## Connections to Existing Knowledge

- [[stacked-pr-on-merged-predecessor-stale-diff-plus-concurrent-merge-gap-657]] — same root cause
  (a predecessor's content landing on develop mid-review), different symptom (stale cumulative
  diff vs. stale citations).
- [[review-compiled-dist-twin-drift-false-scope-creep]] — a sibling "line-number-adjacent" drift
  class, but that one is a false positive to avoid citing as scope creep; this one is a real defect
  to fix.

## Actionable Takeaways

- Task 312 (PR #790, Revision 3.1) is now merged with all citations re-verified against the
  post-merge `develop` HEAD, a new S27 entry point added, and both grouped Section-D rows widened.
  Future sessions touching this doc: re-run the same citation-checker pattern before claiming
  "re-verified" in a comment — don't just eyeball a sample.
