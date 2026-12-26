---
name: a client-type-category-sibling-data-present-ui-removed-3052
description: a client Insights refinement task 3052 (type/category pages look empty) found both pages already compute sibling-type/sibling-category data server-side, but the UI section was deliberately removed weeks earlier
metadata:
  type: project
---

Task 3052 ("the type page looks a bit empty ... show the other types from the category
above it") looked like it would need new backend work (computing sibling types/categories).
An Explore investigation of `a client-platform` found the opposite: both render paths already
compute and embed the exact sibling data, and only the UI for it was removed.

- Type page renders fully in PHP (`wordpress/theme/single-bcc_type.php`). `$sibling_type_cards`
  is built at ~L589-611 and already added to the embedded JSON at ~L843. Its UI was intentionally
  stripped on 2026-08-13 per an in-file comment (~L882-888: "the type page was rebuilt in PHP
  with the category-page layout ... the old bdb-ch-hero and the bars that followed it (Related
  types, The Register) are gone"). The React `TypePage.tsx` that still reads this same data
  (~L175-207) is dead code - `PublicRouter.tsx:42-44` documents that the `bi-type-data` reader
  was removed when the page moved to server-rendered PHP.
- Category page is React-rendered (`CategoryPage.tsx`, mounted via `PublicRouter.tsx`).
  `relatedCats` sibling-category data is computed in `taxonomy-bcc_category.php` (~L313-317,
  444-463, 592-597) and present in `BiCategoryPageData`, but its render was removed too
  (comment at `CategoryPage.tsx:8`, "Continue Exploring" removed).

**Why:** A recent, deliberate simplification pass (2026-08-13) stripped these sections from both
pages for a "page feels empty" reason that itself now reads as the SAME feedback surfacing again
from a different angle - simplifying removed a genuinely useful navigation aid, not just noise.
Whoever files or reviews a "page X looks sparse" a client-platform task should check for this
pattern before assuming new logic is required.

**How to apply:** Before speccing a UI addition on a a client-platform public page as needing new
backend/data work, grep the page's own JSON-embedding block (`<script id="bi-...-data"
type="application/json">` in the `.php` template) and the paired React component's top-of-file
comments for evidence the data already exists and a section was deliberately removed. If found,
scope the task as UI-only (reuse the existing card-slider pattern, e.g. `bdb-cat-nav-card`) and
flag in Technical notes that this reverses a specific recent decision, so the implementer/reviewer
isn't surprised to find the "old" code nearly untouched.

See also [[a client-insights-react-frontend-public-css-dead-copy-3006]] (a sibling case of
this same repo carrying dead/unused React code alongside the real render path) and
[[stale-comment-claiming-shared-content-locates-missing-wiring]].
