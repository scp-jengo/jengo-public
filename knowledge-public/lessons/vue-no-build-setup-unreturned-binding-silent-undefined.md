---
title: In a no-build Vue 3 app, a template binding missing from setup()'s return value is silently undefined
type: pattern
---

# In a no-build Vue 3 app, a template binding missing from setup()'s return value is silently undefined

A "black screen when opening a finished session's log" bug was first diagnosed, plausibly but wrongly, as an unguarded `.length` on a malformed log entry. Static analysis of the parser and a scan of thousands of real log files found no malformed entries. The real defect was one line away: two helpers were declared with `const` inside `setup()` but never added to the object `setup()` returns, so `v-if="parsedLogEntries.length"` evaluated `undefined.length` on every open.

Why it is silent: in a single-file, no-build Vue 3 app (no SFC compiler, no lint pass catching unused values), the runtime template compiler resolves unknown identifiers through a proxy that returns `undefined` for missing keys. That is not a build error or a ReferenceError; at most a dev-mode console warning ("Property was accessed during render but is not defined on instance") that is easy to miss. The TypeError appears later, at the point of use, possibly one `v-if` away from the real defect.

How to apply: when a stack trace shows `Cannot read properties of undefined` inside a compiled render function, do not assume the value is bad. First check whether the identifier is actually in `setup()`'s returned object. Also scan for other declared-but-unreturned names, and check real data before accepting a data-shape theory.
