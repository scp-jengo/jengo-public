---
title: Vite/TS frontend can import a repo-root JSON fixture outside its own project root without duplication
source: task 1022 (JengoWork board 27, sinema)
type: tool
date_integrated: 2026-08-31
tags: [vite, typescript, tsconfig, frontend, single-source-of-truth, sinema]
relevance_to_jengo: sinema's ARCHITECTURE.md is explicit that the edit-spec JSON is "the only contract" shared by the renderer, the AI director and the timeline editor UI — any frontend fixture/sample referencing that contract must stay derived from the one canonical file, not a hand-copied duplicate that can drift silently.
---

# Vite/TS: import JSON from outside the project root as a typed single source of truth

## Core Claims
1. A Vite + TypeScript frontend (project root `frontend/`) can directly `import` a `.json` file that lives OUTSIDE that root (e.g. a repo-root `samples/*.json` or `docs/*.json`) and have it work in both `tsc --noEmit` and `vite build`, with zero runtime fetch and zero dev-server `fs.allow` config.
2. Two tsconfig changes are required: `"resolveJsonModule": true` in `compilerOptions`, and the JSON file's own path added to the top-level `"include"` array (e.g. `"include": ["src", "../samples/sample.editspec.json"]`) — `include` only needs the specific file(s), not a wildcard over the whole external directory.
3. Rollup/Vite (used by `vite build`) resolves and inlines the JSON content into the JS bundle at build time; there is no dev-server "serve a file outside root" security restriction to work around here because this is a module import, not a static asset request.
4. TypeScript infers a structural type from the JSON's actual shape; it is safe to assert that inferred type as the project's own domain interface (`raw as EditSpec`) when the JSON is hand-authored to already match that interface.

## Key Concepts
- **Single source of truth for a cross-cutting spec file**: when a JSON document is the shared contract between multiple parts of a system (backend renderer, AI director, frontend editor — sinema's `docs/edit-spec.schema.json` / `samples/sample.editspec.json`), any frontend fixture derived from it should import the canonical file directly rather than maintaining a duplicated copy under `frontend/public/` or `frontend/src/`, which WILL drift silently the next time the canonical sample changes.
- **`resolveJsonModule`**: TS compiler option that allows `import x from './f.json'` to type-check; without it, `tsc` reports `TS2307: Cannot find module`.

## Architecture / Mechanism
Verified concretely on `sinema/frontend` (tsconfig `moduleResolution: "bundler"`, `module: "ESNext"`):
```json
// frontend/tsconfig.json
{
  "compilerOptions": { "...": "...", "resolveJsonModule": true },
  "include": ["src", "../samples/sample.editspec.json"]
}
```
```ts
// frontend/src/sample.ts
import raw from '../../samples/sample.editspec.json';
import type { EditSpec } from './types';
export const sampleSpec: EditSpec = raw as EditSpec;
```
Both `npx tsc --noEmit` and `npx vite build` succeed with this in place; the JSON content lands directly in the production JS bundle (verified: `dist/assets/index-*.js` grew to include the sample's ~50 lines of JSON, no separate network request needed to render it).

## Implications for Jengo
For any repo with an explicit "one document, many consumers" architecture note (sinema's `ARCHITECTURE.md`: "The edit-spec ... is the only contract"), prefer this direct-import approach over copying a fixture into `public/` + `fetch()` at runtime whenever the fixture is small, build-time-static, and TypeScript-typed — it removes an entire class of "sample went stale because nobody remembered to re-copy it" bugs, and it's cheaper to verify (no runtime fetch to mock/await in tests).

## Connections to Existing Knowledge
- Related to the general "grep for the canonical source before duplicating a fixture" instinct already used elsewhere in review sessions (avoid drift between a copied test fixture and the schema it's supposed to match).

## Actionable Takeaways
- When a task asks for "a hardcoded sample renders read-only" against a schema-driven repo, check first whether the canonical sample already lives in the repo (it usually does, as a schema-example file) and wire it in via `resolveJsonModule` + `include`, instead of asking "should I duplicate this file into the frontend."
