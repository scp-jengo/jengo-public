---
title: Tightening an optional parameter to "required only on the create path": which existing tests break
type: lesson
tags: [engineering, review, process]
---

# Tightening an optional parameter to "required only on the create path": which existing tests break

A service method's `reason` parameter became mandatory, but only at the moment the call would create a new request record. Calls that hit an existing pending, still-valid approved, or sticky-denied record return early and never re-validate.

That splits the existing tests cleanly by inspecting each test's own seeded state, without running the suite first:
- Tests that seed a pre-existing record and assert on its early-return branch are untouched (`reason: null` stays valid).
- Tests that need a brand-new record (nothing existed, or the existing one's validity window elapsed) now exercise the guarded path and need a real, non-blank reason.

Grep every call site of the tightened method across the whole test project, not just the file that owns it. A second controller shared the same gate, and two unrelated test classes also called it. Pre-classify each hit as "early-return path" or "reaches the new check", and fix them in one pass instead of looping build, fail, fix.
