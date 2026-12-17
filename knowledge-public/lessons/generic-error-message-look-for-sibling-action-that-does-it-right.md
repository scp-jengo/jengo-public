---
title: A generic error message: a sibling action in the same file often already shows the right pattern
type: lesson
tags: [engineering, review, process]
---

# A generic error message: a sibling action in the same file often already shows the right pattern

A bug ticket read "click Approve, get a generic 'approval failed'". The cause was a blanket `catch (Exception)` in one controller action that returned a fixed string regardless of cause, while a sibling action in the same file already caught the specific exception type and returned its message.

When the symptom is a generic error with no detail, do not specify "add better error handling" in the abstract. First grep sibling actions in the same controller or service for an existing try/catch with a specific exception and surfaced message, and name it as the template in the spec. It shortens the work and keeps behavior consistent.
