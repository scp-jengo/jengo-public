---
title: Fresh concurrent-dispatch short-circuit — task already at review/testing with a single, minutes-old, open (unmerged) PR
source: task 869ecr0ec (jengo-web, "MANTA 1: Topology-planner + playbook (SQLite) in workflow-orchestrator")
type: pattern
date_integrated: 2026-08-02
tags: [orchestration, duplicate-dispatch, clickup, agentcoordinator, worktree-hygiene, jengo-web, manta]
relevance_to_jengo: closes a real gap between two existing TODO-prompt short-circuits; prevents a second concurrently-dispatched session from wasting a full session re-deriving that the first session already finished the work
---

# Fresh concurrent-dispatch short-circuit

## Core Claims

1. Two orchestration sessions were dispatched to the *same* ClickUp TODO task
   (869ecr0ec) roughly 9 minutes apart. The first session fully implemented the task,
   opened PR #15, posted one implementation comment, and moved status to `testing` —
   all before the second session (this one) had finished its own Step-0 history read.
2. Neither of the two existing TODO-prompt short-circuits cleanly covered this case:
   - **TERMINAL-STATUS MISFIRE SHORT-CIRCUIT** requires the linked PR to already be
     `MERGED`. Here the PR was `OPEN`/`MERGEABLE` — a human reviewer simply hadn't acted
     yet, which is the *normal*, not-yet-complete state for a `testing`-status task.
   - **DUPLICATE-INVOCATION SHORT-CIRCUIT** requires *two or more* prior "already
     shipped" comments within 24h. Here there was exactly *one* comment, 9 minutes old.
   Without a matching short-circuit, the second session has no prompt-given reason to
   stop short of a full independent implementation pass — it must derive "this is
   already done" itself, which is exactly what this session did (see
   [[manta-1-4-series-dependency-chain]] for a related but distinct race — that doc
   covers MANTA 2 correctly blocking on an *incomplete* MANTA 1; this is the mirror
   case, MANTA 1 dispatched twice and the second instance finding the first *complete*).
3. Added a new **FRESH-CONCURRENT-DISPATCH SHORT-CIRCUIT** clause to
   `AgentCoordinator.cs`'s `BuildTodoTaskPrompt`, positioned between the two existing
   short-circuits: when status is already `review`/`testing`, exactly one recent
   implementation comment exists, and an OPEN PR matches it, the correct action is a
   read-only independent build+test verification (never trust the claimed pass counts
   blindly) — followed by *either* silent completion (if healthy, no new comment/status
   change — a second "confirmed" comment is pure noise) *or* a fix pushed to the same
   branch (if a real defect surfaces). Verified this compiles clean (`dotnet build -c
   Debug`, 0 errors) before committing.

## Key Concepts

- "Busy" status + zero comments/PR (documented in
  [[manta-1-4-series-dependency-chain]]) means "just dispatched." A `review`/`testing`
  status + exactly one very-recent comment + an open PR means the *opposite*: "just
  finished by someone else." Both are instances of the same underlying orchestrator
  behavior (it does not serialize dispatch against in-flight sessions), but they need
  opposite responses — block-and-wait vs. verify-and-stand-down.
- Verification of someone else's PR must happen in an **isolated worktree**, never the
  base repo checkout. Running `npm run build`/`tsc` directly against the base repo's
  `develop` checkout recompiles and dirties tracked `dist/` output (this repo commits
  its compiled dist per its own "dist-drift rule") — a real mistake made and caught in
  this session, cleaned up via `git checkout -- backend/dist/ && git clean -fd
  backend/dist/` before moving on.
- A "build fails locally" signal is not automatically evidence against the PR: this
  session's first `tsc --noEmit` run produced ~40 errors that turned out to be a
  pre-existing, broken/incomplete local `node_modules` (missing `@types/express`,
  `@types/jsonwebtoken`, etc.) reproducible identically on unmodified `develop`. Always
  cross-check a failing local build against the *unmodified base branch* before blaming
  the PR — here `npm install` at the workspace root (this repo uses npm workspaces;
  `backend/node_modules` and `frontend/node_modules` are empty, everything hoists to the
  root `node_modules`) fixed the environment and both `develop` and the PR branch then
  built clean with the same 98/98 passing test suite.

## Key Relations

- Sibling short-circuit family: TERMINAL-STATUS MISFIRE (PR merged), REVIEW-STATUS
  MISFIRE (status=review, PR healthy but not yet merged, cycles through LOOP-BREAKER),
  DUPLICATE-INVOCATION (≥2 stale "already shipped" comments). FRESH-CONCURRENT-DISPATCH
  fills the remaining gap: status ahead of `todo`, PR open, exactly one *fresh* comment.
- Same "npm workspaces hoist devDependencies to the root node_modules" fact is useful
  background for any future jengo-web task that hits similarly confusing `tsc` errors
  about missing `@types/*` packages — it is an environment-setup gap on this machine,
  not a code defect, and the fix is `npm install` at `<jengo-root>-web` (the repo
  root), not inside `backend/`.

## Architecture / Mechanism

