---
name: lango-mcp-gateway-3927-refined-only-seogod-has-real-target
description: Lango task 3927 (central MCP gateway with IAM routing) refined against real code, not the ticket's own framing - only SEO God has a working per-app MCP server today, and Lango's existing HTTP-proxy/claims pipeline is directly reusable for the gateway
metadata:
  type: project
---

Refined JengoWork board 64 (Lango) task 3927, "centrale MCP gateway met IAM-routering." The
ticket's own examples (`taskmanager/list_tasks`, `mail/send_email`) implied per-app MCP servers
already exist for Lango to route to. A repo-wide check (`grep -ril "ModelContextProtocol"`
across taskmanager, seo-god, and the Lango repo itself) showed this is only true for one app:

- **SEO God** has a real, live MCP endpoint: `backend/SEOGod.API/Mcp/SeoHealthMcpTools.cs`,
  wired via `AddMcpServer().WithTools<...>()` and `app.MapMcp("/mcp")` in `Program.cs:1600`,
  package `ModelContextProtocol.AspNetCore` 2.1.0, with its own bespoke
  `McpBearerAuthenticationHandler` (a scheme separate from the app's normal JWT/API-key auth).
- **TaskManager** has zero MCP code anywhere.
- **JengoMail**'s MCP work (task 3380) is still blocked on 3379 (scoped API keys) and unbuilt.
- A fourth, unrelated MCP server already exists in the estate: a general-purpose tool server
  for ChatGPT/Claude, not an app-specific tool surface and not part of the "per-app namespacing"
  vision this ticket describes.

This is a partial false premise (see the skill's "don't over-escalate" guidance) — the core
mechanism the ticket asks for is real and buildable, but the routing targets it names don't
exist yet. Resolution used: narrow Done-when to SEO God as the one real, testable integration,
explicitly exclude TaskManager/JengoMail from this ticket's scope, and note that wiring a new
app in later should need only a registry entry, not a Lango code change — refined normally
(not `needs input`), since this is a scoping correction with an obvious low-stakes resolution,
not a the owner judgment call.

**Reusable architectural finding:** Lango already has everything an MCP gateway needs except
the MCP protocol layer itself. `src/Lango.Proxy.Http/IHttpPrincipalResolver.cs` resolves a
caller's canonical claims + delegation chain from a validated token (exactly what "AI assistant
acting for a human, authenticated via IAM" needs — no new auth model required).
`HttpEndpointResolver.cs`/`Target.EffectiveSensitivity(Endpoint?)` implement per-target,
per-endpoint policy resolution by matching `METHOD /path` against a glob catalogue — but this
does **not** transfer directly to MCP: every MCP call is `POST /mcp`, so the tool name that
policy needs to see lives inside the JSON-RPC body, not the URL. Any future work on this ticket
needs to unwrap the request body before it can reuse the existing sensitivity-floor mechanism.

See also [[lango-vaultsecretresolver-3208-pr16-contract-verified-plus-deploy-gap]] for a prior
Lango-side deploy-gap pattern, and [[jengomail-mcp-server-3380-depends-on-3379-api-keys]] +
[[seo-god-mcp-refinement-ownership-scoping]] for the two other MCP-adjacent tickets already in
the estate that this gateway would eventually need to sit in front of.
