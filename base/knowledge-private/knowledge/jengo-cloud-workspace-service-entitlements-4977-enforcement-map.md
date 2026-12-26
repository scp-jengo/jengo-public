---
title: Service entitlements (task 4977) - where Work, Meet and Knowledge can enforce a cloud-plane switch, and the traps on the way
source: JengoWork task 4977 backlog refinement (board 31); taskmanager, jengo-live-meeting, jengo-knowledge and jengo-cloud-plane read on origin/develop, 2026-10-05
type: discovery
date_integrated: 2026-10-05
tags: [jengo-cloud-workspace, jengo-cloud-plane, entitlements, tenancy, taskmanager, jengo-live-meeting, jengo-knowledge, refinement]
relevance_to_jengo: Whoever implements 4977 (four PRs) or reviews one of them starts from this map instead of re-reading four repos; also a worked example of a "make product X honour switch Y" ticket where the real work is the missing contract, not the check itself.
---

# Service entitlements (4977): enforcement map

## Core claim
The one-line ticket assumes "each product reads the tenant's entitlement". None of the three products has any
link to the cloud plane today, and the cloud plane has no endpoint a product can call. The check is the easy part;
the contract and the tenant mapping are the work. Refinement therefore made it FOUR PRs (cloud-plane lookup +
three products), with a hard predecessor (#4974).

## The missing contract (cloud-plane, read on origin/develop)
- The entitlement service returns plan limits only (workspaces, members, minutes, credit, dedicated nodes).
  #4974 adds work/meet/knowledge flags and a per-tenant override.
- The only HTTP read is user-scoped. A product backend has no cloud-plane user session, and background jobs and
  product-to-product links have no user at all.
- The established machine-to-machine pattern is a shared-secret header with constant-time comparison, already used
  in both directions between cloud plane and provisioner. The new lookup should copy it. Proposed shape: service +
  scope id -> `{managed, entitled}`; the cloud plane owns the scope->tenant links, products keep no tenant table of
  their own.
- Policy chosen in refinement: a scope no cloud tenant owns is "unmanaged" and stays allowed (all internal Jengo
  boards/spaces/meetings today); cache about 60 s; the last known answer stays in force during a plane outage.

## Per product (all findings from origin/develop; base checkouts were stale)
### Jengo Work (taskmanager)
- Has a local tenant concept already (tenant on users and boards; customers confined to their tenant's boards;
  null tenant = internal). The tenant slug is the only cross-system key; no cloud tenant id column exists.
- No shared authorization gate: checks are called inline per controller. Best template for ONE check: an inline
  middleware placed after the user upsert and before the rate limiter, which also covers MCP traffic because the
  MCP proxy calls back into the same API.
- A short list of endpoints (health/version, signed notification callbacks, token-in-URL feeds, OAuth/discovery,
  login/logout) must stay reachable regardless of entitlement.
- UI: add the flag to the "me" response; navigation lives in the sidebar component.
- Outbound to Knowledge already exists (a board's knowledge-project link); that is the "project context reaches
  Knowledge" link to gate. No Meet integration in Work; Meet pushes in.
- Schema rule: no EF migrations, a self-heal block at startup. Tests: xUnit + WebApplicationFactory with seeded API keys.

### Jengo Meet (Node/Express, develop, deploys on merge)
- Has a workspace tenant (from the IAM token claim in the session cookie, or the API key row's tenant; null =
  default workspace). Rooms and files carry the tenant; storage is one flat transcripts directory.
- The auth gate only runs when an issuer is configured; a new entitlement check must not depend on that.
- TRAP 1: an existing remote connector/tool layer may have no tenant awareness at all (its token drops the tenant and
  tools read all rooms). A "cross-tenant isolation tested in each product" Done-when cannot pass without
  addressing that first. Check every pre-existing access path for tenant scoping before promising isolation.
- TRAP 2: WebSocket traffic never passes through Express middleware; it needs its own check in the connection and
  join handlers.
- Integrations to skip when disabled: task filing into Work/ClickUp, board creation, comment posting. Nothing is
  pushed to Knowledge; linking only stores an id.
- UI: single-page app, navigation in three places; extend the route whitelist. Tests: `npm test` = node unit +
  Playwright e2e. New runtime files must be listed in the deploy script's file list.

### JengoKnowledge (ASP.NET Core, develop)
- No tenant concept: claims carry no tenant id, a Project (= "Knowledge Space") has no tenant column, visibility is
  project membership only. Decision in refinement: scope = Project slug, owned by a cloud tenant via the cloud-plane
  link; no new product-side tenant tables.
- No ASP.NET auth pipeline: each controller checks authentication itself. One hook: a new middleware right after the
  auth middleware; the denial shape differs per surface (JSON for the API, JSON-RPC error for MCP, 401 with a
  challenge header for git).
- TRAP 3: MCP is one POST to one endpoint, so per-tool checks go inside the tool-call handler; middleware would have
  to parse the body.
- TRAP 4: hosted background workers run without any request. Gating the API alone leaves a disabled tenant still
  being embedded/processed. Global admin keys span tenants and need an explicit policy.
- A short list of endpoints (health, login/register/OIDC, invite lookup, discovery, bootstrap, git, MCP) must stay
  reachable. Tests have no WebApplicationFactory; a tenant-isolation test needs a host or a direct middleware test.
- Many files exist only on develop; the base checkout was on a stale branch.

## Open questions left in the ticket
- Does Meet's IAM tenant claim equal the cloud-plane tenant link? Unknown until #4974 defines the link.
- Is the lookup endpoint better placed in #4974? Refinement put it in 4977 (4974 is todo, spec already fixed).

## Process notes
- All three base checkouts were stale; every claim was re-read via `git show/grep origin/develop`. Explore agents
  report from the base checkout by default - tell them to read origin/develop.
- A "settled output size" wait loop is a false signal for background agents: their output files stay 0 bytes until the
  agent finishes. Wait on file content or the completion notification instead.

## Connections
- jengo-cloud-workspace-byo-vps-4973-refined-split-4976-the cloud provider-coupling-traps.md (sibling ticket, same predecessor chain)
- jengo-cloud-plane-epic-3629-letter-to-task-id-map-plus-3643-blocked-on-m.md (cloud-plane code map)
- jengo-cloud-plane-jit-gated-membership-plus-shared-seed-test-pollution-3638.md (cloud-plane tenancy)
