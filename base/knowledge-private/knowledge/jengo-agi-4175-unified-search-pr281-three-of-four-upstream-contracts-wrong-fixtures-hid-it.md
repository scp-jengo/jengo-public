# Unified search PR #281 (task 4175): three of four upstream contracts were wrong, hand-written fixtures hid it

Date: 2026-10-17. Task 4175 (jengo-agi), review dispatch. Verdict CHANGES REQUESTED, review_confidence 15.

## What happened
PR #281 added `UnifiedSearchService` (parallel fan-out to JengoWork, JengoMeet, JengoKnowledge, JengoMail), `GET /api/search`
and a read-only `search_jengo` MCP tool. It was already marked APPROVED (by the implementer's own GitHub account) with
"1869/1869 tests pass". Nothing in the PR was ever run against a real upstream response.

Reading each source against the upstream repo's origin/develop and then running one live call found:

| Source | Defect | Proof |
|---|---|---|
| JengoWork | `GET /api/tasks?search=` - there is no `search` parameter; ASP.NET model binding ignores unknown query params and answers 200 with the unfiltered list | live: a nonsense query and a real query return the identical page and total; the list action has no search parameter |
| JengoMail | sends `Authorization: Bearer`; the search endpoint only authenticates the `X-Api-Key` header (`ApiKeyAuthHandler.HeaderName`) | throwaway test capturing the request: no X-Api-Key header |
| JengoKnowledge | reads `Heading/Content/SourceTitle/SourceUrl/Score`; `KnowledgeToolService.ExecuteAsync` serializes camelCase | throwaway test with a real-shaped body: hit comes back as "Knowledge chunk 1", no url/score/excerpt |
| JengoMeet | matched its real shape (`results.meetings/items`, `X-Api-Key`) | throwaway test OK |

Also: relevance (`Score`) is only filled for Knowledge and the four lists are concatenated, not ranked; only Work had a mapping test.

## Why it slipped through
- The tests used fixtures written by the same author from the same assumption, and the stub HTTP handler matched on URL prefix only, so a wrong query string could never fail.
- An unknown query parameter is not an error in ASP.NET: the "search" silently turned into "list everything", which still returns plausible-looking 200 JSON.
- Each Jengo service picks its own auth header and its own JSON casing (Knowledge tool output is camelCase via `Camel`, many anonymous-type endpoints are PascalCase).
- The implementer's approval was a self-review in a different account; it checked the wiring, not the contracts.

## Reusable check for any aggregator / adapter PR
1. For every outbound call, open the upstream controller or handler and compare route, parameter names, auth scheme and response keys (case-sensitive `TryGetProperty` is a casing trap).
2. For a "search" call on a list endpoint, send a nonsense query and a real one and compare `total`: equal totals mean the parameter is ignored.
3. Capture the request in a throwaway test (headers and URL) rather than trusting a prefix-matching stub; feed the stub the real response shape, not an invented one.
4. A result field the task requires (relevance, canonical id) must be non-null for every source, not just the one that happens to have it.

## Fix direction given to the implementer
Add a `q` filter to TaskManager `GET /api/tasks` (separate PR in taskmanager) and use `page=1`; send `X-Api-Key` to JengoMail; read camelCase in the Knowledge parser and derive a canonical id from `sourceUrl`; give every hit a relevance value and rank the merged list; add per-source contract tests; consider an `ISearchSource` DI list as the real extension point.

Related: [[headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser]], the review checklist item "CLIENT-CAPTURED-AUTH-PARAMETER-NEVER-FORWARDED" (client/server halves built in parallel).
