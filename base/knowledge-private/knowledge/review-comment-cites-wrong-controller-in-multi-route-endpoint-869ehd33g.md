---
title: A CHANGES REQUESTED review's file:line citation can name the wrong controller in a multi-route codebase
source: a client Insights task 869ehd33g round 2, PR #959
type: pattern
date_integrated: 2026-08-12
tags: [code-review, a client-platform, verification, dotnet, routing]
relevance_to_jengo: Jengo both writes and consumes CHANGES REQUESTED review comments across many repos where the same resource name (e.g. "types/{id}") is served by more than one controller behind different route prefixes. Trusting a review's cited file:line without confirming it is the endpoint the frontend actually calls can lead to "fixing" the wrong file, or — as here — safely over-fixing a symptom that was never really live.
---

# A CHANGES REQUESTED review's file:line citation can name the wrong controller in a multi-route endpoint

## Core Claims
1. a client-platform exposes the "same" resource (`Type`) through two independent controllers on different route prefixes: `FlexTypesController` (`[Route("flex/types")]`, used by the admin `ModelTypesManagement.jsx` bulk-management page) and `PublicationController` (`[Route("publication")]`, used by `TypeEdit.jsx`'s dedicated Details/Photos/3D-Parts edit page).
2. A CHANGES REQUESTED review comment on task 869ehd33g diagnosed "TypeEdit.jsx's Save nulls the starred main image" and cited `FlexTypesController.cs:569` (`type.ImageUrl = request.ImageUrl;`, no null-guard, plus an unconditional delete-on-change) as the backend mechanism, claiming to have "reproduced live with a unit test calling the real controller method with the exact payload the frontend now sends."
3. `TypeEdit.jsx`'s Save button actually PUTs to `/publication/types/${id}`, which routes to `PublicationController.UpdateType` — a genuinely different method that already guards every field with `if (request.X != null)` (line 1352-1353 for ImageUrl), so omitting `imageUrl` from the JSON body was already a no-op, not a data-loss bug.
4. `CategoryEditPage.jsx`'s Save, by contrast, PUTs to `/flex/categories/${id}`, which DOES route to the no-guard, full-replace `FlexCategoriesController` update method (`category.ImageUrl = request.ImageUrl;`, line 453) — so Category's original PR #959 fix (keep `imageUrl` in `form` state) was addressing a real bug on a real path.
5. A new backend regression test (`UpdateType_ImageUrlOmitted_PreservesExistingImageUrl` in `PublicationControllerUpdateTypeWordPressPushTests.cs`) calling `PublicationController.UpdateType` directly with `ImageUrl` omitted, on a type pre-seeded with an existing `ImageUrl`, passed on the very code that predated this session's change — proving the real save path was already safe.

## Key Concepts
- **Multi-route resource duplication:** the same domain noun ("Type", "Category") can be served by more than one controller in this codebase, each with its own update semantics (partial-patch-with-null-guards vs full-replace-no-guards). A file/line citation naming *a* controller doesn't guarantee it's *the* controller a given frontend page actually calls.
- **Reproduction that bypasses routing:** calling a controller method directly in a unit test proves the method's own behavior, but says nothing about whether the frontend under review actually reaches that method — the review's own reproduction methodology can be technically correct about the wrong target.

## Key Relations
- Frontend PUT target (URL path) determines which controller/route handles a save, NOT the entity name in the file/component being edited.
- A review's confident, evidence-cited diagnosis (a passing unit test) is still only as good as whether the test targets the code path the bug report describes — verify the routing before trusting the citation.

## Implications for Jengo
- Before applying a reviewer-requested fix that names a specific backend file/line, grep the frontend call site's actual URL and trace it through the ASP.NET `[Route]` attributes to confirm which controller method really receives that request — don't assume file:line citations in a review comment are pre-verified just because the review claims a reproduction.
- When the routing check reveals the citation was wrong but the requested fix is still harmless (as here — sending `imageUrl` explicitly matches the sibling Category pattern and adds no risk), apply it anyway for consistency, but say so plainly in the closing comment rather than silently endorsing the wrong diagnosis. Add a regression test against the ACTUAL endpoint the frontend calls, not the one the review cited, so the real behavior is what's locked in.
- This is a fresh instance of the same underlying discipline as `knowledge/a client-platform-*` multi-controller entries and the existing headless-verification family in `jengo-system-private/CLAUDE.md` ("verify against the real code path, not the plausible one") — applied here to review-comment provenance rather than to browser/live verification.

## Connections to Existing Knowledge
- `jengo-knowledge-private/knowledge/a client-type-category-image-block-869ehd33g-pr959-reconciled-review.md` (memory) — the same task's round-1 reconciliation.
- General family: CLAUDE.md's "headless orchestration verification" bullet list, which repeatedly stresses confirming the REAL code path (deployed commit SHA, real routing, real DB state) over a plausible-sounding one.

## Actionable Takeaways
- When implementing a reviewer-requested one-line fix, spend the extra 5 minutes to trace the actual route before treating the review's file:line citation as ground truth — especially in codebases with more than one controller per resource name.
- Keep an explicitly-sent-but-technically-unnecessary field in a save payload when it matches an established sibling pattern and costs nothing — defense in depth is fine, but state the true risk level honestly in the PR/ClickUp comment instead of overstating a fixed "bug."
