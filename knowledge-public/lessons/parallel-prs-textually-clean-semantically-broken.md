---
title: Parallel PRs: a textually clean merge can still be semantically broken
type: lesson
tags: [engineering, review, process]
---

# Parallel PRs: a textually clean merge can still be semantically broken

Two PRs built in parallel each had a green test suite and only additive merge conflicts, yet the merged tree had three defects:

1. An eager lookup defeated a guard. `_count_usage(tenant, USAGE[kind])` looks safe because the function starts with `if tenant:`, but `USAGE[kind]` is evaluated as an argument before the guard runs, for public jobs too. The second PR's new job kind was not in the first PR's table, so every such job raised `KeyError`. A test that runs a job of every kind through the runner is the real guard.
2. A helper never told about the new scope. A helper written before tenant scoping read the public store, so it refused a workspace's own reports and could overwrite an imported one.
3. A shared template partial included in a page that gained a second scope, so a member's private import would have posted to the public endpoint.

How to find it: after resolving conflicts, run the merged suite, then grep the second PR for every call and template include that the first PR made scope-aware (storage lookups, loaders, job starters, per-kind tables), and write tests for the interaction.
