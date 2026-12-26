---
title: Locating a referenced design doc in a GitHub-only repo via `gh api contents`, and the broad-Grep timeout trap that makes this necessary
source: JengoWork task 4 (RepoWatch refinement), 2026-08-11
type: pattern
date_integrated: 2026-08-11
tags: [refinement, github, gh-cli, grep, phase1-data-access, taskmanager]
relevance_to_jengo: Phase 1 of every refinement/todo task on a repo with no local clone (TaskManager/JengoWork is the current example — this machine has no `E:` drive at all)
---

# Locating a referenced design doc in a GitHub-only repo

## Core claim
When a task description cites a file path inside a repo (e.g. `verify-gate-design.md section 6`)
and that repo has **no local clone on this machine**, do not spend search budget on local
`Grep`/`Glob` across `C:\projects` first — go straight to the GitHub Contents API.

## What happened
Task 4 (RepoWatch) cited `verify-gate-design.md section 6`. The repo is `<github-org>/taskmanager`,
already documented in the registry as GitHub-only on this machine (`E:\projects\taskmanager` is
unreachable — no `E:` drive exists here at all; see
`taskmanager-github-repo-exists-<github-org>-869e-task39.md`). Two things happened before landing on
the right approach:

1. **`Grep`/`Glob` across `C:\projects` (and even the narrower `<jengo-root>\jengo-system-private`)
   timed out after 20s.** `C:\projects` holds many repos, worktrees, and `node_modules`/build-output
   trees; an unscoped recursive search over that root is expensive enough to blow ripgrep's
   default budget even for a single filename glob. Narrowing to one specific repo path (e.g.
   `jengo-knowledge-private/knowledge/` alone) returned instantly. **Lesson: scope every
   Grep/Glob call to the most specific plausible directory first; a "no files found" or a timeout
   at the `C:\projects` root is not evidence the file doesn't exist anywhere.**
2. Confirmed the file genuinely isn't present locally at all (no clone), then used
   `gh auth switch --user <ci-account>` (with `unset GH_TOKEN` first — the same stale-env-var trap
   documented in the existing TaskManager memory recurs on every fresh session) followed by
   `gh api repos/<github-org>/taskmanager/contents/<dir>` to walk the repo tree one directory at a
   time (root → `docs/` → found `verify-gate-design.md`), then
   `gh api repos/.../contents/<path> --jq '.content' | base64 -d` to pull the raw file.

## Implications for Jengo
- Add this as an explicit fallback tier in `ROBUST_TASK_CONFIG_DATA_ACCESS.md` (§6): when a
  referenced file belongs to a repo already known (via the registry) to have no local clone, skip
  local search entirely and go straight to `gh api repos/{owner}/{repo}/contents/{path}` —
  recursing directory-by-directory from repo root when the exact subdirectory isn't known. This is
  cheaper and more reliable than a timeboxed local search that was never going to succeed.
- When a local search IS warranted (repo is cloned locally), always scope the `path` parameter to
  the specific repo/subdirectory suspected, never the `C:\projects` root — the root-level search
  times out before returning useful signal either way.

## Connections to Existing Knowledge
- `jengo-knowledge-private/knowledge/taskmanager-github-repo-exists-<github-org>-869e-task39.md` —
  the stale-`GH_TOKEN` account-switch trap this pattern builds on.
- `jengo-system-private/protocols/ROBUST_TASK_CONFIG_DATA_ACCESS.md` — general Phase 1
  doc/config resolution discipline; this pattern is a new §6 for the GitHub-only-repo case.

## Actionable Takeaways
- Before any broad Grep/Glob for a cited filename, ask: is this repo cloned locally? If the
  registry (`PROJECT_MASTER_MAP.md`) says no, `unset GH_TOKEN; gh auth switch --user <owner-account>`
  then walk `gh api repos/{owner}/{repo}/contents/{path}` instead of searching the filesystem.
