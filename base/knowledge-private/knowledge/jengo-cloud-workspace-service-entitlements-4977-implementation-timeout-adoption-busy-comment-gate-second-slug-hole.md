---
title: Service entitlements (4977) implementation - adopting a timed-out predecessor's four worktrees, the JengoWork todo->busy->comment->review gate, and the second-slug hole in a path-based gate
source: JengoWork task 4977 TODO dispatch (board 31), jengo-cloud-plane #25, taskmanager #282, jengo-live-meeting #102, jengo-knowledge #53, 2026-10-05
type: discovery
date_integrated: 2026-10-05
tags: [jengo-cloud-workspace, entitlements, orchestration, jengowork-status-gate, tenant-isolation, jengo-knowledge, windows-line-endings]
relevance_to_jengo: Next time a multi-repo TODO is re-dispatched after a 30-minute timeout, or a tenant/entitlement gate is added to a path-routed API, this saves the re-derivation (and the one real security hole the first implementation left).
---

# 4977 implementation: three things worth keeping

Companion to [[jengo-cloud-workspace-service-entitlements-4977-enforcement-map]] (the refinement map).

## 1. A timed-out predecessor leaves everything adoptable - and the coordinator can prove it
The first TODO session (agent-0f5901) opened four draft PRs, implemented cloud plane + Work + Meet, was mid-way
through Knowledge (uncommitted, no tests) and was killed by the 30-minute orchestrator ceiling. The replacement
session saw date_updated 40 s old and four live worktrees, which looks exactly like a concurrent writer.
- Fastest unambiguous check: the orchestrator's local agent-list API lists every agent with `state`, `processId`,
  `spawnedAt`, `completedAt`, `errorMessage`. The predecessor read `Failed / Timed out after 30 minutes` with
  `completedAt` ~25 s before the new `spawnedAt`; `tasklist //FI "PID eq <processId>"` confirmed the process was gone.
  Add a diff-hash comparison across 20 s as the second signal. No multi-minute wait ritual needed.
- Then adopt: verify each branch against its own tests instead of trusting its AGENT_PROGRESS claims (the Knowledge
  entry still said "Verified: not yet" and the Work entry too), and rewrite the WIP stub entries.
- The replacement has the same 30-minute budget. Commit + push each repo as soon as it is green; finalise comment/status last.

## 2. JengoWork board 31 will not take todo -> review
`PUT status=review` from `todo` answers `transition from 'todo' to 'review' is not in the allowed transitions
configured for this lane`. The working path: `busy` first, then post a comment AFTER entering busy (the score gate
answers `{"gate":"comment","missing":["comment"]}` otherwise), then `PUT {"status":"review","implementation_confidence":N}`.
A summary comment posted before `busy` does not count, so plan for two comments (full summary, then one line).

## 3. A path/arg-based gate only sees the FIRST resource: enumerate every parameter that names another one
Knowledge's gate (middleware on `/api/projects/{slug}/...`, MCP check on `project_slug`) looked complete and had
30 passing tests, yet two ways to WRITE INTO a switched-off space slipped through: MCP `copy_document`
(`target_project_slug`) and REST `POST /files/{id}/copy` (`targetProjectSlug` in the body). Found by grepping the
controllers for every `ArgStr(args, "...slug...")` / `Target...Slug` after the tests were green. Rule: when adding a
tenant/entitlement gate to a path-routed API, grep for copy/move/link/share endpoints and gate the second resource
through the same shared check (no second copy of the rule). Context-registry tools were left ungated on purpose:
they return pointers (slug/name) only.

## Smaller notes
- Python `open(p).write()` in text mode on this Windows host turns LF files into CRLF: one one-line test edit became
  a 920-line diff. Use `sed -i` for one-liners or `open(..., newline='')`; check `git diff --stat` before committing.
- Existing `git -c http.extraheader="AUTHORIZATION: bearer <token>" push` failed for taskmanager (invalid
  credentials) while the repo's default credential helper pushed fine; the same header worked for the other three.
- A pre-existing red test set is cheap to prove: `git worktree add --detach <tmp> origin/develop`, run only the failing
  classes there, remove the worktree. Here 4 taskmanager tests failed identically on clean develop.
- `networkidle` never settles on the Meet page (live polling); Playwright `domcontentloaded` + short sleep works.
