---
title: A grep-based QA audit can conflate a similarly-named DEAD CSS selector with the live one
source: task 869et6pvc, PR #1270 (a client Insights, EB monogram watermark removal)
type: discovery
date_integrated: 2026-09-01
tags: [review, css, wordpress, a client-platform, qa-audit, dead-code, false-positive]
relevance_to_jengo: adds a new, narrower failure mode to the existing "verify claims before inheriting them" review family — specific to QA audits that grep source for a bug pattern rather than inspecting the actually-rendered DOM
---

# A grep-based QA audit can conflate a similarly-named DEAD CSS selector with the live one

## Core Claims

1. A human/agent QA audit that greps CSS source for a known bug pattern (e.g. `content: 'EB'`) can find a real hit on a class that LOOKS like the live selector's successor (same conceptual purpose, similar name) but is actually dead code — never rendered by any component.
2. When the original task's own technical notes already flagged that exact dead class as "unused, optional cleanup, not required," a later audit re-discovering it via grep re-classifies it as a live blocker, because the grep alone can't distinguish "this string exists in the CSS" from "this string is ever displayed to a user."
3. Fixing the dead selector is harmless and satisfies the audit, but doesn't fix anything a real visitor sees — the actual live selector had already been fixed by an earlier PR.

## Key Concepts

- **Selector rename confusion**: `.bi-type-card__img--empty::after` (the ticket's original, live selector — actually used by `TypeGrid.tsx`, already fixed by PR #1257) vs `.bi-type-card__empty-state::before` (a differently-named, unreferenced CSS class sharing the same visual purpose and pattern, explicitly called out as dead in the task's own original tech notes). A PR author interpreting an audit hit on the second as "the renamed version" of the first is a plausible, easy mistake — but grepping the frontend components (`git grep "bi-type-card__empty-state" -- '*.tsx' '*.php'`) shows zero references, while `TypeGrid.tsx` renders `bi-type-card__img--empty`, not `bi-type-card__empty-state`.

## Key Relations

- A QA audit's own methodology (live browser click-through vs. static grep of CSS source) determines what kind of false positive it can produce. A live click-through audit (a team member's own primary method here) correctly caught real live bugs (the About page hero's literal "EB" markup text); the CSS-source grep listing "5 rules across two files" in the same audit comment swept in one genuinely dead rule alongside real ones.
- This is a narrower, more specific instance of the existing review family "verify a claim against ground truth before inheriting it" (see `review-raw-data-field-vs-consumer-js-rendering-false-positive.md`, the DEAD-RESOURCE-SINK check, and the COMPILED-TWIN FALSE-POSITIVE CHECK in the review protocol) — but those are about PR-author claims; this is about a QA/audit-author's own claim being subtly wrong in the same direction.

## Implications for Jengo

When reviewing a PR that claims to fix N gaps flagged by a prior QA audit, don't just confirm the PR's diff addresses the literal lines the audit cited — independently re-derive whether each cited selector/class is actually reachable from a live component (`git grep` the class name across `.tsx`/`.jsx`/`.php` template files, not just the CSS). If a "still broken" audit finding turns out to be a dead selector, that's worth noting in the merge comment (as this session did) rather than silently treating the fix as equally load-bearing as the genuinely-live fixes in the same PR.

## Connections to Existing Knowledge

- `wordpress-locale-url-cached-transient-choke-point-normalization.md` — a different a client-platform recurring gotcha class, same general "verify against live render path, not source text" discipline.
- The review protocol's `CONSUMER-JS TRACING CHECK` and `DEAD-RESOURCE-SINK CHECK` entries are siblings: both insist on tracing from data/selector back to the actual consumer before trusting a claim about what's broken.

## Actionable Takeaways

- When a QA audit lists CSS selectors as "still broken" via a grep-style methodology, cross-check each one against the actual rendering component before treating the PR's fix to it as proof of a live bug closed.
- A task's own original "optional cleanup, not required" note about a specific selector is a strong prior that any later "still broken" finding on that exact selector may be re-discovering the same known-dead code, not a new live bug — worth a quick verification pass rather than blind trust either way.
