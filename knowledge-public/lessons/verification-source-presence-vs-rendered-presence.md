---
title: Source presence is not feature presence: a UI verification gap
type: pattern
tags: [verification, ui, conditional-rendering, agents]
---

# Source presence is not feature presence

## Core claims

1. A grep-based "already implemented" check can find the state variable, the handler and the JSX, and still be wrong about whether the user can use the feature.
2. A `<select>` (or any element) hidden behind `if (items.length > 1)` is, for a user with one item, the same as not implemented.
3. The gap is render conditions, not code paths. The code exists; the condition excludes the reporter's account.

## Concrete instance

A "filter by website" control in a content browser bounced three times. Each PR and each "pre-implementation verification" cited the state line and the dropdown line as proof of completion, and none checked the gate `websites.length > 1`. The reporter had one website and kept saying "I don't see the filter". The fix was to remove the gate.

## Verification rule

When a task says "I don't see X" and the code shows X exists:
1. Find the conditional that controls X's rendering.
2. Evaluate it in the reporter's actual state (data, role, plan tier).
3. If it can be false for the reporter, the feature is not implemented for them: re-open, do not close.

## Implications

- "Already implemented" comments should cite the condition under which the element renders, not only the line where it is defined.
- For UI tasks the evidence should be a screenshot or a render-condition matrix, not a grep result, and should cover the smallest non-trivial case (for example exactly one item).
