---
title: jengo-web committed dist/ + autocrlf produces false-positive git status noise
source: task 869enk23g (jengo-web, PayloadTooLarge fix)
type: pattern
date_integrated: 2026-08-22
tags: [git, jengo-web, build-artifacts, autocrlf, worktree]
relevance_to_jengo: jengo-web (and likely other repos with the same "commit dist/ for deploy" convention) needs a specific staging discipline to avoid shipping a huge unrelated diff after any local build
---

# jengo-web committed dist/ + autocrlf produces false-positive git status noise

## Core Claims
1. `jengo-web`'s `backend/dist/` and `frontend/dist/` are tracked in git (confirmed via `git log --oneline -- backend/dist/server.js`, commits like "build: rebuild dist after merge") — this is the deploy convention for this repo, not an accident.
2. Running `npm run build` (backend `tsc`, frontend `vite build`) after a fresh `git worktree add` regenerates every `dist/*.js` file, and with `core.autocrlf=true` on this host, `git status --short` then flags EVERY regenerated file as modified (`M`) — even files whose source was never touched.
3. `git diff <file>` for those untouched files is EMPTY (only a "LF will be replaced by CRLF" warning, no content diff) — `git status`'s dirty flag there is purely a line-ending artifact of the working-tree checkout, not a real content change. `git diff --stat` across the whole repo cleanly separates real changes (files whose source you actually edited) from this noise.
4. Frontend `dist/assets/*.js` files are content-hashed by Vite — rebuilding after any source change always produces a NEW hash filename (old one shows as deleted, new one as untracked). This part IS a real, expected change to commit, not noise.

## Key Concepts
- **Committed build output**: some project repos (jengo-web is one) commit `dist/` directly for deployment instead of building in CI — check `git log -- <dist-path>` before assuming a `dist/` folder is gitignored.
- **autocrlf line-ending noise**: `core.autocrlf=true` rewrites LF→CRLF on checkout; a full rebuild re-touches every file's line endings even when content is identical, which `git status` reports as modified but `git diff` correctly shows as empty.

## Architecture / Mechanism
After `git worktree add` + `npm install` + `npm run build` in a worktree, `git status --short` can show 30-40+ modified `dist/*.js` files. Before staging anything:
1. Run `git diff --stat` (not `git status`) to see which files have REAL content changes.
2. `git add` only the source files you edited + the `dist/` files that show real diff content + any newly-hashed frontend asset + the now-stale asset (as a deletion, via `git rm --cached` if `git add` doesn't pick up the delete correctly).
3. Never `git add -A` or `git add dist/` blindly — it stages the line-ending noise for 30+ unrelated files, producing an unreviewable PR diff.

## Implications for Jengo
- Before opening a PR in jengo-web (or any repo with committed build output), always diff-check before staging, not just `git status`.
- This generalizes: any repo with committed build artifacts + `autocrlf=true` on this host has the same trap. Check `git log -- <dist-or-build-path>` first to know if the convention applies.

## Connections to Existing Knowledge
- Complements the existing "stage only the exact paths you changed" discipline already documented for shared meta-repos (`jengo-integration.md` Phase 7) — same root principle (don't blindly `git add -A`), different trigger (autocrlf noise vs. concurrent-writer races).

## Actionable Takeaways
- When working in jengo-web (or a repo confirmed to commit its `dist/`/build output), run `git diff --stat` before `git add` and stage only files with real content changes, plus any legitimately new/deleted content-hashed frontend assets.
