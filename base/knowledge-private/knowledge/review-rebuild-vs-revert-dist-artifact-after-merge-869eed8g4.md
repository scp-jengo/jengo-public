---
title: Rebuild-vs-revert a committed dist bundle after resolving a merge conflict
type: pattern
date_integrated: 2026-08-08
relevance_to_jengo: refines an existing review checklist item (GENERATED-ARTIFACT REBUILD OVERSPILL) with the decision rule for the opposite case — when the rebuild IS the correct thing to commit, not noise to revert.
---

# Rebuild-vs-revert a committed dist bundle after resolving a merge conflict

## Core Claims

1. A repo that commits its frontend build output (`wwwroot/assets/*.js`/`*.css` + `index.html`) alongside source will get a fresh content hash every time `npm run build` runs, regardless of whether anything meaningful changed.
2. Whether that fresh hash should be committed or reverted after resolving a merge conflict depends entirely on whether the merged-in commits touched frontend source — not on pattern-matching against a prior "revert, it's unrelated churn" precedent from a different merge.
3. This same repo already hit the "revert, unrelated churn" case once (task 869e8wk2c: a version-tracking PR touched only backend files, so a `npm install` before push still regenerated wwwroot hashes with zero real content change — correctly reverted per that session's own AGENT_PROGRESS.md note).

## Key Concepts

- **Merge-triggered rebuild**: when resolving a PR's merge conflict against a moved-forward base branch requires pulling in sibling commits, and those siblings touched frontend source, rebuilding the bundle is not optional cleanup — the previously-committed bundle is now stale relative to the merged source tree.
- **Churn-only rebuild**: rebuilding when the source tree is otherwise identical, purely because a tool run (npm install, a different build environment) produced a different hash for byte-identical output. This is the case the existing "GENERATED-ARTIFACT REBUILD OVERSPILL" check guards against.

## Architecture / Mechanism


## Implications for Jengo

Before deciding to commit or revert a regenerated dist/bundle hash after a merge:
1. Diff the merged-in commits' file list (`gh api .../compare/<merge-base>...<other-branch> --jq '.files'`).
2. If any file in that list is a frontend source file feeding the bundle → the new bundle hash reflects real, needed content. Commit it.
3. If the merged-in commits touched only backend/unrelated files → the new hash is pure churn from the build tool. Revert it (`git checkout -- <bundle-path>` or diff-line-count check per the existing GENERATED-ARTIFACT REBUILD OVERSPILL protocol).

## Connections to Existing Knowledge

- Refines/complements the GENERATED-ARTIFACT REBUILD OVERSPILL check (Windows autocrlf false-positive) already embedded in the review protocol — that check is about filtering out files with zero real diff lines; this note is about the case one layer up, where the rebuild *should* happen and *should* be committed because real source changed.
- Companion to `responsive-css-text-squeeze-without-horizontal-scroll.md` (same repo, same day, PR #6 — the mobile fix that ended up being the source of this merge conflict).

## Actionable Takeaways

- Don't apply a prior "revert the regenerated bundle, it's unrelated" precedent from a different task/merge without re-checking: the correctness of that call is merge-specific, not repo-wide.
- When a merge conflict resolution pulls in sibling commits, always ask "did any of those commits touch a file that feeds this bundle?" before deciding to keep or discard a fresh build.
