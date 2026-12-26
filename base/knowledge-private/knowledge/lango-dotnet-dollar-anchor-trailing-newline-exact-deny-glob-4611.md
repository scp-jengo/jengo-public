---
name: lango-dotnet-dollar-anchor-trailing-newline-exact-deny-glob-4611
description: In .NET, regex `$` matches before a final newline, so a validation pattern ending in `$` accepts "name\n"; a whole-value glob match then misses an exact deny while a `*` allow still matches. Fix with \z.
metadata:
  type: project
---

Task 4611 (Lango board 64), refined 2026-09-30. An audit of every fixed-pattern Regex in the source found the `$`-anchored allowlist flaw in two validation patterns (a service-name pattern and a namespace pattern); operator-supplied patterns were out of scope. The handler had no tests.

**Rule:** for validation regexes on values that later feed policy globs or audit strings, anchor with `\z` (or check characters explicitly); an allowlist that admits a trailing `\n` turns a deny rule into a no-op for that variant. Pre-seeded effort 1 was raised to 2 for the second regex plus new tests.
