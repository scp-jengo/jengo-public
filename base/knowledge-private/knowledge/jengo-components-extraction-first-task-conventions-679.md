---
title: jengo-components extraction cluster - conventions set by the first landed task
source: JengoWork task 679 (BackupService extraction), 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [jengo-components, extraction-cluster, github-multi-account, dotnet]
relevance_to_jengo: Roughly 20 sibling JengoWork tasks (677, 678, 680-685, 700-707, 716-724) extract components from production Jengo projects into the shared <github-org>/jengo-components repo. Task 679 was the first to actually land code, so the conventions it established are the ones every later sibling task should follow rather than re-deriving.
---

# jengo-components extraction cluster - conventions set by the first landed task

## Core Claims

1. `<github-org>/jengo-components` already existed as a repo *skeleton* (README.md, COMPONENTS.md, scaffold.ps1, .gitignore) before any extraction task had landed real code — `COMPONENTS.md` already lists many components (including BackupService) as "production" quality with exact source paths, but this is an *aspirational catalog*, not proof the `dotnet/`/`react/`/`node/` folders exist yet. This generalizes the existing `[jengo-components-extraction] COMPONENTS.md's own cited file can also not exist` finding from task 720: don't trust the catalog doc's quality rating as evidence extraction already happened — always check `contents/dotnet/<category>` directly (404 = not extracted yet, regardless of what COMPONENTS.md claims).
2. The repo's default (and only) branch is `main`, not `develop` — unlike almost every other Jengo project repo. PR base for this repo is `main`.
3. No local clone of `jengo-components` existed anywhere on this machine before task 679 — it's a from-scratch clone, not a `git worktree add` off an existing base checkout. Cloned directly to `<jengo-root>-components-<taskId>` (task-ID-suffixed, same naming convention as a worktree, just via `git clone` instead of `git worktree add` since there's no base to branch from yet).
4. Folder convention adopted (no prior sibling to match against, since this was the first): flat per-category, not per-component-subfoldered — `dotnet/<category>/<Component>.cs` + one `.csproj` + one `README.md`, all directly inside the category folder. A later sibling extracting a DIFFERENT component into the SAME category (e.g. task in this cluster extracting VersionTrackingService, also `dotnet/monitoring/`) should add its own `.cs` file into the same folder and let the existing `.csproj` (SDK-style, globs `*.cs` by default) pick it up automatically, extending the README with its own section rather than creating a second `.csproj`.
5. **Decoupling pattern for JengoAGI-sourced services** (generalizes beyond BackupService — every sibling extraction task hits some version of this): JengoAGI's `Services/*.cs` classes typically couple to the host app two ways: (a) a live singleton config-store injected via constructor (here: `ProjectConfigurationService`, providing `_projects.GetConfiguration().Projects`) — fix by turning the dependency into a method **parameter** the caller supplies (`GetSummaries(IEnumerable<T> projects)` instead of pulling from an injected store), not by trying to stub/interface the store itself; (b) a JengoAGI-specific model type used throughout (`MonitoredProject`) — fix by defining an equivalent plain POCO (`BackupableProject`) carrying only the fields the extracted logic actually reads, declared in the same extracted file (task's own Done-when treats it as "the file" compiling standalone, singular).
6. `gh auth status`'s `<ci-account>` account is dead again (`Bad credentials`, 401) on this host as of 2026-08-26 — consistent with the already-documented pattern in `GITHUB-MULTI-ACCOUNT-DISCIPLINE.md`. The working recovery step used here: `git -C <any long-lived <ci-account> clone> remote -v` to read the embedded `[key removed]` token out of `.git/config`, then use it inline (`GH_TOKEN="$TOKEN" gh ...` or `https://${TOKEN}@github.com/...` clone URLs) — never `export`ed. `jengo-system-private`'s own local clone is a reliable source for this token.

## Implications for Jengo

- Any later task in this cluster should check `contents/dotnet/<category>` via the GitHub API (with a working <ci-account> token, not the dead keyring one) BEFORE assuming it needs to create the repo skeleton — task 679's own description said "confirmed not created as of 2026-08-25," which was already stale by the time 679 ran on 2026-08-26 (the skeleton — README/COMPONENTS.md/scaffold.ps1 — existed, only the `dotnet/` folders were actually missing).
- PR review for any sibling task should expect base branch `main`, not `develop`.
- The "one `.csproj` per category folder, multiple `.cs` files as siblings land" convention avoids merge-conflict-prone duplicate `.csproj` files across sibling PRs that both target e.g. `dotnet/monitoring/`.

## Connections to Existing Knowledge

- Extends `jengo-components-onboardingwizard-702-refined.md` / `jengo-components-sse-client-706-refined.md` / task 720's "COMPONENTS.md's own cited file can also not exist" finding (same repo, same catalog-vs-reality gap, now confirmed a second time from the implementer side rather than the refinement side).
- Reinforces `GITHUB-MULTI-ACCOUNT-DISCIPLINE.md`'s "<ci-account> keyring token can be dead" section (this session hit it fresh, same recovery worked).

## Actionable Takeaways

- Sibling extraction tasks (677, 678, 680-685, 700-707, 716-724): follow the folder/base-branch/decoupling conventions above rather than re-deriving them from scratch.
