---
title: TaskManager MCP server (task 3916, PR #149) — false "task 3915 covers OpenAPI" deferral claim
source: JengoWork task 3916, PR <github-org>/taskmanager#149
type: discovery
date_integrated: 2026-09-23
tags: [review, deferral-target-check, taskmanager, mcp-server, documentation-accuracy]
relevance_to_jengo: concrete confirmed instance of the DEFERRAL-TARGET CHECK review pattern — a plausible-sounding task-number citation in a README/AGENT_PROGRESS entry was checked directly and found false
---

# TaskManager MCP server (task 3916) — false OpenAPI deferral claim

## Core Claims
1. PR #149 built a solid, well-tested MCP server (7 tools) for tasks.a client project.com, independently re-verified live in review (build clean, tsc clean, 211/211 tests, `verify.mjs` re-run against the real API including the done-lane 403 and cross-board move).
2. The PR's README and its own AGENT_PROGRESS.md entry claimed ChatGPT/ OpenAPI support was deferred to "task 3915 (once generated)".
3. Task 3915 is unrelated — it's a self-service API-keys/rate-limiting task with zero mention of OpenAPI — and `/openapi.json` 404s live; no OpenAPI/Swagger setup exists anywhere in the TaskManager .NET codebase.

## Key Concepts
- **Deferral-target claim**: any comment/doc/PR text that says "X is handled by task/PR N" is a claim about N's actual scope, not a fact — verify by fetching N directly (description, not just title) before accepting it.

## Architecture / Mechanism
The implementer likely picked "3915" because it's the most recent adjacent API-keys task and *sounds* plausible for an OpenAPI follow-up (self-service API keys are conceptually adjacent to "let ChatGPT get its own key"). But scope drifted: 3915's actual Done-when is scoping/rate-limiting for `tm_` keys, nothing about generating a machine-readable API spec.

## Implications for Jengo
This is functionally harmless (it's prose in a README, not code), but it plants a stale pointer future sessions could inherit uncritically — exactly the failure DEFERRAL-TARGET CHECK exists to catch. Small, mechanical, low-risk inaccuracies like this should be fixed directly in the same review session (edit + one extra commit) rather than bouncing the whole PR to todo.

## Connections to Existing Knowledge
- Generalizes the existing `review-verify-deferral-target-actually-covers-deferred-sites.md` pattern (orphaned-latent-bug variant) to a pure-documentation variant with no runtime consequence.

## Actionable Takeaways
- When a diff/doc names a specific task ID as covering follow-up work, fetch that task's real description before repeating the claim into a merge comment or AGENT_PROGRESS entry.
- A doc-only inaccuracy found during review doesn't need a CHANGES REQUESTED round-trip — fix it in the same session, note it in the merge comment, and move on.
