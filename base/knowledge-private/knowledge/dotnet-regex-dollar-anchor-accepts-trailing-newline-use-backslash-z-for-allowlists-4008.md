---
title: .NET Regex `$` matches before a trailing "\n": allow-list validation of ids and paths needs `\z`
source: JengoWork task 4008 (jengo-agi /api/tools gateway, PR #212), found while writing the tests, 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [dotnet, regex, validation, path-traversal, security, csharp]
relevance_to_jengo: every jengo-agi (and other C#) endpoint that turns a caller-supplied id into a file path or glob relies on an allow-list regex; the usual `^[a-z0-9]{32}$` quietly lets one extra character through
---

# .NET Regex `$` matches before a trailing "\n": allow-list validation needs `\z`

## Core Claims
1. In .NET, `Regex.IsMatch("0123456789abcdef0123456789abcdef\n", "^[0-9a-f]{32}$")` is **true**. `$` (without `RegexOptions.Multiline`) matches at the very end of the string *or before a final `\n`*. So an id pattern written the obvious way accepts "valid id + newline".
2. `\z` is the strict end-of-string anchor. Use `^...\z` for every allow-list that guards a path, a glob, a job id, a route value or anything spliced into a command. (`\Z` has the same trailing-newline leniency as `$`; do not use it.)
3. It does not need a hostile caller to matter: the value with a newline is a different string than the one you stored, so it can miss a lookup, land in a log line as two lines, or reach `Path.Combine` with an invalid file-name character and throw a 500 instead of a clean 400.

## How it was found
Task 4008 validates three caller-supplied values (`meetingId`, `symbol`, `jobId`). Writing the negative-case theory for the job id, the case "32 hex characters plus `\n`" was added as an afterthought and **failed**. A mutation check (temporarily putting `$` back) failed exactly that one row, so the test has teeth. All three patterns now end in `\z`, each with a trailing-newline test row.

## Where it bites in HTTP handlers
- Route values (`/api/tools/jobs/{jobId}`) can carry `%0A`; JSON string bodies can carry `\n`.
- The check is usually written once and copy-pasted; grep the repo for `IsMatch` with `$"` or `$'` patterns when auditing.

## Actionable Takeaways
- Anchor allow-lists with `^` and `\z`, not `^` and `$`.
- Every validation theory gets a "valid + trailing newline" row next to `../x`, a glob character and an over-long value.
- Do the mutation check when you add a security-relevant test: flip the guard, watch the test fail, flip it back.
- Cheap alternative that cannot have the problem: compare against a `HashSet`, or `string.All(c => ...)` plus a length check.

## Connections
- The gateway itself: `jengo-agi-tools-gateway-4008-key-scopes-wave-v1-prefix-trap.md` (refinement facts) and `jengo-agi-new-agent-backed-endpoint-recipe-real-routes-over-loopback-kestrel-4008.md` (how it was built and verified).
- Related regex traps in this knowledge base: `regex-word-boundary-underscore-filename-matching-3497.md`.
