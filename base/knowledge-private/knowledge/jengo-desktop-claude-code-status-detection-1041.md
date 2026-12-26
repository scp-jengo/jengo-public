---
title: Reporting Claude Code CLI status (installed/authenticated/version) from a Jengo Desktop node, without leaking plan/quota
source: JengoWork task 1041 (jengo-desktop PR #26, jengo-agi PR #170)
type: pattern
date_integrated: 2026-09-09
tags: [jengo-desktop, jengo-agi, node-agent, claude-code, credentials, routing]
relevance_to_jengo: jengo-agi routes agent work to Jengo Desktop nodes; it needs to know which nodes can actually run Claude Code before dispatching, without the routing layer ever seeing plan/quota data.
---

# Reporting Claude Code CLI status from a Jengo Desktop node

## Core Claims
1. `~/.claude/.credentials.json` (same path on every OS, Node's `os.homedir()` convention) holds `claudeAiOauth: { accessToken, refreshToken, expiresAt, refreshTokenExpiresAt, scopes, subscriptionType, rateLimitTier }`. `subscriptionType`/`rateLimitTier` are literally plan/quota data — any code that reads this file for an "authenticated y/n" signal must touch only `accessToken`/`refreshToken` presence + `refreshTokenExpiresAt`, never those two fields.
2. jengo-desktop already had two independent, reusable signals for exactly this status, both pre-dating this task: `EnvironmentManifest.Default()` already declares a `"claude"` requirement (`DetectCommand = "claude --version"`, `MinVersion = "1.0"`) that `EnvironmentScanner` can detect/version-check; and `ClaudeCliWorker.RunAsync` already resolves "does this node have a working Claude Code" the same way we need to report it — a configured machine-level `AnthropicApiKey` (via `SecretStore.Resolve`) wins and gets set as `ANTHROPIC_API_KEY`, otherwise the CLI falls back to the local OAuth login.
3. A single boolean/string status DTO (installed, authenticated, version) is enough for routing; the task's own acceptance criteria explicitly forbid sending anything else.

## Key Concepts
- **EnvironmentScanner.CheckAsync** — private detect→compare method keyed off one `EnvironmentRequirement`; exposing a new `public CheckRequirementAsync(string name)` wrapper (look up by name in `_manifest.Current.Requirements`, delegate to the existing private method) reuses the exact same process-spawn/regex/version-compare logic for a single ad-hoc check, without touching `ScanAsync`'s full-manifest loop or its `LastReport` cache.
- **Machine-key-then-OAuth precedence** — the same order `ClaudeCliWorker` uses to decide what to pass as `ANTHROPIC_API_KEY` is the correct order for "authenticated", because it's literally the mechanism that determines whether a Claude Code session on this node will succeed.

## Architecture / Mechanism
`ClaudeCodeStatusService` (new, jengo-desktop):
- `GetStatusAsync()`, cached 5 min (same TTL/pattern as `ProviderValidationService`) so a ~2-minute heartbeat loop doesn't spawn `claude --version` every tick.
- `installed`/`version` ← `EnvironmentScanner.CheckRequirementAsync("claude")`.
- `authenticated` ← `installed && (SecretStore.Resolve(SettingsStore.Current.AnthropicApiKey) non-empty || HasValidOAuthSession())`.
- `HasValidOAuthSession()` reads `~/.claude/.credentials.json`, checks `claudeAiOauth.accessToken`/`refreshToken` are non-empty strings, and (if present) that `refreshTokenExpiresAt` (unix ms) is still in the future. Never touches `subscriptionType`/`rateLimitTier`.

`NodeAgentService.EnrollAsync`/`SendHeartbeatAsync` add `claudeCodeInstalled`/`claudeCodeAuthenticated`/`claudeCodeVersion` to the existing anonymous JSON payload.

jengo-agi mirrors the same 3 fields through `NodeEnrollRequest`/`NodeHeartbeatRequest` → `JengoNode` (only overwritten when the desktop actually sent a value, same null-check pattern already used for `SelfHealing`/`LastRepair`) → `/api/nodes` + `/api/nodes/{id}` projections → a Nodes-tab pill (red "not installed" / yellow "not authenticated" / green "authenticated · vX.Y.Z").

## Implications for Jengo
- Any future "does this node have provider X working" report should look for an existing manifest requirement + an existing worker's own key-resolution order BEFORE inventing new detection logic — both usually already exist for a node type that already runs that provider.
- `~/.claude/.credentials.json`'s exact shape is now documented here; future tasks needing Claude Code auth/plan/quota context on ANY machine (not just jengo-desktop) can start from this shape instead of re-discovering it.

## Connections to Existing Knowledge
- `jengo-desktop-diagnose-reconcile-repair-reuse-existing-local-methods-1039.md` — same "reuse existing local methods instead of re-implementing" principle, one task earlier in the same node-agent series.
- `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` — the verification technique used here (a throwaway console/minimal-API project with a `ProjectReference` to the real `.csproj`, mapping only the endpoints/logic under test) is the same pattern, applied to jengo-desktop's `JengoDesktop.Host.csproj` instead of `jengo-agi`'s `Program.cs`. Worth generalizing: this works for ANY `Microsoft.NET.Sdk.Web`/`Microsoft.NET.Sdk` project with heavy unrelated startup side effects (hosted services, background dispatch) that would be unsafe to boot in full on a shared orchestration host.

## Actionable Takeaways
- When a task asks to "report X status" for a node/agent, check for an existing `EnvironmentManifest`/`EnvironmentScanner`-style requirement AND an existing worker class's own credential-resolution order before writing new detection code — both are strong, load-bearing precedent for what "installed"/"authenticated" should even mean operationally.
- When a task explicitly says "never report plan/quota", grep the actual credential file's real shape (don't assume) — `subscriptionType`/`rateLimitTier` sitting right next to `accessToken`/`refreshToken` in the same object is an easy accidental-inclusion trap if you serialize the whole `claudeAiOauth` object instead of picking fields individually.
