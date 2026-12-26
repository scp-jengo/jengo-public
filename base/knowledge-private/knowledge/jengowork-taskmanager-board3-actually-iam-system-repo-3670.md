---
title: JengoWork board 3 dispatch named "TaskManager" but the task's own file lived in owner/iam-system
source: JengoWork task 3670 (Access Matrix: freeze header row and username column while scrolling)
type: discovery
date_integrated: 2026-09-20
tags: [jengowork, project-context, board-repo-mapping, iam-system, taskmanager, dispatch-prompt]
relevance_to_jengo: the auto-assembled "KNOWN PROJECT CONTEXT" block that every TODO/REVIEW dispatch prompt carries can name a real, existing, plausible-looking repo that is nonetheless the WRONG one for that specific task — a session that trusts it without checking wastes a full investigation cycle (or worse, edits the wrong codebase and ships a no-op PR)
---

# JengoWork board 3 dispatch named "TaskManager" but the task's own file lived in owner/iam-system

## Core Claims

1. Task 3670's dispatch prompt carried a "KNOWN PROJECT CONTEXT" block asserting: `Project:
   TaskManager`, `GitHub repo: https://github.com/<github-org>/taskmanager`, `Local path:
   C:\projects\taskmanager`, `Tracker: JengoWork board 3`.
2. The task's own "Technical notes" cited an exact file path:
   `admin-ui/src/pages/access-matrix/AccessMatrixPage.tsx`.
3. That path does not exist anywhere in `<github-org>/taskmanager` (whose frontend directory is
   named `frontend/`, not `admin-ui/`, and has no `access-matrix` route or `/auth/` prefix at
   all).
4. The path DOES exist, verbatim, in `owner/iam-system` — a completely different
   project on a different GitHub account, with a different default branch (`develop`, matching
   [[iam-system-no-main-branch-develop-is-trunk]]) and a different local worktree-naming
   convention already in heavy use (`C:\projects\iam-system-<taskId>`).
5. Once the file was located via `find /c/projects -iname AccessMatrixPage.tsx`, the rest of the
   task's own text (SuperAdmin-only matrix page, per-app checkbox grants, "..." permissions menu)
   matched `iam-system`'s actual `AccessMatrixPage.tsx` exactly — the task's prose was never wrong,
   only the auto-assembled project-context header was.

## Key Concepts

- **Auto-assembled project context is derived, not authoritative.** Per
  [[jengo-agi-no-per-project-context-cache-single-dispatch-hook-788]], jengo-agi has no
  per-project context cache; the header block is populated from `ProjectConfiguration.cs`'s
  board→repo table, keyed by whatever `ProjectName`/board ID the dispatching monitor resolved.
  If that table maps JengoWork board 3 to `TaskManager`/`<github-org>/taskmanager` but this
  particular task actually belongs to a DIFFERENT project sharing the same board number (or the
  mapping itself is stale/wrong), every dispatch for that task carries the wrong header with full
  confidence and no error signal.
- **This is a sibling failure mode to `ROBUST_TASK_CONFIG_DATA_ACCESS.md`, not a duplicate of
  it.** That protocol covers "a doc says file X exists at path P, P is wrong within the SAME
  repo." This case is one level up: the repo name itself in the auto-assembled header was wrong,
  while the task's own file-path citation was completely correct — just for a different repo than
  the header claimed.

## Key Relations

- Task's own file-path citation (Technical notes) is a stronger authority than the
  auto-assembled "KNOWN PROJECT CONTEXT" header, when the two disagree about WHICH repo a task
  belongs to.
- A cited path failing to exist in the named repo does not mean "the code was refactored/renamed"
  (the [[todo-task-technical-notes-line-numbers-mismatch-stale-local-base-clone]] class of
  staleness) — check for a WRONG REPO first via a filesystem-wide filename search, since that's a
  cheaper, more decisive check than assuming clone staleness or a rename.

## Architecture / Mechanism

Detection sequence that worked and is worth repeating whenever a task's cited file/path
doesn't exist in the auto-assembled context's named repo:

1. `Glob`/`Grep` inside the named repo for the exact path fragment (e.g. `access-matrix`,
   `AccessMatrixPage`) — confirm it's genuinely absent, not just misspelled/cased differently.
2. Run a background, timeout-tolerant filesystem-wide search rooted at the whole projects
   directory for the exact filename: `find /c/projects -maxdepth 4 -iname
   "<CitedFileName>.tsx"` (or the closest unique fragment). This is cheap and decisive — it
   either returns zero hits (genuinely doesn't exist anywhere locally, escalate differently) or
   returns the real repo directly, no guessing required.
3. Once the real repo is found, re-derive EVERYTHING project-specific from that repo, not the
   auto-assembled header: default branch (`git symbolic-ref refs/remotes/origin/HEAD`), GitHub
   owner/org (`git remote -v`), worktree-pool naming convention already in use
   (`git worktree list`), and the correct gh-account/credential needed for push.
4. State the discrepancy plainly in the eventual ClickUp comment (which repo the auto-assembled
   context named vs. which repo the PR actually targets) so a human reviewer isn't confused by
   the mismatch, and so a future dispatch of a DIFFERENT board-3 task can cross-reference this
   note if the same wrong-repo pattern recurs.

## Implications for Jengo

- Never skip the "does this cited file actually exist in the named repo" check just because a
  KNOWN PROJECT CONTEXT block looks complete and specific — completeness and specificity are not
  the same as correctness, and this block is populated by an unverified lookup table, not the
  task's own author.
- When the check fails, escalate directly to a filesystem-wide filename search rather than
  assuming clone staleness (section 5 of `ROBUST_TASK_CONFIG_DATA_ACCESS.md`) or a documentation
  rename (sections 1-4 of the same file) first — a wrong-repo mismatch produces the exact same
  symptom (cited path doesn't exist) as those two, but only a filename search actually
  distinguishes it from them quickly.
- If this recurs on another board-3 (or any other board) task, it's worth checking
  `ProjectConfiguration.cs`'s board→repo table directly for a genuine misconfiguration (board 3
  possibly legitimately spans more than one project) rather than treating each occurrence as an
  independent one-off.

## Connections to Existing Knowledge

- [[jengo-agi-no-per-project-context-cache-single-dispatch-hook-788]] — explains WHY this class
  of mistake is structurally possible (no per-project cache, one shared prompt-builder path).
- `jengo-system-private/protocols/ROBUST_TASK_CONFIG_DATA_ACCESS.md` — sibling data-access
  discipline; this doc adds the "wrong repo entirely" case as a fast, cheap first check before
  falling into that protocol's staleness/rename branches.
- [[iam-system-no-main-branch-develop-is-trunk]] — confirmed again here: `iam-system`'s default
  branch is `develop`.

## Actionable Takeaways

- Added a short cross-reference note to `ROBUST_TASK_CONFIG_DATA_ACCESS.md` (see harness-evolution
  log) pointing here as a concrete worked example of the "auto-assembled context named the wrong
  repo" failure mode.
- A push that 403s under the ambient `GH_TOKEN` for a repo owned by a different account does not mean no working credential exists: a classic PAT for the owning account may be stored in the vault (possibly under a misleading label). Confirm with `gh api repos/<owner>/<repo> --jq .permissions` before assuming otherwise.
