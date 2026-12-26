---
title: jengo-agi provider connections (task 4284) - Cloud Workspace's "proven" provider login is file-exists only, so the dependent ticket's premise overstated it
source: JengoWork task 4284 (board 1, backlog refinement 2026-09-25); predecessors 4283 (board 31) and 4285 (board 1)
type: pattern
date_integrated: 2026-09-25
tags: [jengo-agi, jengo-cloud-workspace, provider-auth, claude-code, codex, refinement, premise-check, mcp, audit]
relevance_to_jengo: any ticket that says "equivalent to X" / "reuse the module extracted from X"; anything touching AGI's Claude spawn sites, MCP write gate, or provider login
---

## What was decided

4284 ("connect / inspect / disconnect / reconnect Claude Code and Codex from a browser") was refined to
`refined` (value 13, effort 13, intent_confidence 70) with HARD PREDECESSORS 4283 (extract a reusable
provider-auth module from Cloud Workspace) and 4285 (per-agent credential isolation). 4286 is the
end-to-end test ticket; 4279 (settings MCP), 4176 and 4119 (observability / trace) are related.

## Key finding - the ticket's premise overstated Cloud Workspace

The ticket (and 4283's "the proven Cloud Workspace provider-login implementation") assumes Cloud Workspace
already has Connected / Expired / Failed states, a capability check and lifecycle audit. Read from
`jengo-cloud-workspace` origin/develop (`portal/server.js`, `portal/providers.js`):

- Login = PTY-spawned CLI (`claude auth login --claudeai` + pasted code, `codex login --device-auth`), inline in
  `server.js`, portal-specific Node code. Not a module. No `expired` / `failed` / `disconnected` connection state.
- `providers.isAuthenticated()` is `fs.existsSync` on the credential file. It cannot see an expired or revoked
  token. There is no capability check.
- Only `providers.js` and `auth-code.js` have unit tests; the `/api/login/*` and `/api/connections/*` routes have none.

So 4284's "UI detects expired/revoked sessions" and "every lifecycle change is audited" cannot be met by
"reuse the module" unless 4283 builds those in. The refinement moved that responsibility onto 4283 explicitly and
posted a note on 4283 (its "preserve working Cloud Workspace behavior" would otherwise preserve the file-exists check).

## AGI-side facts verified (origin/develop of <github-org>/jengo-agi; local checkout was 13 commits behind)

- No Codex code anywhere. Claude only, via `ClaudeAccountPool` + `AgentCoordinator.ApplyActiveClaudeAccountEnv`,
  called at exactly 7 spawn sites (3 in AgentCoordinator, AutonomousAgentService, CyclingResolverService,
  SecurityScanService, SeoVisibilityAgentService). A disconnect gate must cover all 7.
- Today's login path is a manual CLI login on the box.
- The MCP write gate is fail closed (explicit subject list, mutating-tool list, audit log).
- Log redaction must be extended to cover provider login codes before this ships.
- IIS/ARR proxy 502s long synchronous requests, so login/verify must be start-then-poll like `/api/rate-limit/probe`.
- `ProbeRateLimitAsync` is the existing "harmless provider command" pattern (no-tools "reply OK" prompt, 5 min timeout).
- Runtime store files not committed to git are not overwritten by self-deploy (robocopy /E, no purge).

## Inferred (unconfirmed) design choices baked into the spec

MCP login tool returns only a link to the dashboard page (never the provider URL/code); mutating actions limited to a
fail-closed admin subject list; "no connection record" = legacy behaviour so the existing manual Claude login keeps
dispatching after deploy; for Codex "execute" = capability check only (no Codex-backed task dispatch).

## Reusable pattern

For a ticket that says "equivalent to X" or "reuse the module extracted from X": before writing Done-when, read X's
actual code against EACH acceptance criterion. Where X lacks a behavior, assign it to the predecessor that will build
the shared piece, say so in the spec, and leave the predecessor a short comment - do not let it inherit "preserve
existing behavior" when the existing behavior is the gap. A predecessor chain of unbuilt tickets is sequencing
(HARD PREDECESSORS, stay `refined`), not `needs input`.

## Small trap

The dispatch prompt's "Current Description:" line has the task NAME glued in front of the body; the real stored
description starts at `## Goal`. A builder-script assertion `description.startswith(title)` failed and stopped the
comment POST before anything was written - keep such sanity assertions, and assert on the real body start.

## Connections

`[[jengo-agi-claude-account-pool-rotation-3071]]` (pool + spawn-site wiring), `[[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]]`
(how to verify AGI changes without booting the live orchestrator), `[[jengo-agi-tools-gateway-4008-key-scopes-wave-v1-prefix-trap]]`
(OIDC bypass list / loopback trust).
