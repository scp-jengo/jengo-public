---
title: jengo-components extraction cluster — a cataloged source file can be real but only exist on a merged feature branch, not the default branch
date: 2026-08-25
category: clickup-refinement
status: active
---

## Context

Refining task 717 ("jengo-components: Build SemanticCache to node/ai"), part of the
[[jengo-components-extraction-cluster-hard-predecessor-676]] cluster. The task's own description
named `jengo-platform-api` as a source candidate "or build from scratch." Neither turned out to
be true.

## What was checked and what was actually true

- `jengo-platform-api` does not exist as a repo under `<github-org>` or `owner` — confirmed
  via `gh repo list` for both accounts and a GitHub repo-search API call. The task description's
  own source candidate was simply wrong (likely inherited from `COMPONENTS.md`'s `dotnet/billing`
  and `node/auth`/`node/api` rows, which DO cite `jengo-platform-api` paths for other components —
  a repo that apparently existed at catalog-seeding time but is gone or was renamed since).
- `COMPONENTS.md`'s own `node/ai` row *does* correctly name a real source for Semantic Cache:
  `jengo-web/backend/src/services/semanticCache.ts`. But checking `<github-org>/jengo-web`'s default
  branch (`master`) tree turned up nothing — no `semanticCache.ts` anywhere in `master`'s full
  recursive tree. This looked exactly like a repeat of the `jengo-platform-api` situation: a
  catalog entry pointing at a file that isn't there.
- It was not gone. `gh api repos/<github-org>/jengo-web/branches --jq '.[].name'` listed a dozen+
  branches; `perf/token-reduction` (and its target, `develop`) both have the file. `gh pr list
  --head perf/token-reduction` showed it was PR #6, **merged into `develop`** on 2026-06-26 — real,
  shipped, production code. `master` is simply ~2 months stale relative to `develop` for this repo.

## The pattern

`COMPONENTS.md`'s `Source` column names a file path but never a branch, and silently assumes the
reader will check the repo's default branch. For a repo like `jengo-web` where `master` lags
`develop` significantly, checking only the default branch produces a false negative indistinguishable
from "this component doesn't really exist" (the same dead-end `jengo-platform-api` produces for
real). The fix is a check order, not a one-off lookup:

1. Check the repo's actual default branch tree (`gh api repos/{owner}/{repo}/git/trees/HEAD?recursive=true`)
   for the exact `Source` path.
2. If absent, do NOT conclude "catalog is wrong, build from scratch" yet — list branches
   (`gh api repos/{owner}/{repo}/branches --jq '.[].name'`) and check each named-after-the-feature
   branch's tree for the same path, especially ones matching the component's own name/purpose
   (a `perf/*` branch for a performance-sounding component, `feat/*` for a feature-sounding one).
3. If found on a branch, check whether it was ever merged (`gh pr list --head <branch> --state
   all`) and into which base branch. A merged-into-develop-not-master result means the component
   is real production code — the extraction task should still copy from that branch/commit, and
   the catalog entry deserves a branch-name correction so the next reader doesn't repeat the same
   dead-end.

## Reuse

Before treating any `jengo-components` `COMPONENTS.md` row as unfindable/build-from-scratch,
run the 3-step check above rather than trusting a single default-branch lookup. This is the same
"don't dead-end on the first negative signal" discipline as `ROBUST_TASK_CONFIG_DATA_ACCESS.md`,
applied specifically to this catalog's un-versioned source paths.

## Connections

- [[jengo-components-extraction-cluster-hard-predecessor-676]] — repo-existence/auth-workaround
  context this cluster builds on.
- [[jengo-components-extraction-source-coupling-decoupling-pattern-703]] — the next-stage gap
  once a real source file is actually found: it is usually coupled to the origin project's own
  DbContext/database singleton and needs a small injected interface to become portable. Task 717
  hit the Node.js equivalent: `semanticCache.ts` imports `getDb()` from `jengo-web`'s own
  `../database/index.ts` singleton (a `better-sqlite3` instance whose `initSchema()` also creates
  many unrelated tables) — refined Done-when requires accepting an injected `Database` instance
  and shipping a scoped `initSchema(db)` instead.
