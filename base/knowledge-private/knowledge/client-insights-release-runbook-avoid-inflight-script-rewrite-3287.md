---
title: Release runbook written at process layer to avoid conflicting with an in-flight deploy-script rewrite
source: JengoWork task 3287, a client Insights (a client-platform)
type: pattern
date_integrated: 2026-09-11
tags: [a client-insights, deployment, migrations, documentation, worktree-conflict-avoidance]
relevance_to_jengo: reusable decision rule for "document the flow" tasks that land while a sibling task/PR is actively rewriting the script the doc needs to describe
---

# Release runbook written at process layer to avoid conflicting with an in-flight deploy-script rewrite

## Core Claims

1. Task 3287 asked for a release/migration runbook (who triggers, backup → deploy →
   migrate → smoke, rollback) for a client-platform. At the same time, task 3222 / PR #1422
   was mid-flight, rewriting `deploy-production.py` wholesale (target host, verify logic).
2. Editing `deploy-production.py` directly in task 3287 (e.g. adding a migration-invocation
   call, or a doc-comment pointing at the new runbook) would have created a near-certain
   merge conflict with PR #1422's own large rewrite of that same file.
3. The correct scope split: task 3287 owns the *process* documentation layer
   (`docs/deployment/RELEASE-AND-MIGRATION-RUNBOOK.md` + cross-links from `CLAUDE.md`,
   `DEPLOY-README.md`, `migrations/README.md`, `docs/deployment/README.md`); task 3222 owns
   the *script* layer. The runbook cites PR #1422 by number/task-ID as a "known gap, in
   progress" note rather than waiting for it to merge or duplicating its content.
4. Reality on the ground was actively in flux while writing the doc: `develop`'s
   `deploy-production.py` still targeted the decommissioned `<server-ip>` host, while
   production had actually already moved to a client (per PR #1422's own body) — the doc
   had to describe the AGREED end-state, not just grep the current file, and flag the
   discrepancy explicitly so it doesn't silently go stale once #1422 merges.
5. The concrete backup → deploy → migrate → smoke order named in the task was verified,
   not invented: `deploy-production.py`'s own docstring/functions already implement
   backup → deploy → verify (grep-confirmed: `backup_databases()` always runs first,
   `verify()` last); the "migrate" step is the one genuinely missing piece — it is not
   wired into the script at all, and was documented as a deliberate manual, explicit step
   rather than silently assumed automated.

## Key Concepts

- **Process-layer vs. script-layer ownership split** — when two tasks touch the same
  release process from different angles (one documenting it, one fixing the automation),
  the doc-writing task should describe the *agreed* flow and reference the in-flight code
  task by ID, not block on it or duplicate its diff.
- **Grep-verify before documenting** — every claim in the runbook (backup always first,
  production never touches the DB, tag reuse not re-creation, test auto-deploys via a
  10-minute Windows Task Scheduler build agent) was confirmed by reading the actual script
  bodies (`deploy-production.py`, `deploy-test.py`, `build-agent.py`) and `build-status.json`,
  not inferred from doc titles or prose elsewhere in the repo (which is extensive, scattered,
  and in several places stale/never-filled-in, e.g. `docs/deployment/README.md`'s Production
  row was literally `TBD | TBD` before this task).

## Implications for Jengo

When a TODO task's scope is "write down the agreed flow" for a process that a DIFFERENT
open/in-flight PR is actively rewriting the implementation of:
- Don't touch the file under rewrite. Cross-reference it by PR/task number with an explicit
  "known gap, re-check once merged" note instead.
- Do still verify every factual claim in the new doc against the CURRENT code (not the
  doc's aspirational picture) — a runbook that asserts intended behavior no code currently
  implements needs to say so plainly (see: migration step documented as manual-only, since
  wiring it into the deploy script automatically would be its own separate, riskier change
  needing its own review).
- This keeps the diff for a documentation task genuinely additive/low-risk (verified via
  `git diff --stat`, zero deletions) even in a repo with heavy concurrent PR activity on the
  exact area being documented.

## Connections to Existing Knowledge

- Relates to the general MECHANICAL GATE discipline (never edit base repos / never touch
  files another PR is actively restructuring) but at the PR-conflict-avoidance level rather
  than the worktree-isolation level.
- a client Insights already has an extensive per-repo verification-pattern list in
  `jengo-system-private/CLAUDE.md` (dozens of headless-verification patterns for this same
  repo) — this doc adds a documentation-scoping pattern to that same body of repo-specific
  knowledge, not a verification technique.

## Actionable Takeaways

- Before editing any script a TODO task's description implies should change, check
  `gh pr list --repo <owner/repo> --state open --search "<topic>"` for a sibling PR already
  rewriting that exact file — if found, scope down to documentation/cross-references and
  cite the sibling PR explicitly, rather than either blocking on it or racing to edit the
  same file.
