---
title: Source presence ≠ feature presence — UI verification gap
source: ClickUp task 869cft8kk (content browser website filter), PRs #182, #304, #514
type: anti-pattern
date_integrated: 2026-05-23
tags: [verification, UI, pre-implementation-check, conditional-rendering]
relevance_to_jengo: Prevents repeated "already implemented" false positives that bounce tasks for months
---

# Source presence ≠ feature presence

## Core Claims

1. Grep-based pre-implementation verification can find the variable, the state, and the JSX, and still be wrong about whether the user can use the feature.
2. A `<select>` (or any UI element) hidden behind `if (websites.length > 1)` is, for single-website users, exactly the same as not implementing it.
3. The verification gap is **rendering conditions**, not code paths. The code path exists; the render condition excludes the reporter's account.

## Concrete instance

Task 869cft8kk (content browser filter on website) bounced 3 times:
- PR #182 (2026-03-13): added `filterWebsiteId` state + `<select>` gated on `websites.length > 1`.
- PR #304 (2026-03-23): same gate still present.
- Pre-implementation verifications (#90120206476318, #90120206476652, #90120206477153) cited line 66 (state) and lines 362-369 (dropdown) as evidence the feature was complete. They never checked the gate condition.
- User repeated: "I don't see the filter" — because they have one website. The gate hid it.
- PR #514 (2026-05-23): removed the gate, made the filter always visible.

## Verification rule

When a task is reported as "I don't see X" and the codebase grep shows X exists:
1. Find the conditional that controls X's render.
2. Evaluate that conditional in the reporter's actual account state (data, role, plan tier).
3. If the conditional can be false for the reporter, the feature is **not implemented for them** — re-open, don't close.

## Implications for Jengo

- Pre-implementation verification ("Pattern 122") is not a sufficient gate by itself when the symptom is "user can't see it". It must include a render-condition audit, not just an existence check.
- "Already implemented" comments should always cite the conditional under which the element renders, not just the line number where it's defined.
- For UI tasks specifically: the verification artifact must be a screenshot or a render condition matrix, not a grep result.

## Connections to existing knowledge

- Pattern 240 (status-to-workflow routing) — the agent honoring TESTING status caught this loop after 2 false-positive verifications, but only after the loop had already cost months.
- Anti-sycophancy: agreeing with "already implemented" verification was the cheap path; verifying the render condition was the costly correct path.

## Actionable takeaway

In `BuildTodoTaskPrompt` (and any "is this already done?" check):
- Don't accept "state exists + JSX exists" as sufficient evidence.
- Require: "feature renders for the reporter's account state" as the bar.
- For UI tasks, the minimum verification is a render-condition audit on the smallest non-trivial test case (e.g., websites.length === 1).
