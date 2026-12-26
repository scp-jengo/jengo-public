---
title: Opt-in resource creation needs an explicit confirmation gate AND a parent-owned refetch callback
source: JengoWork task 456 (coachingplatform, board 8) — "geen standaard meditatie-categorie; categorieen alleen via onboarding met bevestiging"
type: pattern
date_integrated: 2026-08-17
tags: [ui-pattern, confirmation-gate, react-state-ownership, seed-data, multi-tenant]
relevance_to_jengo: recurring shape across every "AI suggests, human confirms" feature (categories, template variables, content proposals) — the second half (parent refetch) is easy to miss because everything LOOKS correct without it
---

# Opt-in resource creation needs an explicit confirmation gate AND a parent-owned refetch callback

## Core Claims

1. A default/seed value baked into a shared initialization path (run for every tenant/user on
   every startup) is the wrong place to put an opt-in default — it silently reappears for every
   new instance even after the product decision changes to "ask first".
2. Splitting an "AI proposes X" endpoint into propose-only (no side effects) + a separate
   confirm-and-apply endpoint is the correct shape for any AI-suggestion-into-persisted-data flow,
   not just this one feature.
3. A frontend confirm button that calls the right endpoint and shows the right success message can
   still leave the UI stale, if the list it's supposed to update is owned by a PARENT component the
   child has no way to notify. This bug is invisible in code review — everything about the API call
   looks correct — and only surfaces by actually clicking through the flow live.

## Key Concepts

- **Universal seed vs. tenant-specific seed**: `TenantInitService.InitialiseerSchema` ran for
  every tenant (new and old) on every app restart and unconditionally called `VulCategorien`
  (seed "meditatie") whenever a tenant had zero categories. That single seed call was reused by
  THREE different call sites with three different intents: the legacy default tenant (wants
  "meditatie"), demo tenants edino/the owner (want their own category, and were doing a wasteful
  seed-then-immediately-remove dance to undo the universal seed), and brand-new signups (want
  nothing until the coach asks). Moving the seed out of the shared path and into the ONE call
  site that actually wants it (Program.cs, gated on `tenant.Slug == defaultSlug`) fixed all three
  at once and deleted the seed-then-remove workaround code as a side effect.
- **Propose/confirm split**: `POST /api/kennisbank/profiel` used to create AI-suggested categories
  directly as part of generating the profile — no confirmation step existed at all despite the
  product requirement ("altijd om bevestiging vragen"). Fix: the endpoint now returns
  `voorgesteldeCategorieen` (plain data, no DB writes) and a new `POST /categorieen/toepassen`
  endpoint does the actual creation, called only when the user clicks a real confirm button. The
  original endpoint's dedup/replace-untouched-default logic moved verbatim into the new endpoint —
  don't rewrite working logic when only its trigger changes.
- **Parent-owned list, child-triggered mutation**: `Beheer.tsx` (the sidebar shell) owns
  `categorieen` state, fetched once on mount. `Kennisbank.tsx` (rendered as a child tab) is where
  the confirm button lives and where the mutation actually happens. Without an explicit callback
  prop threaded from parent to child, the parent's state has no way to learn the mutation
  happened — the sidebar nav item for the new category simply doesn't appear until a manual page
  reload, even though the confirm call itself succeeded and the child's own success message
  displayed correctly. Fixed by lifting the fetch into a `useCallback` in the parent and passing
  it down as `onCategorieenGewijzigd`, called after a successful confirm.

## Architecture / Mechanism

```
Beheer.tsx (parent, owns `categorieen` state)
  useCallback laadCategorieen = () => haalCategorien().then(zetCategorieen)
  useEffect(laadCategorieen, [])              // initial fetch
  <KennisbankBeheer onCategorieenGewijzigd={laadCategorieen} />

Kennisbank.tsx (child, owns the confirm UI)
  async function bevestigCategorieVoorstellen() {
    const r = await pasCategorieVoorstellenToe(categorieVoorstellen)
    ...
    onCategorieenGewijzigd?.()                // <-- the callback that closes the loop
  }
```

Sidebar nav item visibility was ALREADY correctly reactive (`categorieen.map(c => ({...}))`
spread into the nav items array) — that part needed zero changes. The gap was purely "who tells
the state owner to refetch", not "does the render logic handle an empty/populated list correctly".

## Implications for Jengo

- When reviewing/implementing any "click to confirm, then it should appear elsewhere on the page"
  flow, explicitly trace: which component owns the list state that's supposed to update, and does
  the component performing the mutation have a way to reach it? A live click-through (not just a
  build-clean + code-read) is often the only way this surfaces, because the confirm call succeeding
  and displaying its own local success toast looks completely correct in isolation.
- When a task says "seed X only for tenant/user Y", check whether X is currently seeded from a
  path shared by multiple call sites (a generic init function called in a loop over every
  instance) before adding a conditional INSIDE that shared function — moving the seed call OUT to
  the one call site that wants it is usually cleaner and can delete adjacent workaround code that
  existed only to undo the shared seed's side effect for other call sites.
- The propose/confirm split is directly reusable for any other "AI suggests, human must approve"
  feature on this board (template variables, content proposals, category suggestions from other
  sources) — same shape: suggestion endpoint returns data only, a second endpoint takes the (or a
  filtered subset of the) suggestion back and persists it.

## Connections to Existing Knowledge

- [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]] — this fix was pushed
  directly onto the shared `feat/edino-demo-tenant` branch (PR #9), same pattern as every other
  board-8 task; merged with a concurrent sibling task's commit (455, unrelated scroll-CSS fix) that
  touched the same file (`Kennisbank.tsx`) — auto-merged cleanly with zero real conflict.
- [[coachingplatform-architecture-crud-template-and-tenant-schema-evolution]] — the
  `ContentCategorie`/`Meditatie` schema and the `TenantInitService`/`Seed.cs` seeding pattern this
  task modified.

## Actionable Takeaways

- Before shipping a "confirm to create" UI, click through it live once with the confirm endpoint
  UNMOCKED and check whether the newly-created resource appears anywhere else on the page without
  a manual reload — don't stop at "the API call fired and returned the right JSON".
- When multiple call sites share one seed/init function but want different outcomes, prefer moving
  the seed call to the specific call site that wants it over adding more conditionals to the shared
  function — it's usually a net deletion of code, not just a redistribution.