Verification sequence used (repeatable):
1. Step-0 history read shows 0 ClickUp comments and task metadata `status: busy` (recall
   the shared orchestration API key means "busy" ≠ a specific human) — proceeds as if
   fresh.
2. `git fetch origin` on the base repo surfaces a branch matching the task-ID naming
   convention (`feat/<taskId>-...`) that didn't exist moments earlier.
3. `gh pr list --state all --head <branch>` (after fixing `gh auth switch` — the active
   account's token didn't have access to the target org's repo) finds an OPEN,
   MERGEABLE PR referencing this exact branch.
4. Re-fetch the ClickUp task live (not from the earlier cached response) — status has
   already moved to `testing` with one fresh comment, landed between the two fetches.
5. Read the PR diff/body read-only (`git show <branch>:<path>`, no checkout yet) against
   every DoD bullet in the task description.
6. Only then create an isolated worktree (`git worktree add <path> origin/<branch> -B
   <local-name>`) to actually run the build/tests — junction the root `node_modules`
   in rather than reinstalling, for speed.
7. Clean up: `git worktree remove --force`, and if the base repo's working tree got
   dirtied by an accidental direct build, `git checkout -- <paths> && git clean -fd
   <paths>` before finishing.

## Implications for Jengo

- `AgentCoordinator.cs`'s `BuildTodoTaskPrompt` now has this short-circuit; confirmed via
  `dotnet build -c Debug` (0 errors) before push. Not yet propagated to
  `BuildWatchdogPrompt` (there are two more `DUPLICATE-INVOCATION SHORT-CIRCUIT` hits in
  the file, likely in the watchdog builder) — worth checking next time a watchdog dispatch
  hits the same fresh-duplicate shape.
- MANTA 3 (869ecr0em) and MANTA 4 (869ecr0ev) are the remaining tasks in this series;
  per [[manta-1-4-series-dependency-chain]] MANTA 3 depends on MANTA 2's output
  (`topology_lessons` rows), not just MANTA 1's schema.

## Connections to Existing Knowledge

- [[manta-1-4-series-dependency-chain]] — the mirror-image race in the same task
  family: that doc is MANTA 2 correctly blocking on an incomplete MANTA 1; this doc is
  MANTA 1 dispatched twice with the second instance finding the first instance complete.
- [[fresh-concurrent-dispatch-zero-comment-stranded-pr-complete-yourself]] — the
  earlier-stage variant: status never left `todo` and zero ClickUp comments exist at all
  (only a `gh pr list`/`git worktree list` trace), so "stand down if healthy" inverts to
  "complete the reporting yourself" instead.

## Actionable Takeaways

- When a TODO dispatch's Step-0 re-check shows status has moved past `todo` *during your
  own session* (not from stale history, but genuinely live) with a matching open PR: stop,
  verify read-only in an isolated worktree, and stand down if healthy — don't write a
  second comment or touch status.
- Never run a build/test command directly inside a base repo checkout when the goal is
  read-only verification of someone else's branch — always an isolated worktree, even for
  "just checking."
- On `jengo-web` specifically: `tsc` errors about missing `@types/*` packages are an
  environment gap (npm workspaces hoisting), not a code defect — `npm install` at the
  repo root before trusting any build-failure signal.

## Update 2026-10-17 (task 4143): "healthy" must include the Done-when list, not only build + tests

The verification step of this short-circuit says to rebuild and rerun the tests. On task 4143 (agent manifest, PR #283)
that came back green (34/34, 0 errors, MERGEABLE, no CI so the rollup was vacuous) and the PR still missed five items of the
task's own Done-when list: a prefix-only Vault check (`vault:hunter2` passed), example manifests that were not the
predecessor inventory's agents, a rollout merge that reset sibling fields, a layer rule enforced for public but not private,
and an "upgrade" that silently downgraded. Step 2 of the clause should read: build + tests, THEN each Done-when line against
the artefact that proves it, and the predecessor's deliverable when the task cites one. A real gap is fixed on the same
branch with one comment; nothing else changes. Details and the reusable design traps:
[[agent-manifest-4143-green-tests-were-not-done-when-met-second-pass-found-vault-prefix-nullable-overlay-and-wrong-examples]].

## Update 2026-10-17 (task 5652, CAL-14): the PR can merge and the task can reach `acceptance` while you verify

On Jengo Calendar (board 93) an out-of-band pipeline does review, merge, deploy and a production check in about ten minutes.
A TODO dispatch that started on a `review` task with an open PR found, 10 minutes later, the PR MERGED, review/test confidence
set to 85 and status `acceptance`. The comment drafted from the earlier snapshot (stays at review, not deployed) would have been
false. The unconditional pre-post re-check (GET comments, count 2 -> 3) caught it; the right outcome was no comment and no status
change. Re-read the task STATUS as well as the comments right before any write, and treat `acceptance` like `testing`.
Details and a local sandbox recipe: knowledge/jengo-calendar-5652-cal14-pipeline-merged-deployed-acceptance-during-todo-verify-plus-sandbox-recipe-plus-vacuous-python-c-drop.md
