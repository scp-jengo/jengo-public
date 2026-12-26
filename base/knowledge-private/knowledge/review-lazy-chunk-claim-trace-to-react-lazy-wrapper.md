---
title: Verifying a "lazy-loaded chunk" claim requires tracing to the React.lazy() wrapper, not the direct importer
source: task 869eaxbyn (a client Insights PR #729, 3D parts assembly view)
type: pattern
date_integrated: 2026-07-29
tags: [code-review, frontend, bundle-splitting, react, verification-technique]
relevance_to_jengo: adds a reusable review technique to the code-review protocol's family of named checks (SCOPE CHECK, DEFERRAL-TARGET CHECK, etc.) for a specific, recurring claim type — "library X loads as a lazy chunk"
---

# Verifying a "lazy chunk" claim: trace to the React.lazy() wrapper

## Core Claim

A PR's explicit review instruction was: "Confirm `three` loads as a lazy chunk." Checking only
the file that directly `import`s the heavy library (`AssemblyViewer.jsx: import * as THREE from
'three'` — a static import) would have produced a false CHANGES-REQUESTED verdict, because that
file's import statement alone says nothing about bundle splitting. The real answer lives one or
two hops further up the import graph, wherever a `React.lazy(() => import(...))` boundary
actually exists.

## The Chain in This Case

- `AssemblyViewer.jsx` — statically imports `three` (`import * as THREE from 'three'`)
- `Parts3DPanel.jsx` — statically imports `AssemblyViewer.jsx`
- `TypeEdit.jsx` — `const Parts3DPanel = React.lazy(() => import('../../components/Parts3DPanel'))`,
  wrapped in `<Suspense>`

Only the third file makes the first two "lazy." Vite (and webpack) splits at the dynamic
`import()` boundary and pulls in everything transitively imported by that module, including
`three`. Reading `AssemblyViewer.jsx` in isolation and seeing a static `import * as THREE` would
look like a violation of "must be a lazy import" — it isn't, because splitting is a property of
the import GRAPH's entry point, not of any single file's import statement.

## Implications for Jengo

When a review instruction says "confirm X is lazy-loaded" / "confirm X doesn't bloat the main
bundle":
1. Find every static import of the named library (`grep -rn "from '<lib>'"`).
2. For each importing file, walk UP the import graph (who imports this file?) until either
   (a) a `React.lazy()` / dynamic `import()` boundary is found above it, or (b) the trail
   reaches a page/route/entry file with no such boundary — which is the real violation.
3. Only (b) is a legitimate CHANGES REQUESTED finding. A static import several hops below a
   `React.lazy()` boundary is correct, expected, and exactly how code-splitting is supposed to
   look — flagging it would be a false positive.
4. Cheap independent confirmation when available: `npm run build` and check the build output's
   chunk list for a separate chunk containing the library, and confirm it's absent from the
   main/entry chunk.

## Connections to Existing Knowledge

Same family as the review protocol's other named verification branches (e.g.
`review-compiled-dist-twin-drift-false-scope-creep.md`, which also warns against judging a
file's diff in isolation without tracing to where the real signal lives). Both are instances of
a general principle: **a claim about a system-level property (bundle inclusion, drift, scope)
cannot be verified by reading a single file's diff — trace to the actual mechanism that produces
the property.**

## Actionable Takeaway

Add "trace to the `React.lazy()`/dynamic-`import()` boundary, not the direct importer" to the
mental checklist whenever a task's own "how to review" section calls out a lazy-loading /
bundle-size requirement.
