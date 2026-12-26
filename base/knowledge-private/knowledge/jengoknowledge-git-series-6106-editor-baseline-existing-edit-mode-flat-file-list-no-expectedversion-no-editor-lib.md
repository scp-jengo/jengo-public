# JengoKnowledge GIT-03 (task 6106): an editor already half exists - frontend and save-path baseline

Found while refining 6106 (2026-10-20, board 75). Companion to
`jengoknowledge-git-series-6104-baseline-db-first-mirror-credential-resolver-subprocess-git.md` (backend side of the same
GIT-01..09 series). This file covers what the FRONTEND and the SAVE PATH already do, which matters for 6106 (inline
editor), 6108 (HTML editor), 6109/6111 (Office/PDF viewers) and 6117 (AI-assisted editing).

## Baseline on origin/develop (<github-org>/jengo-knowledge)

- **An edit mode already exists.** `FileViewerModal` in `frontend/src/pages/ProjectPage.tsx` (~L116-365): a bare textarea,
  a commit-message input (project policy from 4944 via `useRequireCommitMessage`), "Save version" (POST `/files` with
  `allowNewVersion=true`), "Save as draft" (`writeDraft` in `versioningApi.ts`) and a History modal (`DocumentHistory.tsx`).
  The rendered markdown is hidden while editing (`!editMode`), which is the real UX gap, not "there is no editor".
- **The Files tab is a flat list.** `getFiles(slug, { search })`; the folders API (`GET /folders`, `/folders/{id}/children`)
  has no UI, and the git mirror only exposes `files/<name>` with no subdirectories. A "file tree on the left" is new UI.
- **The save path has no optimistic concurrency.** `POST /files` takes `allowNewVersion` but no expected version; rollback
  and publish do take `ExpectedVersion`. A stale editor therefore silently writes version N+1 on top of someone else's N.
  Any editor ticket that says "conflicts must not be overwritten" needs a small backend addition (an optional
  `expectedVersion` form field answering 409), not just UI.
- **`renderMarkdown` (`lib/markdown.ts`, 37 lines) is a regex renderer.** It HTML-escapes first (raw HTML is inert), but has
  no tables/ordered lists/images and leaves link `href` unsanitised (task 5839 tracks that). A "live preview" that reuses it
  matches the read-only viewer, not GitHub fidelity; say so in the spec instead of promising GitHub-style rendering.
- **No editor library in `frontend/package.json`** (no CodeMirror, Monaco, TipTap). Any of them is a new dependency on
  Vite 8 / React 19; CodeMirror 6 is the lighter pick and the repo has a mobile-layout E2E (`tests/e2e_mobile_layout.py`).
- **"A commit in git" is already true for every save.** Each `FileVersion` is a commit in the project git remote
  (`docs/git-interface.md`, mirror rebuilt on demand before serving a clone), so a Done-when "visible in git" can be
  machine-checked with `git clone <host>/git/<slug>.git` without the external providers of GIT-01/GIT-02.
- **UI E2E convention:** Python Playwright scripts in `tests/` against a throwaway API instance plus `npx vite` with
  `VITE_PROXY_TARGET` (see `tests/e2e_versioning_ui.py`); they fail on any browser console error.

## How it was resolved in 6106

Spec narrowed to "upgrade the editor" (highlighting, live preview, tree + editor layout, stale-save 409), the git check is
against the project's own remote, and external push stays GIT-02's job (it should hook the server-side version write so
the editor needs no change). Scored V8/E13/U3/R25/IC62; open uncertainties: real folder tree vs flat list, and whether
the owner means the external GitHub repo by "commit in git".

## How to apply

Before refining or building any GIT-0x UI ticket: read `FileViewerModal` first and extend it (extract, do not copy); check
`git grep -n expectedVersion origin/develop -- JengoKnowledge.API` before promising conflict handling; keep the editor
saving through the versioned save endpoint only, never straight to git. Read code via `git show origin/develop:<path>` -
the base checkout sits on a stale reconcile branch.
