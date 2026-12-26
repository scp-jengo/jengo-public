---
title: TaskManager folder-tree "testing failed" report not reproducible across 4 real-build checks — PWA/stale-tab cache is the leading suspect, not a code bug
source: JengoWork task 1550 (TaskManager)
type: pattern
date_integrated: 2026-09-06
tags: [taskmanager, jengowork, pwa, service-worker, verification, testing-failed, headless-verify]
relevance_to_jengo: TaskManager IS JengoWork — the app every orchestration session uses to read/post its own tasks — and it's a PWA (vite-plugin-pwa, injectManifest, custom sw.ts). A "testing failed" report on it can originate from the owner's own long-lived browser tab, not the deployed code.
---

# TaskManager folder-tree indentation: testing-failed report not reproducible

## Core Claims

1. Task 1550 (folder tree indentation) shipped via PR #69, merged to develop, reviewed
   APPROVE, and deployed to production (confirmed via `C:\buildagents\taskmanager\build-status.json`
   showing `deploy.commit` matching the merge).
2. the owner's testing-failed comment on the SAME deployed commit described a specific,
   plausible-sounding CSS defect: "the margin must come before the icon not after it ...
   the icons are still underneath each other" (i.e., icons not indenting with depth while
   titles do).
3. Re-verifying the EXACT deployed commit (same Sidebar.tsx/App.css bytes as origin/main)
   four independent ways — (a) an isolated static HTML+CSS harness with no React, (b) the
   real React app via `vite dev`, (c) the real PRODUCTION BUILD (`npm run build`) served
   through the real ASP.NET backend (byte-identical to what's actually deployed), (d) the
   same production build at a 390px mobile viewport with the off-canvas drawer open — all
   four showed CORRECT, consistent 18px-per-depth-level indentation for BOTH icon and title
   (measured: depth0=16px, depth1=34px, depth2=52px from the left edge, every time).
4. No code defect matching the report could be found. The most plausible explanation is a
   stale client-side asset: TaskManager is a PWA (`vite-plugin-pwa`, `injectManifest`
   strategy, custom `frontend/src/sw.ts`) — even with `self.skipWaiting()` +
   `clientsClaim()`, an already-open tab keeps running the JS it loaded at page-load time
   until it navigates/reloads; a long-lived tab (very plausible for a task-tracker app used
   all day) can look broken long after the fix has been live server-side.

## Key Concepts

- **Byte-identical verification, not "close enough".** The worktree was created from
  `origin/develop`; before trusting the test, `git diff origin/main origin/develop --stat`
  was checked to confirm `Sidebar.tsx`/`App.css` were NOT among the files that differ
  between develop and main (they weren't — only an unrelated `ApprovalsView` fix and
  `AGENT_PROGRESS.md` differed). This closes the "maybe I tested a slightly different
  version" gap that a diagnosis like this lives or dies on.
- **Real production build > dev server for this class of doubt.** `vite dev` bundles
  differently (unminified, HMR-aware) than `vite build`. Even though CSS box-model
  behavior shouldn't differ, when contradicting a human's direct test report, closing that
  gap (rebuilding `npm run build`, restarting the backend so it picks up the newly-created
  `wwwroot`, and re-testing through the real static-file-serving path with the real
  service worker registered) is cheap and removes a real category of doubt.
- **A backend process started before `wwwroot` exists won't serve it later.** ASP.NET
  Core's static-file middleware resolves `WebRootPath` at startup; building the SPA into
  `wwwroot` AFTER the backend is already running produces 404s on every route until the
  backend process is restarted. Looks like a build failure; is actually a process-restart
  gap.

## Architecture / Mechanism

`Sidebar.tsx`'s `renderFolder`/`renderBoard` apply `paddingLeft: depth * TREE_INDENT_STEP +
TREE_INDENT_BASE` on the OUTER `.tree-row` flex container (which wraps both the fixed-width
`.tree-prefix` icon span AND the title text inside one `<button>`). Because the padding is
on the container that holds both, both shift together by construction — there is no code
path in the current file where "margin after the icon" (only shifting the text) is even
representable. This is why 4 independent re-renders all agreed and none reproduced the
reported symptom.

## Implications for Jengo

- When a human's testing-failed report describes a CSS/layout defect that contradicts a
  direct re-read of the merged diff, don't assume the report is simply wrong OR blindly
  re-implement a guessed fix — reproduce the EXACT deployed commit through the REAL
  build/serve path (not just a mental read of the code, and not just `vite dev`) before
  concluding either way. If it can't be reproduced after real effort, say so explicitly
  with the measurements/screenshots, propose the most likely environmental cause, and
  route to `needs input` for a human re-check rather than closing outright OR shipping a
  speculative CSS change that risks a real regression to "fix" a phantom bug.
- For any PWA app in this ecosystem (TaskManager/JengoWork is the first, but the pattern
  generalizes), a "the live site still shows the old behavior" report is a two-branch
  diagnosis: (1) deploy pipeline stuck (`build-status.json` commit lag — already documented
  elsewhere in the headless-verify pattern library), or (2) THIS branch — deploy succeeded,
  but the reporter's own already-open tab is running a stale in-memory bundle. Check (1)
  first (cheap, one file read); if it's clean, (2) becomes the leading hypothesis and the
  ask-back should suggest a full tab close/reopen (or PWA reinstall), not just "hard
  refresh" (a service worker can still be mid-update on a soft refresh).

## Connections to Existing Knowledge

- Sibling pattern, different failure mode: `live-symptom-traces-to-stuck-deploy-pipeline-not-missing-code-869enmgj9.md`
  (deploy pipeline stuck, not a stale tab) — same overall shape ("live looks broken, code is
  fine") with a different root cause and a different fix category (unblock CI vs. ask for a
  tab reload).
- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — the same
  transient-Playwright-install technique used here to run 4 independent checks headlessly.
- `a client-css-masked-specificity-oversize-local-swap-verify-1638.md` and the broader
  `headless-verify-*` pattern family in `jengo-system-private/CLAUDE.md` — this is the
  TaskManager/JengoWork-specific addition to that same family.

## Actionable Takeaways

- Added a bullet to `jengo-system-private/CLAUDE.md`'s testing-tools list documenting the
  4-way verification technique for TaskManager/JengoWork specifically, so a future session
  doesn't have to re-derive the "restart backend after building wwwroot" and
  "byte-diff develop vs main before trusting the test" steps from scratch.
- Task 1550 was routed to `needs input` (not closed, not re-implemented) with the
  screenshot evidence and a plain ask for a full tab close/reopen retest.
