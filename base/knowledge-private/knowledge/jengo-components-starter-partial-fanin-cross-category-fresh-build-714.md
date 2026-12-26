---
title: jengo-components starter tier - nextjs-app (714) is a PARTIAL fan-in, mixing real predecessors with one cross-category fresh-build ingredient
date: 2026-08-26
category: clickup-refinement
status: active
---

## Context

Refining task 714 ("jengo-components: Build nextjs-app starter template"), the third member of
the "starter tier" documented in
[[jengo-components-starter-template-tier-fans-in-multiple-predecessors-712]] (712
react-vite-dotnet, 713 node-api, 714 nextjs-app, 715 wordpress-plugin, all JengoWork list 3).

## The gap

712 and 715 read as two opposite extremes: 712 fans in fully to four existing sibling extraction
tasks (a pure sequencing/HARD-PREDECESSORS problem); 715 has zero sibling coverage for either of
its two named ingredients (pure in-scope fresh-build). 714 is neither - it's a genuine hybrid.

714's body names two ingredients from the existing catalog (react/auth -> #700, react/layout ->
#699, both real, both still unbuilt - same resolution method as 712) plus a third requirement
stated functionally rather than as a component name: "auth wired to a Next.js API route". This
third piece has no matching sibling task and no matching COMPONENTS.md category - node/auth
exists but its cataloged components (`jengo-platform-api/src/utils/jwt.ts` + `password.ts`,
`jengo-web/backend/src/lib/pkceSession.ts`) are all Express/generic-Node backends, not Next.js
Route Handlers, so there's no direct copy-source and no predecessor task ID to cite.

Treating 714 as fully covered (like 712) would invent a fake predecessor task ID for the auth
backend that doesn't exist. Treating it as fully uncovered (like 715, moving straight to
in-scope-build for everything) would miss the two real, citable predecessors (#700/#699) that DO
exist and genuinely block frontend consumption.

## The resolution

Evaluate each named ingredient of a "Build X starter" task independently, not the task as a
whole:
- Ingredients with a real COMPONENTS.md category + sibling extraction task -> HARD PREDECESSOR,
  cite the task ID (712's pattern)
- Ingredients with no matching category/sibling anywhere in the cluster -> in-scope fresh-build,
  patterned after the *closest* related catalog entry even if it's a different stack/category
  (715's pattern) - for 714, that's node/auth's JWT/password utilities as a reference pattern for
  a Next.js Route Handler implementation, not a literal port
- A single starter task can and should carry both kinds of Done-when items side by side

## Principle

"Build X starter" tasks in this cluster are not uniformly full-fan-in or uniformly
zero-coverage - check coverage per-ingredient. A functionally-worded ingredient ("auth wired to
a Next.js API route" rather than a named component) is itself a signal to check hard before
assuming it maps to an existing predecessor - it may need the fresh-build treatment even when
sibling ingredients in the same task get the predecessor treatment.

## Connections

- [[jengo-components-starter-template-tier-fans-in-multiple-predecessors-712]] - parent
  starter-tier doc; full-fan-in case.
- [[jengo-components-starter-wordpress-plugin-no-sibling-coverage-715]] - zero-coverage case;
  714 sits between these two as the hybrid.
- [[jengo-components-extraction-cluster-hard-predecessor-676]] - parent cluster doc.
