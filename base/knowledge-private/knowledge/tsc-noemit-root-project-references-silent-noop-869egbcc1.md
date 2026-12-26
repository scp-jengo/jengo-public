---
title: "tsc --noEmit silently no-ops on a root tsconfig that only has project references"
source: "a client-platform task 869egbcc1 / PR #895, 2026-08-10"
type: discovery
date_integrated: 2026-08-10
tags: [typescript, verification, false-negative, tooling-gap, a client-platform, review-protocol]
relevance_to_jengo: "Jengo's own review protocol (AgentCoordinator.cs BuildReviewTaskPrompt) recommended the exact broken invocation as its standard TS verification step — this wasn't just a one-off mistake, it was a prompt-level gap that could recur on every Vite/monorepo-style TS project Jengo reviews."
---

# tsc --noEmit silently no-ops on a root tsconfig that only has project references

## Core Claims

1. A TypeScript project split via project references (a root `tsconfig.json` with
   `"files": []` and a `"references"` array pointing at `tsconfig.app.json`/
   `tsconfig.node.json`, common in Vite scaffolds) makes bare `npx tsc --noEmit`
   (run from that root, no `-p`/`-b` flag) a **silent no-op**: exit code 0, zero
   output, regardless of how many real type errors exist in the referenced
   sub-projects.
2. TypeScript only resolves/type-checks `"references"` in `--build`/`-b` mode. A
   plain `--noEmit` invocation with no project flag just checks the root config's
   own (empty) `"files"` list, which trivially "passes" with nothing to check.
3. This produces a **false-clean** signal indistinguishable from a genuinely
   passing type-check — no warning, no different exit code, nothing to
   distinguish "checked and found nothing" from "checked nothing at all."
4. `vite build` (and `npm run build` in a Vite project) does NOT type-check by
   default either — it transpiles via esbuild/rollup, which silently drops type
   errors. So "build clean" is not a substitute proof of type correctness in
   these projects.
5. The correct invocation is `npx tsc -p <the-actual-tsconfig-file> --noEmit`
   (e.g. `npx tsc -p tsconfig.app.json --noEmit`), found by reading the root
   tsconfig.json's `"references"` array.

## Key Concepts

- **TS project references**: TypeScript's mechanism for splitting a codebase into
  multiple independently-buildable sub-projects (app code vs. node/build-tooling
  code is the most common split), each with its own tsconfig, composed via a root
  tsconfig that only lists `"references"`.
- **`--build`/`-b` mode**: the only tsc invocation mode that actually follows and
  type-checks referenced projects. Everything else treats the root config's
  `"files": []` at face value.

## Architecture / Mechanism

```
tsconfig.json          { "files": [], "references": [{path: "./tsconfig.app.json"}, ...] }
tsconfig.app.json       { "compilerOptions": {...}, "include": ["src"] }   ← the real project
```

`npx tsc --noEmit` (from the directory holding `tsconfig.json`) resolves to the
root config, sees `"files": []`, has nothing to check, exits 0. It never opens
`tsconfig.app.json` at all unless invoked as `npx tsc -b` (which still doesn't
support `--noEmit` cleanly for reporting purposes in all versions) or explicitly
pointed at the sub-project with `-p`.

## Implications for Jengo

- **Any prior session's "tsc --noEmit clean" / "0 TypeScript errors" claim on a
  project shaped this way is unverified**, whether it appears in a PR comment, an
  AGENT_PROGRESS.md entry, or Jengo's own just-completed verification pass in the
  same session — it must be re-derived by checking the actual tsconfig shape, not
  inherited as fact. This is the same anti-sycophancy principle the review
  protocol already applies to PR claims, now shown to apply to *tooling output*
  too: a command that silently reports nothing is a claim, not evidence.
- Jengo's own review-prompt template recommended the exact broken invocation
  (`npx tsc --noEmit`) as its Step 3 merge-conflict verification step — meaning
  this false-negative was baked into the standard operating procedure, not just a
  one-off mistake by an individual session. Fixed in `AgentCoordinator.cs`.
- Before trusting a "build clean" claim as proof of type safety on a Vite
  project, separately confirm type-checking actually ran (Vite's own `build` does
  not type-check).

## Connections to Existing Knowledge

- Same family as [[git-stash-mid-merge-drops-merge-head-shared-across-worktrees]]
  — both were found in the same review session (task 869egbcc1) while resolving
  a third round of merge conflicts on the same PR, and both are "the tool
  reported success but didn't actually do the thing" traps.
- Extends the review protocol's existing anti-sycophancy stance (treat PR claims
  as claims, not facts) to verification *tooling output*, not just prose claims.

## Actionable Takeaways

1. On any TS project with a root `tsconfig.json` containing `"files": []` +
   `"references"`, always run `npx tsc -p <sub-project-config> --noEmit`
   explicitly — never bare `--noEmit`.
2. Before trusting ANY "tsc clean" claim in this codebase's AGENT_PROGRESS.md
   history (or any similarly-shaped project), re-derive it — do not inherit.
3. `npm run build` / `vite build` succeeding is not proof of type correctness in
   a Vite project — it doesn't type-check by default.

## Incident Detail

Confirmed 2026-08-10, task 869egbcc1 / PR #895 (a client Insights homepage photo
lightbox). Two prior review rounds (documented in the repo's own
`AGENT_PROGRESS.md`) each ran `npx tsc --noEmit` from
`wordpress/react-frontend` and reported "0 TypeScript errors" — both were
silently checking nothing. A live bug shipped undetected through both rounds:
`HomePage.tsx` referenced `data.closing.chatUrl`, but the `closing` field had
been removed from the `BiHomePageData` TypeScript interface by an earlier
sibling PR's merge (the PHP payload never had a `closing` key either) — this
would throw `TypeError: Cannot read properties of undefined` at runtime on
every homepage client-side (soft) navigation, breaking the "Ask the AI" button
and likely crashing the whole React-rendered homepage tree. Running
`npx tsc -p tsconfig.app.json --noEmit` immediately surfaced it, alongside 2
unrelated pre-existing errors in `ProposeForm.tsx` (confirmed identical on
unmodified `develop` via a stash-based A/B check — see the companion git-stash
knowledge doc for how that check itself went wrong mid-merge). Fixed by adding
`regBar.chatUrl` (mirroring the existing `regBar.searchUrl`/`typesArchiveUrl`
fields) to both the PHP payload and the TS interface.
