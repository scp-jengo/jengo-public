---
title: List/detail fallback asymmetry bug pattern
type: pattern
---

# List/detail fallback asymmetry bug pattern

An index endpoint and a detail endpoint read from the same logical store. Someone notices the store is sometimes empty and adds a SQL (secondary source) fallback to the index endpoint, often emitting synthetic IDs such as `post-{id}`. The detail endpoint does not get the fallback. Result: the list returns cards, `GET /items/{synthetic-id}` returns 404, and the frontend catch handler swallows it and shows the same empty state for every item.

Why it hides: the list returns rows (so it looks like there is data), the detail returns a clean 404 (no error spike), one empty-state path covers both "never fetched" and "fetch failed", and integration tests that only hit the list pass.

Diagnostic: when "show details" fails universally with an empty body, check whether the list has more fallbacks than the detail. Signal phrase from users: "for every item".

Fix: teach the detail endpoint to parse the synthetic ID prefix and route to the same fallback, keeping the DTO shape identical. Treat the prefix convention as a protocol.

Prevention: whenever you add a fallback or a new ID shape to a list endpoint, grep for the sibling `GET /{id}` handler and apply the same fallback there.
