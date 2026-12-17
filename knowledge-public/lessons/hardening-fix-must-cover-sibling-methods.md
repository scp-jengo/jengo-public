---
title: A hardening fix scoped to one call site left an identical sibling method unfixed
type: lesson
tags: [engineering, review, process]
---

# A hardening fix scoped to one call site left an identical sibling method unfixed

A fix hardened one method against malformed AI-generated JSON: it extracted a parse helper that catches `JsonException` and rethrows a diagnosable error, and the controller returned 503 with a correlation id for it. A sibling method in the same class, calling the same model helper and parsing the same shape of response, still parsed directly with no error handling and the default (lower) token cap, and its callers kept the old generic 500. Months later it was reported as a new bug.

No sibling ticket existed; the fix was verified, tested and reviewed, but scoped to the one call site the report named.

When a fix extracts a shared helper or adds error handling, grep the same class and module for other uses of the raw pattern (`JsonDocument.Parse(response)`, default token limits, bare catch blocks) before closing the task, and either fix them or file them explicitly.
