---
title: A frontend mirror of a backend gate can silently drop the backend's case-insensitivity
type: review pattern
tags: [review, frontend, parity, string-comparison]
---

# Mirroring a backend gate on the frontend: preserve the comparer

## Case

A backend gates "does this lane get score-sorted" off a lane-kind string using a set built with `StringComparer.OrdinalIgnoreCase`. The update endpoint validates a written value case-insensitively but stores the caller's literal casing, so a differently cased value ("Intake" vs "intake") passes validation and persists, and every backend consumer still matches it.

The PR also mirrored the gate on the frontend (so the board renders correctly from a stale cached response), written as a plain JS `Set(['intake', 'refinement', 'ready'])` with `.has(value)`. That is case-sensitive; JS has no case-insensitive `Set.has` without an explicit `.toLowerCase()`. A literal translation of the list silently loses the comparer's behavior.

It did not block the PR: every real write path used the exact lowercase constant and no UI exposes the field, so only a direct API call could introduce odd casing. It was flagged as a non-blocking defensive nit.

## Generalized check

When a PR says "mirror backend gate X on the frontend" and the backend version uses a case-insensitive comparer (`OrdinalIgnoreCase`, `COLLATE NOCASE`, a lowercase normalise step), verify the mirror preserves that. Before deciding severity, trace every write site of the gated field (seed data, self-heal migrations, product UI) to see whether non-canonical casing can actually reach production. "Looks like a faithful mirror" is the blind spot that lets a semantic property (case, URL persistence) quietly not carry over.
