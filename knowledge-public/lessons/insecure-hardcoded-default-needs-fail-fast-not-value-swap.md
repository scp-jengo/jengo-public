---
title: Insecure hardcoded defaults need a fail-fast fix, and the deploy template must be checked first
type: pattern
tags: [security, refinement, fail-fast, configuration]
---

# Insecure compiled-in defaults: fail fast at startup

## Core claims

1. An options class with usable default values for a signing key or seed passwords means that, with the standard configuration binder, a deployment that forgets to set the key does not fail. It silently runs with a publicly known value.
2. This differs from a leaked real credential. A leak needs a human-owned rotation step. A placeholder default needs only a code change: remove the usable default and fail fast at startup if the real value is missing.
3. Before calling the fail-fast change risk-free, check whether production config relies on template substitution (`${VAR}` style). If a deploy step ever leaves the literal placeholder, the fix turns a silent security hole into a startup crash.
4. Do not skip the fix because of that risk. Add an explicit pre-merge item naming the template line so the reviewer confirms substitution is reliable.

## Takeaway

Search deploy and environment folders for the exact config key before writing the done-when list.
