---
title: jengo-components starter-tier tasks can have asymmetric predecessors — some category folders have a real extraction task, others have none at all
date: 2026-08-26
category: clickup-refinement
status: active
---

## Context

Refining task 713 ("jengo-components: Build node-api starter template"), the node-api sibling of
the "starter template" second tier documented in
[[jengo-components-starter-template-tier-fans-in-multiple-predecessors-712]]. That doc's pattern
(712, react-vite-dotnet) found all four named category folders (react/auth, react/layout,
dotnet/auth, dotnet/billing) resolved cleanly to real, already-refined sibling extraction tasks
(#700, #699, #683, #703) — a HARD PREDECESSORS list with symmetric coverage.

## The gap

713's body named three categories: node/auth, node/api, node/ai. Grepping every JengoWork list
this cluster spans (1, 3, 5, 11 — confirmed exhaustive as of this session) for a "jengo-components:
Extract X to node/..." task found only ONE: #717 (Semantic Cache -> node/ai, refined but unmerged).
**No task exists anywhere for node/auth or node/api.** Unlike 712, coverage here is asymmetric —
one category has a real predecessor, two have none.

Worse, COMPONENTS.md's own node/auth and node/api rows cite `jengo-platform-api/src/*.ts` as the
source — but that repo doesn't exist on GitHub under `<github-org>` or `owner` (independently
re-confirmed this session; first found by #717's own investigation for a different node/ai
component). What DOES exist locally is `C:\jengo\jengo-platform-api`: a dist-only deploy folder
(`node_modules/`, `dist/`, `prisma/`, zero `.git`, zero `src/`). Its `.js.map` files under `dist/`
point at `../../src/utils/jwt.ts` etc. but carry no `sourcesContent` — the original TypeScript is
genuinely unrecoverable, not just inconveniently located. The compiled `dist/*.js` output is real,
readable (comments intact, just type-stripped, not minified) and directly usable as a source to
pattern the starter's JWT/error-handler/Prisma code from — just not "real source copied verbatim"
the way #717/#703/etc. require of a normal extraction task.

## The pattern to reuse

When refining any "Build X starter" task in this tier (or a future one):
1. Don't assume a starter's named category list will have 712's clean 1:1 mapping to existing
   sibling extraction tasks. Grep exhaustively across every board the cluster spans (currently 1,
   3, 5, 11) for each category folder name — some may resolve to a real task, some may resolve to
   nothing at all.
2. A category with NO extraction task and a COMPONENTS.md source that turns out to be a
   dist-only/no-repo project (check `gh api repos/<org>/<name>` for 404, then check the source path
   locally for `.git`/`src/` presence) means the starter task itself has to do first-generation
   extraction work, not just assembly — scope Done-when accordingly and name the compiled-output
   caveat explicitly in Technical notes so the implementer doesn't waste time hunting for a `.ts`
   source that isn't there.
3. Only name a HARD PREDECESSOR for the categories that genuinely have one (here: #717 for the
   node/ai piece only) — don't block the whole task on a predecessor that doesn't exist for two of
   its three named categories.

## Connections

- [[jengo-components-starter-template-tier-fans-in-multiple-predecessors-712]] — the tier this
  extends; that doc's pattern assumed symmetric real-predecessor coverage, this doc's finding is
  that coverage can be partial or absent per category.
- [[jengo-components-extraction-wrong-tech-stack-and-cross-category-merge-722]] — first found
  `jengo-platform-api` is dist-only with no `.git`/`src/` (for a different category, dotnet/security
  vs. node/auth+api here); this session independently re-confirmed the same finding and added the
  sourcemap-has-no-sourcesContent detail proving the TS source is unrecoverable, not just misfiled.
- [[jengo-components-extraction-cluster-file-only-on-feature-branch-717]] — first confirmed no
  `jengo-platform-api` GitHub repo exists under <github-org> or owner at all.
