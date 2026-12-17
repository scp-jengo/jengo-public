---
title: Vite and TypeScript can import a repo-root JSON file outside the frontend root
type: pattern
tags: [vite, typescript, tsconfig, single-source-of-truth]
---

# Import a JSON file from outside the Vite project root as a typed single source of truth

## Claims

1. A Vite plus TypeScript frontend (root `frontend/`) can `import` a `.json` file outside that root (for example `samples/x.json` at the repo root) and it works in both `tsc --noEmit` and `vite build`, with no runtime fetch and no dev-server `fs.allow` change.
2. Two tsconfig changes are needed: `"resolveJsonModule": true`, and the file's path added to `"include"` (just that file, no wildcard).
3. Vite/Rollup inlines the JSON into the bundle at build time. This is a module import, not a static asset request, so the dev-server restriction on files outside root does not apply.
4. TypeScript infers a structural type from the JSON; asserting it as the domain interface (`raw as Spec`) is fine when the JSON is hand-authored to match.

## Why it matters

When one JSON document is the contract shared by several parts of a system (renderer, AI, editor UI), a frontend fixture derived from it should import the canonical file instead of keeping a copy under `public/` or `src/`, which will drift silently.

```json
{ "compilerOptions": { "resolveJsonModule": true },
  "include": ["src", "../samples/sample.spec.json"] }
```
```ts
import raw from '../../samples/sample.spec.json';
import type { Spec } from './types';
export const sampleSpec: Spec = raw as Spec;
```
