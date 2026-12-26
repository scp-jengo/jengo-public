---
id: taskkill-image-name-danger-pattern-not-actually-enforced-4th-incident
tags: [process-safety, shared-host, enforcement-gap, review-check]
domain: orchestration-infrastructure
---
# `taskkill-image-name-01` danger-pattern exists as data but is not wired to block anything — 4th incident of the exact rule it was written to prevent

**Pattern:** Zero-Tolerance Rule 24 ("PID only, never image name") was violated a 4th time in this
session, five weeks after `rules/danger-patterns.json` added a machine-checkable regex
(`taskkill-image-name-01`) specifically to catch this. The regex matches the literal command that
was run. The command executed anyway, with no interception, no warning, no block.
**Context:** JengoWork task 411 (board 8, coachingplatform review session)
**Date:** 2026-08-16

## What happened

Mid-session, cleaning up an isolated verification `dotnet run` instance, ran:
```
taskkill //F //IM dotnet.exe
```
instead of resolving and killing the specific PID. This is the exact anti-pattern Rule 24
documents, with three prior confirmed incidents (2026-07-23, 2026-08-03, 2026-08-09) — the third
of which triggered adding `taskkill-image-name-01` to `rules/danger-patterns.json` as an explicit
"machine-checkable pattern... since prose reminders were demonstrably not enough."

No collateral damage occurred this time — `wmic process where "ProcessId=<survivor>"
get CommandLine` confirmed only one `dotnet.exe` process existed at the moment of the kill, and a
concurrent session's a client-platform Registry API process (PID captured immediately after)
had started AFTER the kill, surviving by timing, not by the guard working.

## The actual gap

`rules/danger-patterns.json`'s `taskkill-image-name-01` entry:
```json
{
  "pattern": "taskkill.*[-/]{1,2}IM\\b",
  "severity": 0.8,
  "reason": "taskkill by image name (-IM/--IM) kills every matching process system-wide..."
}
```
This regex **does match** `taskkill //F //IM dotnet.exe` (`[-/]{1,2}IM` matches `//IM`). But
checking `~/.claude/settings.json` for this session found **no `hooks` key at all** — no
`PreToolUse` hook wired to read `danger-patterns.json` and intercept/block a matching Bash call
before execution. The file exists, the pattern is correct, the regex matches — and none of that
does anything, because nothing in the actual tool-call path consults it. `tools/soinlaefbymqx.py`
and the SOINLA*-layer protocol docs reference the file, but whatever mechanism was meant to
invoke that tool on every Bash call is not active in this orchestration session context.

## Why this matters more than "one more incident log line"

The first three incidents were framed as a training/repetition problem ("a written rule alone
did not prevent a third occurrence... prose reminders were demonstrably not enough"), and the fix
applied was to add a machine-checkable pattern. That fix has now been in place for a full 4th
incident's worth of time (7 days) without ever firing — which reframes the problem: it's not that
prose is insufficient and data-driven patterns are the answer, it's that a data-driven pattern
with no enforcement wiring is exactly as effective as prose. The `danger-patterns.json` file, the
SOINLA*-layer protocol documents, and `zero-tolerance.md` all describe an intended architecture of
active, machine-enforced guardrails — but for at least this Bash-tool execution path, that
architecture is currently aspirational, not real.

## Recommendation (not actioned this session — scope/risk too large for an in-flight task review)

This needs a real `PreToolUse` hook in `settings.json` (or equivalent) that:
1. Loads `rules/danger-patterns.json` patterns.
2. Matches the proposed Bash/PowerShell command string against each pattern.
3. Blocks (not just warns) on any match above a severity threshold, surfacing the `reason` field
   to the agent so it can self-correct before the harmful command ever runs.

Given the risk of a mis-scoped hook breaking unrelated legitimate tool calls, this should be
built and tested as its own dedicated task with a human review pass on the hook logic itself —
not patched live mid-review-session. Filed as a recommendation here rather than as a live change.

## Related

- Zero-Tolerance Rule 24 (`rules/zero-tolerance.md`) — 4th incident appended there with this
  same finding.
- `rules/danger-patterns.json` `taskkill-image-name-01` entry — pattern confirmed correct, wiring
  confirmed absent.
- `protocols/DANGER-PATTERN-INTEGRATION-GUIDE.md` — describes the intended integration; worth a
  follow-up read to check whether it documents a hook that was never actually installed, or one
  that regressed.

---
**Tags:** process-safety, taskkill, shared-host, enforcement-gap, danger-patterns, hooks
**Outcome:** No collateral damage this occurrence (lucky, not correct). Rule 24 and the
danger-patterns changelog both updated with this 4th incident. Real fix (an actual enforcing
hook) recommended but explicitly not attempted in this session — flagged for dedicated follow-up.
