---
title: Universal capability + knowledge delivery layer (task 5432) - the Assistant Gateway catalogue and the JengoKnowledge Context Registry already hold most of it; AGI cannot be the tenant host
source: JengoWork board 1 task 5432, backlog refinement session 2026-10-13
type: project
date_integrated: 2026-10-13
tags: [jengo-agi, assistant-gateway, jengoknowledge, capability-catalogue, context-registry, tenant-isolation, refinement, 5432, 5360, 5361, 5240, 4143, 4144, 4175, 5384]
relevance_to_jengo: before anyone builds a "single registry / manifest / delivery layer", start from this table - two of the four moving parts exist and are tested, and the host choice is decided by which system already knows tenants
---

# The ask

One tenant- and identity-aware layer that gives every client (ChatGPT/MCP, Codex/coding agents, Jengo AGI, browser, Desktop,
Cloud Workspace) the right shape of each capability and knowledge source, filtered before retrieval and execution, default deny,
no secrets, and a reviewed contribution flow with provenance and rollback. The Definition of Ready in the ticket itself lists
what refinement must settle: owner + primary repo, inventory, IAM/Lango link, first two client profiles, risk/approval limits,
dependencies and migration path.

# What exists (origin/develop of each repo, 2026-10-13)

| Part | Where | State |
|---|---|---|
| Per-caller capability catalogue | `<github-org>/jengo-assistant-gateway` `Services/Capabilities/` (task 4198, docs/capability-discovery.md) | `Capability` (id `agi:<tool>` / `mcp:<ns>/<tool>`, mode sync/async, inputSchema), sources via `ICapabilitySource`, scope rules (first glob wins, fail closed), tenant policy (Allow/Deny globs, tenant from the token only), negotiation stored on the session (`clientType`, channel capabilities, `want`), version hash, per-source health ok/stale/unavailable/not_configured, 60 s cache with 10 min stale window, untrusted-text cleaning. Missing: risk class, approval policy, required claims, knowledge sources, per-client representation beyond `async:false`. **Merged, NOT deployed** (no folder in `C:\deployed`, not in services-registry) |
| Knowledge-source pointers | `<github-org>/jengo-knowledge` Context Registry (task 4866, docs/context-registry.md) | `ContextResources` with authority canonical>primary>secondary>reference, status proposed/active/disabled, visibility, policy_ref, capabilities, access route; secret guard on every text field; live permission filter re-read on every call; append-only `ContextAudits`. This is the knowledge-source registry in embryo |
| Knowledge representations | JengoKnowledge | REST, hosted + stdio MCP, git smart-HTTP (database first, git a materialised view; push only to `files/`, Write scope), `km_` keys resolve through their owner |
| Provenance + review + rollback | JengoKnowledge | `ProvenancePolicy` (commit message required, channel/author/sourceRef per version), `KnowledgeAudits` with before-snapshots, `rollback_document` (documents only, none for entities/facts), chat suggestions accepted by a human (`suggestion:<id>`) |
| Tool gateway, MCP server, worker registry, compliance, strategy trials | `<github-org>/jengo-agi` (`Services/ToolGateway`, `Services/WorkerRegistry`, `Services/Compliance`, `Services/Learning`; tasks 4008, 4114, 5360, 5240, 5361) | consumers known by key (+scopes since PR #212), not by person or tenant; `AgentIdentity.OwnerTenant` is free text; live orchestrator, no free redeploys |
| Central MCP gateway | Lango (3927) | merged and in the deployed build, `Lango:McpGateway:Enabled=false`, policy default-deny |
| Planned overlap | 4143 agent manifest schema, 4144 agent profile registry (both `planned`, jengo-agi), 4175 unified search (`planned`) | agent manifest lists capabilities, so capability ids must match |
| Hard blocker for person tokens to Lango | 5384 (needs input) | no IAM token carries both the gateway audience and `lango` |

# Decision taken to the owner

Primary repository / owner is a real fork, so the ticket went to `needs input` with a written proposal (comment on the task):
A Gateway + JengoKnowledge (recommended), B Jengo AGI, C a new repository. The deciding fact is tenant knowledge: the Gateway
resolves person + tenant + scopes from the IAM token (`GatewayIdentity`) and already has tenant-boundary tests; AGI does not,
so isolation would have to be built there first. Unless the owner objects the first two client profiles are ChatGPT/MCP and a
Jengo AGI agent-context sheet (the latter also fits 5361's pilot: which notes go into a dispatch prompt).

Scores set: value 34 / effort 55 / urgency 5 / risk 55 / intent_confidence 60. The creator had seeded value 8 / effort 8 /
intent 92; effort 8 ignores two repos, an IAM dependency, a contribution flow and a security test suite (same undersizing as
5360 and 5379).

# Ops traps from this session

- **A status move out of `backlog` to `needs input` is comment-gated.** The first status PUT answered `{"gate":"comment","missing":["comment"]}` (no `err` key, no task body in the response, so a script that only reads `.status` prints `None`). Post the Decision proposal first, then the status PUT; the procedure wants that order anyway.
- A PUT of `status + value + effort + urgency + risk + intent_confidence` with NO description is safe for `needs input`; the description/name went in a second PUT and the status stayed put (read off the PUT response, not assumed).
- A token for `gh api` on private repos can be obtained from the git credential helper; never print it or store it in a shared location. No local clone of `jengo-assistant-gateway` exists; `gh api .../contents/<path>?ref=develop -H "Accept: application/vnd.github.raw"` reads any file.
- `skills/clickup-refinement.md` is 720 KB and its lines are huge: `Read` only works at about 40-60 lines per call there. The Phase 3 text is at lines 191-243.
- Description cap 2485 is `len + number of newlines`; first draft was 2503, final 2432 after dropping one sentence and shortening tech notes.

# Open points for the owner

1. Repository choice A/B/C (blocks the first child task).
2. First two client profiles (default: ChatGPT/MCP + Jengo AGI agent-context sheet).
3. Whether this stays one task or becomes an umbrella with four child tasks (record + denial tests, two client shapes, knowledge sources, contribution flow). Assumed umbrella.

# Related
- [[jengo-agi-5360-capability-registry-refined-run-outcomes-lack-worker-model-cost-routing-may-only-narrow-executionguard]] (worker registry, may only narrow ExecutionGuard)
- [[jengoknowledge-source-adapters-5379-refined-reuse-matrix-seed-4918-4922-unbuilt-event-naming-trap]] (JK reuse matrix)
- [[assistant-gateway-5196-lango-mcp-deployed-but-disabled-agi-key-mint-human-lifted]] and [[iam-one-token-two-resource-servers-option-b-still-needs-gateway-scope-5384]] (audience gap)
- [[jengo-agi-tools-gateway-4008-key-scopes-wave-v1-prefix-trap]] (AGI key model)
- [[chatgpt-app-mcp-facade-pattern-2991]] (ChatGPT profile shape)
