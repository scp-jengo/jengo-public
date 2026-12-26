# jengo-agi tool gateway (JengoWork 4008): per-consumer keys with scopes are needed, and a versioned-prefix probe trap

**Date:** 2026-09-24. **Task:** JengoWork board 1 task 4008, backlog -> refined. Value 13, effort 13, intent 68.

## What the ticket asked
Expose Jengo capabilities as `POST /api/tools/<name>` endpoints with `X-API-Key` auth, starting with meeting-analysis and trading-signal. Source: meeting 282RHT (2026-09-23), the owner at 15:54-15:56 ("Jengo session could be started by the meeting tool itself", tools "exposed as web applications or services, generically accessible for people using API keys"). Sibling 4007 is the CLI -> script -> service pattern; 4008 is its Tier 3 step. 4008 is NOT listed in the transcript's `.drafts.json`; finding the meeting needed a grep of the transcripts for the quoted phrase.

## Verified facts (against origin/develop e5c158f = live v0.2.21)
- No tool gateway existed. Machine-to-machine key auth existed but as a single shared key with no per-consumer scopes and no revocation short of rotating it; the gateway therefore needs per-consumer keys.
- Machine-to-machine paths must be explicitly allow-listed past the interactive login gate, and the handler must then enforce its own key auth.
- Agent start chokepoint for a request-triggered tool: `AgentCoordinator.SpawnAgentAsync` (what `/api/tasks/dispatch` uses), so the shared breaker/duplicate guard apply.
- Secrets load from the a client project vault at startup via `Vault:Mappings` (`docs/vault-config.md`): one credential per consumer fits, rotation = restart.
- The trading-signal producer exposes a real signal API under a versioned prefix. TRAP: the unprefixed path returns the SPA index page with HTTP 200 (the not-found handler only 404s under the API prefix), so a status-code-only probe says "works". Check content-type / JSON body.

## Decisions taken in the spec (not the owner-only forks)
Gateway lives in jengo-agi (public route, key pattern, spawn chokepoint already there); per-key scopes are a NEW service rather than stretching the shared intake key; `deploy` is deliberately not exposed in release 1 (orchestration deploy rule, deploy-safety rules). Minting real keys in the vault is a human step after the code ships (same shape as task 4000).

## Process note
The 2485-char description cap took three trim passes (3195 -> 2470 counting newlines). Draft to about 2300 len+newlines from the first pass. A PUT with description+value+effort did not auto-advance out of backlog (5th confirmation); the explicit status PUT worked.

## Reuse
Any ticket that says "let X call Jengo over an API key": start from the existing key-extraction and authentication helpers, allow-list the path, and decide scopes up front because the existing shared key has none. Related: task 4007 (pattern), memory "jengo-live-meeting jm_ key auth live (task 4000)", `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` (how to verify jengo-agi endpoints without a second live instance).

## Update 2026-09-24 - implemented (TODO dispatch): PR <github-org>/jengo-agi#212, in review, nothing deployed
Built as specified: `Services/ToolGateway/` (per-consumer keys + scopes + per-key rate limit, tool registry, `trading-signal`, `analyze-meeting` with a file-backed job folder), `docs/tool-gateway.md`, 490/490 tests (169 new, 22 over real HTTP). Two decisions left for the owner to confirm: analyze-meeting returns an analysis report (inferred), and one analysis per consumer+meeting with `MaxConcurrent` 2. Still unproven: a real agent writing `report.md`, the live proxy path, the Vault key (human step). PR #209 (task 4014) edits the same `unprotectedPaths` line, so whichever merges second resolves a trivial conflict. How it was built and verified: `jengo-agi-new-agent-backed-endpoint-recipe-real-routes-over-loopback-kestrel-4008.md`; a validation trap found on the way: `dotnet-regex-dollar-anchor-accepts-trailing-newline-use-backslash-z-for-allowlists-4008.md`.
