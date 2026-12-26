---
title: jengo-web tracks compiled dist/ output — a fresh build after npm install shows 40+ files as "modified" purely from CRLF/LF churn
source: task 3348 (JengoWork, jengo-web robots.txt/CORS)
type: pattern
date_integrated: 2026-09-14
tags: [jengo-web, git, line-endings, worktree, build-verification]
relevance_to_jengo: repeats on every jengo-web backend task that needs a real `npm run build`/`tsc` verification in a fresh worktree
---

# jengo-web dist/ build CRLF churn masks the real diff

## Core Claims
1. `<github-org>/jengo-web` commits its compiled `backend/dist/*.js` output to git (not `.gitignore`d) — this repo's convention treats dist as a deploy artifact, not pure build output.
2. Core repo has `core.autocrlf=true`. Committed `dist/*.js` files are CRLF. `tsc` (via `npm run build`) always emits LF, regardless of `core.autocrlf`.
3. A fresh worktree with no prior `node_modules`/`dist` requires `npm install` before `npm run build` succeeds at all (fails with `Cannot find module 'openai'`/`vitest`/`@types/node` etc. otherwise — this is normal, not a code regression).
4. After that build, `git status --short` shows every single compiled `.js` file in `backend/dist/` as `M` (44 files in this session) — this looks like a huge unintended diff, but under default git settings (autocrlf normalizing on comparison) it is 100% line-ending noise for every file EXCEPT the one(s) whose *source* actually changed.

## Key Relations
- `git diff --stat` (default settings) correctly shows the noise as zero real changes for untouched files — trust this over a manual `git -c core.autocrlf=false diff` probe, which artificially reintroduces the line-ending mismatch as a fake diff (a self-inflicted false alarm, confirmed this session: the override made all 44 files look content-changed when only 1 actually was).
- `git diff <file>` (default settings) on a genuinely-touched file (e.g. `server.js` after editing `server.ts`) will still print a "LF will be replaced by CRLF" warning to stderr but shows the correct, real diff on stdout.

## Implications for Jengo
- When verifying a jengo-web backend change with a real `npm run build`, expect `git status --short` in `backend/dist/` to look alarming right after `npm install` + `npm run build` in a fresh worktree. Do NOT `git add -A`/commit that wholesale.
- Safe procedure: `git checkout -- backend/dist/` to discard the noise, then hand-patch (Read + Edit, preserving the file's existing CRLF line endings) only the specific compiled file(s) whose TypeScript source you actually changed, mirroring the same diff shown in the `.ts` source edit. Confirm with `git diff --stat` (default settings, no override) that only the intended file(s) show a real, small diff before committing.
- Never use `git -c core.autocrlf=false diff` as a "more thorough" check on this repo — it produces a false positive across the whole tree, not a stricter true one.

## Connections to Existing Knowledge
- Same family of "don't trust a diagnostic override, verify against the tool's default behavior" as `bash-tool-heredoc-odd-single-quote-count-unexpected-eof.md` and the git-checkout-other-ref-path warnings in jengo-integration.md Phase 7 — a read-only-looking diagnostic step corrupting the interpretation of the working tree.

## Actionable Takeaways
- On any jengo-web backend task requiring build verification: `npm install` (fresh worktree) → `npm run build` → immediately `git status --short`/`git diff --stat` (default settings) → if more than the touched file(s) show up, `git checkout -- backend/dist/` and hand-patch only the real change into the pre-existing compiled file via Edit, not a full rebuild-and-commit.
