---
title: Lango MCP gateway 3927 - PR #22 was fully built and pushed by a dead session; the finish was verify + finalize, not redo
source: JengoWork task 3927 (board 64, Lango), TODO session 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [lango, mcp-gateway, orchestration, resume-work, worktree, draft-pr]
relevance_to_jengo: A task can look untouched (status todo, ONE "Started: draft PR" comment) while the branch already holds a complete, committed, pushed implementation. Recognising it saves a full rebuild and prevents a duplicate PR.
---

# Lango MCP gateway 3927: finish a dead session's committed work

## What the situation looked like
- JengoWork 3927 at `todo`, two comments (refinement + "Started: draft PR #22"), `implementation_confidence` null.
- Worktree `C:/projects/lango-3927` existed, branch `feat/3927-mcp-gateway` two commits ahead of `origin/develop`, working tree CLEAN, remote branch equal to local HEAD. 5,000 lines: new `Lango.Proxy.Mcp` library, ADR 0034, docs, 89 unit + 24 e2e tests, and the session's own AGENT_PROGRESS entry saying "1048/1048, NOT verified live".
- PR #22 was still a DRAFT with the "WIP - plan" body. The prior session died between "commit + push + AGENT_PROGRESS" and "gh pr ready + PR body + ClickUp comment + score + status".

This is the committed-and-pushed cousin of the ABANDONED-WIP-NO-PR variant (uncommitted diff): the tell is `git worktree list | grep <id>`, then `git log origin/develop..HEAD` and a clean `git status`, not a `gh pr list` (which does show the draft, but says nothing about how complete it is).

## What worked
1. Live-vs-stale check first (clean status, remote == local, no build running for it) - safe to adopt.
2. Do NOT trust the prior AGENT_PROGRESS pass count: re-run `dotnet test Lango.slnx` (1048/1048 reproduced) and read the security-relevant code paths yourself (McpGateway, McpGatewayEndpoint, McpUpstream, Program.cs wiring).
3. Found one small real gap by reading, not by tests: `response.Result?["protocolVersion"]?.GetValue<string>()` throws a raw `InvalidOperationException` for a numeric value, i.e. an unhandled exception AFTER an allow decision instead of the fail-closed `-32004`. Fixed with `TryGetValue`, regression test with a stub `HttpMessageHandler` via `AddHttpClient(name).ConfigurePrimaryHttpMessageHandler`, and proved the test fails with the fix stashed.
4. Finalize: rewrite PR body (REST PATCH, `gh pr edit` is unreliable here), `gh pr ready`, comment, score, status in the right order.

## Lango gateway facts worth keeping
- Seams reused, not re-implemented: `IHttpPrincipalResolver` (answered by control-plane `CallerResolver` via `CallerResolverPrincipalResolver`), `EnforcementPoint.EnforceAsync` as the single decision+audit path, `ISecretResolver` for the upstream bearer (read only after an allow).
- MCP puts the action in the JSON-RPC body, so `McpActionResolver` builds `Action = "tools/call seogod/get_site_health"` and the shared most-specific-wins `EndpointMatcher` (extracted from `HttpEndpointResolver`, no behaviour change) picks the sensitivity.
- Denial shape: HTTP 200 + JSON-RPC `-32001` with `data.reason`, plus `X-Lango-Decision`; approval `-32002`, step-up `-32003`, upstream failure `-32004`. `tools/list` hides apps a policy denies but FAILS the whole call for control-plane/audit outages (ADR 0014: an outage must not look like "you have fewer tools").
- The gateway never forwards the caller's token (token pass-through is forbidden by MCP auth guidance); it presents its own vault-held bearer. Consequence: the SEO God account behind that bearer is the account every allowed caller acts as upstream.
- ADR 0034 skips 0033 on purpose: 0033 is claimed by open database-PEP PR #9 (see [[lango-adr-numbering-collision-on-develop-merge-3150]]). Check other branches' `docs/adr` (`git ls-tree origin/<b> docs/adr/`) before picking a number.
- Minting/storing the upstream bearer is the owner-gated; the live hop stays unverified until then.

## Connections
- [[lango-mcp-gateway-3927-refined-only-seogod-has-real-target]] (the refinement this PR implements)
- [[worktree-pending-diff-prior-session]] (uncommitted variant of the same resume pattern)
- [[lango-vaultsecretresolver-3208-pr16-contract-verified-plus-deploy-gap]] (same deploy-gap shape: code merged, secret not provisioned)
