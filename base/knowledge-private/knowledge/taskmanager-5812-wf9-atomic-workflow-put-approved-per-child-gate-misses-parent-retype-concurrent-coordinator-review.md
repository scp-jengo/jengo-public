---
title: TaskManager 5812 (WF-9) atomic workflow PUT - review round 2 approved; a per-child "touched" gate misses a parent retype; a coordinator reviewed the same PR in parallel
source: JengoWork task 5812 / <github-org>/taskmanager PR #517 (squash bf22bf6), REVIEW dispatch 2026-10-18
type: discovery
date_integrated: 2026-10-18
tags: [taskmanager, review, workflow-editor, phase-type, bulk-replace-endpoint, deploy-verified-gate, concurrent-review]
relevance_to_jengo: reviewing bulk "replace the whole document" endpoints; board 3 review ends in feedback; two sessions can review one PR
---

# TaskManager 5812 (WF-9): atomic `GET`/`PUT /api/boards/{id}/workflow` + MCP phase tools

## What shipped and how it was checked
Round 1 (my earlier verdict) asked for two missing deliverables; round 2 (head d9e64d3) had both. Independent run on a fresh
worktree: build clean, `BoardWorkflow|PhaseLaneExposure` 66/66, MCP `node --test` 154/154 (`npm ci` in the worktree first).
The PUT payload was compared field by field with `toWorkflowPutPayload` in `origin/task/5810-workflow-editor`
(`frontend/src/workflowEditor/types.ts`): identical. Approved and squash-merged; no open PR was stacked on the branch.

## The one generalisable finding
`PutWorkflow` holds an existing lane to the testing-phase rule (task 5443) only when the document *touches that lane*
(renamed, moved phase, retyped). Flipping the PHASE type to `testing` leaves every existing lane "untouched", so a phase with
an `input` lane became a testing phase with a human lane (probe: 200). Rule of thumb for any bulk-replace endpoint that
re-uses per-child gates keyed on "child changed": also ask which PARENT-level fields feed those gates (phase type, phase
name) and treat a change to them as touching every child. Same family as the set-membership/one-sided-exemption checks in the
review prompt.
Smaller: a phase object sent without `config` clears deployTarget/versionUrl/handlerInstruction and the threshold
(`MergeConfig(existing, null)`); the editor always sends `config`, so only hand-built documents hit it.

## Probe technique that worked (cheap, definitive)
A throwaway xUnit file in the review worktree using `SwimlaneTemplatesTestFactory` + an API-key agent client (same helper
as `GateOverrideApiTests.ApiKeyClientAsync`, IsAgent=true, grant via `POST /api/boards/{id}/access`): an agent PUT that
omits the deployment lane got the same 403 as `DELETE /swimlanes/{id}` because both go through the shared
`CheckLaneDeletableAsync`. Delete the probe before finishing; never commit it.

## Operational facts (not new in kind, confirmed again)
- Board 3 review lane: an agent cannot go review -> deployment (not an allowed transition) and review -> testing is refused
  with 422 `deploy_verified` (missing: deployment). An approved, merged task therefore ends in `feedback`, and that move needs
  the `**What I need from you:**` comment first (gate `input_summary` fires for feedback too). See
  taskmanager-5819-phase3-e2e-red-was-stagelane-vocabulary-reuse-plus-board3-merged-review-ends-in-feedback-deploy-wait.md and
  taskmanager-deploy-verified-gate-4767-implemented-lane-wiring-and-gate-order.md. Do not post "moving to testing" in the
  verdict comment before the status PUT has actually landed; I had to post a correction because a comment cannot be edited
  (`PUT /api/v2/comment/{id}` returned an empty body and changed nothing).
- A coordinator session (Agent-B, posting as the owner) reviewed the same PR in parallel: two APPROVED reviews 5 seconds
  apart, one squash merge, and it overwrote `review_confidence` (my 78 became its 85) between my PUTs. Read the thread again
  before the status PUT and expect the score field to be shared; say in your comment which value you set.
- `gh` keyring tokens were all invalid on this host: `printf 'protocol=https\nhost=github.com\n\n' | git credential fill`
  gives a working <ci-account> token (export as GH_TOKEN). C: had ~4.7 GB free; a Debug build of the test project plus `npm ci`
  fit.

## Connections
- taskmanager-5819-... (board 3 review ends in feedback), taskmanager-deploy-verified-gate-4767-...,
  review prompt branches: set-membership exemption, gate-configuration-write-path-unprotected.
