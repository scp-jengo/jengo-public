---
title: "ChatGPT plugin/integration tasks should target native MCP connectors, not a legacy plugin.json manifest"
source: JengoWork task 3913 (Jengo VPS MCP -> ChatGPT), refinement session
type: pattern
date_integrated: 2026-09-22
tags: [chatgpt, mcp, oauth, refinement, services-registry]
relevance_to_jengo: Jengo will keep receiving "register X as a ChatGPT plugin" style tasks (task 2991 on jengo-cloud-workspace is the same request shape for a different product) - refining them at face value manufactures dead-end scope.
---

# ChatGPT plugin tasks: target native MCP connectors, not ai-plugin.json

## Core Claims
1. OpenAI's original "ChatGPT Plugins" system (a `/.well-known/ai-plugin.json` manifest + an OpenAPI spec, submitted to a plugin store) was discontinued in 2024. Building one today integrates with nothing in the current product.
2. Its replacements are (a) GPT Actions - an OpenAPI schema configured directly in the Custom GPT builder UI, which calls plain REST endpoints, not MCP - and (b) ChatGPT's native MCP connector support (Settings -> Connectors -> Add custom connector), which speaks the MCP protocol directly, including OAuth 2.1 with dynamic client registration (RFC 7591).
3. A backlog task whose literal text says "generate an OpenAPI spec, create plugin.json, register as ChatGPT plugin" against an MCP server that ALREADY implements OAuth 2.1 + DCR is asking for the wrong integration path - route (b) is both lower-effort (server-side, zero new code) and the one ChatGPT actually still supports.
4. The final step of route (b) - adding the connector in ChatGPT's Settings UI and completing the OAuth login - is a per-account UI action. An agent cannot do it; it needs the owner's own login. Refinement should name this explicitly as a Done-when item owned by the owner, not something a future TODO dispatch can close out in code.

## Key Concepts
- **ai-plugin.json manifest**: dead. Do not scope work around generating one.
- **GPT Actions**: OpenAPI-described REST facade, configured per-Custom-GPT. Needed only when the underlying service does NOT speak MCP.
- **Native MCP connector**: the right target when the service already runs a real MCP server with OAuth - which is jengo-vps-mcp's exact shape.

## Architecture / Mechanism
jengo-vps-mcp (`C:/jengo/jengo-mcp`, service ids `jengo-vps-mcp-prod`/`jengo-vps-mcp-dev` in `jengo-registry-machine/services-registry.json`) already implements the full OAuth 2.1 stack needed for a ChatGPT connector: `AuthorizeEndpoint`, `TokenEndpoint`, `RegisterEndpoint` (DCR), discovery at `/.well-known/oauth-authorization-server` and `/.well-known/oauth-protected-resource`. This is precisely what a ChatGPT custom connector's own OAuth flow expects - no translation layer needed.

## Implications for Jengo
Before refining ANY "register as ChatGPT plugin/app" task, check whether the target already runs an MCP server with OAuth. If so: drop the manifest/OpenAPI-generation scope entirely, and write the Done-when around (a) confirming the live OAuth/MCP endpoints respond, and (b) a human-owned step where the account holder adds the connector in ChatGPT's own UI and confirms a tool call works. Only fall back to GPT Actions (a real OpenAPI facade, real engineering) when the target does NOT speak MCP at all.

## Connections to Existing Knowledge
- `jengo-registry-machine/services-registry.json` `jengo-vps-mcp-prod`/`-dev` entries had a stale `repository` field (`<jengo-root>/jengo-mcp`) that didn't match the real working checkout (`C:/jengo/jengo-mcp`, which the entries' own `startCommand`/deployment `path` already correctly used) - fixed both entries this session. Same class of drift as other "registry says X, live system is Y" findings already logged elsewhere in this knowledge base.
- Sibling task: JengoWork task 2991 (repo `jengo-cloud-workspace`, PR #76 open) is building the same class of ChatGPT-facing facade for a different, multi-tenant product - worth checking whether it already ran into this same legacy-manifest trap.
- Task 3759 (DNS record for <prod-host> missing) blocks any live verification of task 3913 until resolved - a genuine hard predecessor, unrelated to this pattern itself.

## Actionable Takeaways
- When a backlog task's literal ask names "plugin.json"/"ai-plugin.json"/"register as a ChatGPT plugin", verify first whether OpenAI's plugin system is even still the right target (it is not, as of 2024) before drafting a spec around it.
- When the target already speaks MCP with OAuth, scope the work as "connect via ChatGPT's native connector support", not "build an OpenAPI facade."
