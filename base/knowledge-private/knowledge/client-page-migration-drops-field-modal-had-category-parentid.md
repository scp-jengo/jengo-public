---
title: Full-page migration silently regressed a field the old modal already got right
source: task 869ehe45z, a client-platform, 2026-08-12
type: pattern
date_integrated: 2026-08-12
tags: [a client-platform, react, full-replace-put, page-migration, regression, admin-edit-form]
relevance_to_jengo: recurring risk class distinct from the existing opt-in-wiring-gap family — worth checking whenever a full-page component's own comment says it "replaces" an older modal/inline form
---

# Full-page migration silently regressed a field the old modal already got right

## Core Claims
1. `backend/frontend/src/pages/admin/CategoryEditPage.jsx` (full-screen edit page, mounted 2026-06-30 per its own header comment: "Replaces the inline modal previously used by the categories list") builds its form state from the GET response without `parentCategoryId`, then PUTs the whole form back with `PUT /flex/categories/{id}` — a full-replace endpoint.
2. The backend's `FlexCategoriesController.Update()` correctly implements full-replace PUT semantics: `else if (!request.ParentCategoryId.HasValue && category.ParentCategoryId.HasValue) { category.ParentCategoryId = null; category.Level = 0; }` — an omitted parent is treated as "move to top level," not "leave unchanged." This is the right contract for a PUT; the bug is entirely on the frontend side.
3. The **older** `CategoryFormModal.jsx` — the exact component `CategoryEditPage.jsx`'s own comment says it replaces — already carries `parentCategoryId` correctly (`form.parentCategoryId = initial?.parentCategoryId || null`, with a picker UI at lines 98-111). The new page never carried this behavior forward when superseding the modal.
4. This caused a live data-corruption incident on app.test (2026-08-12 18:34 UTC): saving "Founding Racers & Brescia" (a subcategory of "The Classic Era") promoted it to top level, changing the homepage's displayed collection count. Data was repaired via PATCH (the sibling endpoint, which only re-parents when `ParentCategoryId` is explicitly supplied — safe by construction).

## Key Concepts
- **Full-replace PUT vs partial PATCH**: this codebase has both (`FlexCategoriesController.Update` = PUT, full replace; `Patch` = PATCH, only touches supplied fields). PUT correctness is entirely the caller's responsibility to send every field it doesn't want cleared. A frontend form that doesn't load a field into state cannot round-trip it through PUT — the field silently reads as "clear this."
- **Page migration field regression**: distinct from the already-documented `opt-in-wiring-gap` family (a NEW entity type/feature never wired into an existing registry). Here the feature already existed and worked in the component being replaced — the regression is a full rewrite dropping something the old code had, not a forgotten new addition.

## Architecture / Mechanism
When a full-screen page is introduced to replace a modal/inline form for the same entity, the new component's form-state shape is usually written fresh rather than diffed field-by-field against the old one. Any field the old form silently handled (loaded on mount, included in payload, no dedicated UI needed if read-only) is easy to drop because nothing in the new component's JSX visibly references it — there's no compile error, no visual gap, nothing wrong until the next save of an entity where that field's default value differs from its current value (here: any subcategory, since default/omitted = top-level but current = nested).

## Implications for Jengo
When refining or reviewing a task on a component whose own header comment says it "replaces" an older modal/inline form for the same entity: diff the new component's form-state object against the old one's, field by field, rather than trusting that the new JSX looks complete. The old component (even if slated for removal) is a working reference implementation and often the fastest way to find exactly what "no visible field, but load-and-preserve on save" behavior was quietly dropped.

## Connections to Existing Knowledge
- Distinct from, but adjacent to, the `opt-in-wiring-gap` pattern family (e.g. `a client-change-revert-new-entitytype-opt-in-wiring-gap.md`, `admin-dashboard-card-list-role-filter-gap.md`) — that family is about a NEW thing never being wired in everywhere; this is about an EXISTING working thing being dropped during a rewrite.
- Same root mechanism as `a client-undo-bundle-869eg2unh-refined.md` and other "full-replace PUT/save drops a field" bugs already seen on this board, but this is the first confirmed instance where a superseded sibling component proves the fix pattern already existed in the same codebase before the regression was introduced.

## Actionable Takeaways
- When a component's comment/PR references "replaces X" or "migrated from Y," grep the old component (X/Y) for its form-state shape and diff it against the new one before treating the new one's field list as complete — this is cheap and catches exactly this class of bug.
- When reviewing any admin edit page that calls a full-replace PUT, confirm every field the entity has (not just every field with a visible input) is captured on load — a field can be "silently preserved" (loaded, sent back unchanged, no UI) without ever appearing in the JSX, and it's precisely those fields that are easiest to drop in a rewrite.
