---
title: A downstream consumer's own fallback can silently undo an upstream single-source-of-truth fix
type: pattern
tags: [code-review, refactoring, fallback-logic]
---

# Changing what "unset" means requires sweeping every reader

## Case

A fix centralized "what is the clickable URL for this task entry" into one function: stored URL, else a derived link for one id format, else an empty string for a legacy id format that deliberately has no URL yet. Every entry went through it, so the shared field's `Url` was the final answer, including the deliberate empty string.

A different consumer of that same field (feeding a prompt) kept its own fallback: `!string.IsNullOrEmpty(t.Url) ? t.Url : <derived link by pattern>`. It assumed empty always meant "not computed yet, derive one". For the legacy id format the derived link 404s. The two fallbacks were each reasonable alone but incompatible once the fix changed what "empty" means. A superseded sibling PR had chased the same symptom, and the central fix never grepped for other raw readers of the field, so the bug survived under a new ticket.

## Rule

When a fix changes what a shared field's unset value means ("empty" is now a deliberate answer), grep for every other reader of the field, not only the call site the bug report named. Any `IsNullOrEmpty(x) ? x : <default>` is a candidate for silently re-breaking the fixed case.

For any PR described as "centralize X" or "resolve Y once", the review checklist should include "other readers with their own fallback logic". It is the same principle as sweeping every consumer after a producer-side format change.
