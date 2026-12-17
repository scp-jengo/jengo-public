---
title: Aggregator/adapter PRs: verify every upstream contract against the upstream code, because hand-written fixtures hide mismatches
type: review pattern
tags: [review, integration, contracts, testing, search]
---

# Aggregator PR: three of four upstream contracts were wrong, and fixtures hid it

A PR added a unified search service that fans out in parallel to four internal services, an HTTP endpoint and a read-only tool. It was already marked approved (by the implementer's own account) with all tests green, but nothing had ever run against a real upstream response. Reading each upstream's code and making one live call found:

| Source | Defect | Proof |
|---|---|---|
| Source A | called `GET /items?search=`, but the list action has no `search` parameter; ASP.NET ignores unknown query params and answers 200 with the unfiltered list | live: a nonsense and a real query returned identical totals |
| Source B | sent `Authorization: Bearer`, but the endpoint only authenticates an `X-Api-Key` header | throwaway test capturing the request |
| Source C | read PascalCase fields, but the service serializes camelCase | throwaway test with a real-shaped body: the hit came back with no url, score or excerpt |
| Source D | matched its real shape | OK |

Also: relevance was only filled for one source and the four lists were concatenated rather than ranked.

## Why it slipped through

Tests used fixtures written by the same author from the same assumption, and the stub HTTP handler matched on URL prefix only, so a wrong query string could never fail. An unknown query parameter is not an error in ASP.NET, so "search" silently became "list everything" with plausible 200 JSON. Each service picks its own auth header and JSON casing. The self-approval checked wiring, not contracts.

## Reusable check

1. For every outbound call, open the upstream controller and compare route, parameter names, auth scheme and response keys (case-sensitive `TryGetProperty` is a casing trap).
2. For a "search" on a list endpoint, send a nonsense query and a real one and compare `total`: equal totals mean the parameter is ignored.
3. Capture the request in a throwaway test rather than trusting a prefix-matching stub, and feed the stub the real response shape.
4. A field the task requires (relevance, canonical id) must be non-null for every source.
