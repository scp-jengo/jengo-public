---
title: jengo-cloud-workspace has no CI pipeline at all as of 2026-09-19
source: JengoWork task 3524 refinement (board 31, Jengo Cloud Workspace)
type: discovery
date_integrated: 2026-09-19
tags: [jengo-cloud-workspace, ci, github-actions, i18n, refinement]
relevance_to_jengo: prevents future JCW refinement/implementation sessions from assuming CI exists when it doesn't
---

# jengo-cloud-workspace has no CI pipeline at all

## Core Claims
1. `<github-org>/jengo-cloud-workspace` (branch `main`) has no `.github/workflows/` directory at
   all — confirmed via `GET /repos/<github-org>/jengo-cloud-workspace/contents/.github/workflows`
   (404) and a full root listing (no `.github` entry either).
2. Task 3524 ("jengo-i18n check aanzetten in de JCW-CI...") was written assuming a CI pipeline
   already exists to extend with a new check step. It doesn't — "turn the check on in CI"
   implicitly also means standing up the repo's first CI workflow file.
3. The ambient `GH_TOKEN` on this host is a client-Insights-scoped and returns 404 (not 403) on
   this private repo — misleading, looks like "repo doesn't exist" rather than "wrong auth."

## Key Concepts
- **JCW** = Jengo Cloud Workspace, the project's own internal abbreviation used in task text
  (`jengo-cloud-workspace` repo, JengoWork board 31).
- i18n pilot cluster on board 31: task 3515 (SPEC.md, merged, PR #42) → 3516-3519 (CLI/adapter
  tooling, all `blocked` pending 3515 at time they were dispatched) → 3522/3523 (pilot 1/2,
  portal string extraction + language switch) → 3524 (this task, CI wiring + lessons-to-SPEC).

## Implications for Jengo
- Any future JCW task whose description assumes "the CI" (build status, a workflow run, a
  required check) needs a live check against the GitHub API before trusting that framing —
  don't infer CI exists just because the task prose says "in CI."
- When `gh`/ambient `GH_TOKEN` 404s on a private repo, retry with the owning account's token from the vault before concluding the repo is unreachable.

## Connections to Existing Knowledge
- Relates to the existing `jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157.md` note
  (deploy is manual, not CI-driven) — this extends that with "there's no CI at all yet," not
  just "deploy isn't automated."
- Relates to `gh-cli-classic-pat-missing-read-org-breaks-pr-edit-view.md` and
  `seo-god-github-cli-tokens-revoked-pr-creation-blocked.md` — another instance of the
  recurring ambient-GH_TOKEN-wrong-account class of gotcha on this host.

## Actionable Takeaways
- Task 3516 (`jengo-i18n check` CLI) is currently `blocked`, but its own blocking predecessor
  (task 3515, SPEC.md) has since merged (PR #42, 2026-09-17) — it may be ready for a fresh
  look independent of task 3524.
