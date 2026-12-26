---
title: Exposing an existing API to an AI assistant (MCP) - reuse the API-key auth scheme, and never trust that "the controller is already scoped" covers the service layer
source: refinement and implementation sessions on an SEO SaaS (2026-08/09)
type: discovery
date_integrated: 2026-08-05
tags: [mcp, idor, authorization, refinement, security, patterns]
relevance_to_jengo: reusable pattern for "expose existing API as an AI-assistant tool" tickets, plus a recurring class of authorization bug worth checking for on any {resource}-by-ID endpoint
---

# Exposing an existing API via MCP: reusable auth scheme + the ownership-check-at-the-call-site trap

## Core Claims

1. A product that already has a personal API key (header-based) registered as a real authentication scheme, selected per request by a policy scheme that forwards to either the API-key handler or JWT, is the credential to reuse for an MCP server or connector. If the API-key handler produces the same claim shape as the JWT path, every existing `[Authorize]` / role attribute keeps working unchanged. Do not propose a parallel auth system.
2. Not every endpoint that takes a `{resourceId}` route parameter checks that the resource belongs to the caller. Sibling endpoints in one controller family often diverge: one filters by the caller's user id, another looks the resource up directly by id. That is an IDOR: authenticated but not authorized.

## Key Concepts

- **Policy scheme**: inspects the request (presence of an API-key header) and forwards authentication to one of two underlying schemes, so web sessions and tool clients share one set of authorization gates.
- **IDOR**: authentication (rejects anonymous callers) and per-record authorization (does the caller own this record) are separate checks; an endpoint can have one without the other.

## Implications

1. **Refinement pattern:** when a ticket asks to expose an existing SaaS to an external AI assistant, first check whether a header/token auth scheme already exists next to the cookie/JWT one. If the claim shape matches, say so explicitly in the technical notes.
2. **Review heuristic:** any `{id}`-in-route endpoint that queries a table by that id directly (`.FindAsync(id)`, `.Where(x => x.Id == id)`) without an accompanying owner filter is a candidate IDOR, even in a codebase that authenticates every route. Grep for the lookup pattern near controller actions whenever you touch a resource-scoped endpoint family.
3. **Reuse the existing ownership helper.** Before writing a bespoke owner filter, look for the base-class helper the repo already has (an admin-aware "get my resource or null" method). It is the pattern reviewers expect.
4. **File a separate follow-up ticket** for a security gap found incidentally; do not patch it only inside a new tool wrapper, because the raw REST endpoints would stay exposed to other clients.
5. **Reactive one-endpoint-per-ticket fixing does not converge** when a repo has dozens of unscoped lookups and the scoped helper is opt-in. The structural fix is an analyzer rule, a review checklist item, or an action filter that resolves and injects the already-scoped resource so the unscoped call is not reachable from a controller action. Scale like that is a scoping decision for a human.

## The trap: the check lives in the controller, not in the service

A watchdog or refinement note said the MCP wrapper "does not need its own ownership check" because the controller actions were already fixed. That was incomplete: the service method the controller calls afterwards has no ownership awareness of its own. The ownership check exists only one layer up, at the call site, and does not travel with the method. An MCP tool (or background job, or other controller) that calls the service method directly is a newly introduced IDOR on day one.

The tool therefore kept its own explicit ownership check (admin bypass, otherwise owner-scoped lookup), verified live: an unowned id is rejected with no data, an owned one returns the result.

**Takeaway:** when a task says a target is "already ownership-scoped" and names both a controller action and a lower-level service method as options, check the SPECIFIC method your new code will call. A scoped controller over an unscoped service is the default shape in such codebases, not the exception. "Endpoint X is fixed" is a claim about one call site, never a property of the data it returns.

## Variants seen in later refinements

- Some candidate tool methods have no service method at all: the ownership check is inline controller code, so a non-HTTP consumer must replicate the scoped query itself rather than reuse a shared method.
- A list endpoint can be correctly scoped while its single-record sibling is not.
- When a task's purpose is to NARROW trust (scoped API keys, public API, webhook, connector), fold any found ownership gap on the exposed endpoints into the SAME task's done-when: a "limited" key is strictly less safe than advertised if it can still read other tenants' records by guessing ids. Unrelated IDORs found on the side stay their own ticket.

## Connections

- Same family as the "authentication present is not authorization correct" attribute-scoping gotchas logged elsewhere.
- Precedent for filing concrete follow-up security tickets discovered incidentally during other work instead of folding them into an unrelated ticket's scope.
- Orchestration-loop pattern (a ticket cycling between refined and blocked with no PR ever created): see [[watchdog-blocker-resolved-zero-attempt-loop]].

## Actionable Takeaways

- In refinement Phase 2, explicitly check for the ownership filter on every endpoint AND the underlying service method the new integration will call.
- When building a new integration surface (MCP, webhook, connector) on an existing key/token mechanism, verify the claim shape matches the existing authorization gates before assuming a new auth flow is needed.
