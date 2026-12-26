# Assistant Gateway 5196: Lango MCP is deployed but switched off; "agents do not mint keys" lifted by the owner

Task 5196 (JengoWork board 78): connect the Assistant Gateway to the live AGI tool list and Lango's MCP gateway.
Backlog dispatch 2026-10-10, second pass: the task had been refined once (2026-10-09) and parked in `needs input`
with an A/B proposal; the owner answered "A you can do this" and the status fell back to `backlog`.

## What the live check found (2026-10-10)

- AGI `GET /jengo-agi/api/tools` answers `503 {"error":"tool gateway is not configured"}`: no consumer key exists.
  The 503 is the "no usable key" branch of the gateway (docs/tool-gateway.md), not an outage.
- Gateway PR #3 (4198) is merged to `develop` (4ca3ee3). The gateway itself has no deploy folder under
  `C:\deployed` and no services-registry entry: it is not deployed.
- Lango's MCP gateway (3927) is NOT "undeployed": it is merged (PR #22) and in the deployed dev build
  (`Lango.Proxy.Mcp.dll`), but `Lango:McpGateway:Enabled=false` (opt-in) and the SEO God app has no `BearerSecretRef`.
  `/mcp` on the live instance is answered by the SPA fallback (200 text/html), which looks like "route exists" to a naive probe.
  Even once enabled, policy is default-deny, so an empty `mcp` list can be a correct answer until a policy opens `tools/list`.
- The gateway's config names in the spec are right: `Capabilities:Agi:BaseUrl/ApiKey`, `Capabilities:Mcp:Endpoint`
  (docs/capability-discovery.md). `ScopeRules` default to `assistant.read`.

## Decision handling

The AGI runbook says "Agents do not mint keys" (docs/tool-gateway.md, Minting a key). the owner's explicit reply lifts that
for this one key. The runbook's own shortcut avoids a live-orchestrator restart: keys are read from config on every call,
so `appsettings.Local.json` applies at once, while a Vault-mapped key only loads at the next JengoAGI restart. The spec
leaves the restart as the owner's call (hard rule: no rebuild/redeploy of the orchestration app without permission).

## Pattern

When a human answers a Decision proposal and the task falls back to `backlog`: do not re-run refinement. Re-verify the
spec's factual claims, write the decision into the description (dated, quoted), correct any premise the live check broke
(here "not deployed" -> "deployed but disabled"), keep the predecessor chain as `HARD PREDECESSORS` instead of `needs input`,
and move to `refined`. A separate sub-step of a task that no longer needs a human (the key mint) can run ahead of the steps
that still wait on predecessors; say so in the spec so the implementer does not park the whole task.

Related: gateway-device-token-is-bearer-jwt-forwarded-to-lango-and-shared-cache-key-5195.md,
needs-input-human-override-requests-decision-options-not-rediagnosis (memory), backlog-livestatus-guard-mid-decision-branch-950.md.

## Update 2026-10-12 (todo dispatch): key minted, AGI half verified live, audience gap found

Done: consumer key = vault entry (random, jengo-agi PR #263); the same key sits in the deployed local settings file so live
`GET /jengo-agi/api/tools` answers 200 (401 without) with no restart. Gateway PR #11 keeps the live answer as a fixture
test and documents the live wiring (docs/capability-discovery.md, "Wiring to the live systems"). Real gateway code
(`CapabilityFactory(realSources: true)` pointed at the live URL + key) reported `agi: ok`, same tools and modes as the direct call.

**The trap nobody had written down:** no IAM token passes both the gateway and Lango. The gateway validates `aud =
jengo-assistant-gateway` (Iam:Audience). Lango's live `jengo-iam` identity provider has `Oidc.ClientId = lango` and
`Trust.RequiredAudiences = []`, and `JwtTokenValidator` treats an empty list as "the client id", so only `aud = lango` passes.
IAM sets `aud` from scope-to-resource mappings (task 4099) and live discovery lists only `taskmanager_api` and `jengo_mcp`,
so no token carries the gateway audience at all. Because the gateway forwards the caller's token to Lango, `mcp` would be
`unauthorized` even with Lango's gateway on. Follow-ups: 5384 (IAM scope per resource server, recommended, or Lango
RequiredAudiences), 5385 (nobody owned deploying the gateway). Found by reading, not by watching a refusal.

How to look at a live service's identity-provider config without touching it: `sqlite3.connect('file:<path>/lango.db?mode=ro', uri=True)`
works on the live WAL database; table `identity_providers` (Oidc/Trust are JSON columns; leave the client secret column out of any print).
IAM's `/.well-known/openid-configuration` `scopes_supported` shows which audiences can be minted at all.

Minting pattern that kept the secret out of the log: `secrets.choice` in python, create the credential by importing
`vault-api.py` (`create_credential`, stdout swallowed), write the key to a task-stamped scratch file, verify the round trip
(`requiresApproval: false`), edit the live Local.json through a temp file + `os.replace` (it live-reloads), delete the scratch files.
Status gate on this lane: todo -> review is 403; todo -> busy, a comment of your own, then review (see
jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md).

Related: iam-access-token-audience-design-4099-scope-mapped-resources-recommendation.md, lango-mcp-gateway-3927-refined-only-seogod-has-real-target.md.
