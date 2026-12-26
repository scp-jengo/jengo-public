---
title: A "gate this surface" follow-up that names one door - check the sibling door and the stored copies (Knowledge 5004)
source: JengoWork task 5004 backlog refinement (board 31), jengo-knowledge task/4977 branch read 2026-10-05
type: discovery
date_integrated: 2026-10-05
tags: [jengo-knowledge, entitlements, context-registry, mcp, rest, refinement, tenancy]
relevance_to_jengo: Any follow-up of the form "also gate X" on a feature that has an MCP face and a REST face; shows where the one seam is and what a filter-by-lookup misses.
---

# Follow-up gating tickets: count the doors before drafting

## Core claim
Task 5004 (follow-up of 4977, which makes Jengo Knowledge answer 403 service_not_entitled for a switched-off
space) named the context-registry MCP tools and invite accept. Reading the code showed the registry has TWO doors
onto the same services: `ContextMcpTools` (MCP, exempt from the per-tool check in `McpController.CallTool`) and
`ContextController` at `/api/context/*` (REST). Neither carries a project slug in its path, so
`EntitlementMiddleware` (which keys on `/api/projects/{slug}` and `/git/{slug}`) never sees either. A fix written
against the ticket text alone would have closed MCP and left REST leaking the same slug/name/description.

## The seam
Both doors end in `ContextRegistryService` and `ContextResolver`, which learn what a caller may see from
`ProjectAccessService.AccessibleProjectIdsAsync(c.Access)` (six call sites: resolve, bootstrap, list, get, create,
discover). One helper "accessible minus `gate.DisabledProjectIdsAsync(db)`, skipped for `c.Access.IsGlobalAdmin`" in
those two services covers MCP and REST together, the same shape `ProjectsController` list and MCP `list_projects`
already use. No second copy of the rule.

## Two traps
- A registry row of type knowledge_project STORES a copy of the project's title and purpose. Filtering the
  project lookup is not enough: the row itself must be left out, or the stored text still shows. (The existing
  "revoked membership" behaviour of listing it with accessible=false is fine for a revoked grant, wrong for a
  switched-off space.)
- Adding the gate as a constructor argument breaks tests that build the services directly
  (`ContextRegistryTests`); `EntitlementTestSupport` already has a gate-off instance for that.

## Invite accept (decision recorded in the ticket)
Refuse with 403 and leave the invite unused, checked after the email match and before any write. Chosen over
"accept and stay inert" because an off service then changes no state (no membership or audit row), and the invitee
can retry after switch-on while the invite is valid. `GET /api/invites/{token}` stays reachable (4977's list).

## Process notes
- The ticket's hard predecessor (jengo-knowledge PR #53) was still open on 2026-10-05, so the spec carries it as
  the first Done-when box and the task stays `refined`, not `needs input`.
- JengoWork refinement: the description cap (2485) forced five trim passes on a 3079-char first draft; the
  Technical notes section is where to cut, never the Done-when list.

## Connections
- jengo-cloud-workspace-service-entitlements-4977-enforcement-map.md (the map this follow-up extends)
- review-global-down-window-fed-by-user-supplied-scope-failopen-4977.md (why only real project slugs reach the gate)
