---
title: simple-translation-manager (owner repo) — master is the real trunk, develop is a stale divergent branch
source: task 3047 (JengoWork board 1), 2026-09-10
type: discovery
date_integrated: 2026-09-10
tags: [github, base-branch, simple-translation-manager, owner]
relevance_to_jengo: prevents a wrong base-branch-gate reconciliation on this repo's future PRs
---

# simple-translation-manager — master is trunk, not develop

## Core Claims

1. `owner/simple-translation-manager` has both a `master` and a `develop` branch, and
   they have **diverged** (`compare/develop...master` → `ahead_by: 1, behind_by: 1`), not the
   usual "develop is ahead of main" shape the generic BASE-BRANCH GATE assumes.
2. `master` is the repo's own `default_branch` AND holds task #958's merged fix (PR #38,
   merged 2026-08-30) that `develop` completely lacks.
3. `develop`'s one extra commit (over master) is an unrelated same-day Pods-framework
   integration feature (task 1915), merged 2026-09-10T02:10 — looks like a stray/parallel
   branch a different task pushed to, not the intended integration head.
4. The task's own technical notes explicitly stated "Repo: owner/simple-translation-
   manager (branch master)" — this is a real, deliberate repo convention, not staleness to
   "fix" by merging master into develop and retargeting.
5. PR #41 (task 3047) correctly targeted `master` and was reviewed/merged as-is with zero
   reconciliation. Applying the generic BASE-BRANCH GATE's "develop is behind, sync it" step
   here would have been wrong — it would have pulled the unrelated Pods feature into a
   scope-exact hreflang bugfix PR's implicit history and created confusion about which branch
   is really authoritative.

## Recommendation

For any future PR against `owner/simple-translation-manager`: treat `master` as the
trunk (matches `default_branch` and holds the real fix history), keep basing/merging PRs
there, and do NOT auto-apply the generic BASE-BRANCH GATE's develop-reconciliation step for
this repo specifically. If `develop` needs cleanup (it currently holds one orphaned feature
commit master doesn't have), that's a separate, deliberate task for a human/another session,
not something to fold into an unrelated PR's merge.

## Cross-references

- General BASE-BRANCH GATE policy (develop=head, main/master=deploy line) lives inline in the
  review-dispatch prompt template — this doc is the documented exception for this one repo.
- See also: task 958 (PR #38) for the original "no fake hreflang without real content" fix
  this task's own regression check (#3047) had to preserve.
