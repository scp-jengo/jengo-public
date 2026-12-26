---
title: jengo-agi spawn-path stdout format change — verify every consumer, not just the one the PR names
date: 2026-09-05
tags: [jengo-agi, review, spawn-path, stdout-parsing, merge-conflict]
related_task: 1013
related_pr: <github-org>/jengo-agi#152
---

## What happened

Task 1013 ("chat with completed agents via Claude Code session resume") required capturing
the real Claude Code session id from a dispatched CLI run, which meant changing
`orchestration-launch.ps1`'s `claude` invocation from plain `--print` text output to
`--print --output-format stream-json --verbose`. This is a spawn-path change: every future
dispatch's `stdout` is now a sequence of JSON event lines instead of plain assistant text.

The PR's own commit message correctly reasoned about ONE class of existing consumer:
`AgentCoordinator`'s rate-limit / instant-death / auth-failure substring detectors
(`DetectRateLimitSignal`, `DetectInstantDeathSignal`, `DetectAuthFailureSignal`,
`IsSilentExitSignal`) — all plain `string.Contains(...)` checks with no line-shape
assumptions, so they still find their target phrases verbatim inside a stream-json line's
JSON-encoded text field (JSON only escapes quotes/backslashes/control chars, not ordinary
ASCII words/punctuation — so a phrase like "Failed to authenticate" or "HUMAN_ONLY:" that
doesn't itself contain a `"` survives JSON-string-encoding byte-for-byte).

What the PR's own reasoning did NOT mention: a **sibling task (1570, score-gate wiring)**
had — independently, concurrently, already merged to develop — added a SECOND stdout
consumer in the exact same function: `work.AgentScores = TaskScoreOutput.Parse(stdout)`,
a regex scan for a `[TASK_SCORES: value=8 effort=5 ...]` tag the agent prints as its own
final line. This is exactly the ADJACENT-FIX-REGRESSION / STOWAWAY-SEMANTIC-DUPLICATE shape:
two PRs both insert new code reading the same shared variable, right next to each other,
non-conflicting from git's point of view textually (git actually DID flag it as a content
conflict here because both hunks anchored on the same insertion point — but the same risk
exists any time a stdout-format-changing PR and a stdout-format-ASSUMING PR land close
together without either one seeing the other).

## The generalizable check

**Whenever a diff changes the *format* of a subprocess's captured stdout/stderr (plain
text → structured/JSON, log level added, a wrapper CLI's `--verbose` flag toggled, etc.),
grep the WHOLE file (and any sibling files) for every OTHER read of that same stdout
variable — not just the consumers the PR's own commit message reasons about.** For each
one found:
1. Identify what shape of substring/pattern it depends on (a literal phrase, a regex tag,
   a JSON field).
2. Check whether the new format could break, truncate, or double-encode that pattern —
   in particular, whether the pattern contains characters JSON (or whatever the new format
   is) escapes (`"`, `\`, control chars) that could split a literal match.
3. Verify LIVE with a throwaway test using a realistic sample of the NEW format (not just
   reasoning) — a JSON-escaped version of a real tag/phrase is cheap to construct and
   removes doubt cheaply.

This is the same family as `PARALLEL-IMPLEMENTATION-PATH-UNGATED` and
`SIBLING-GATE-COUPLING-STALE-ON-DELETION` in the review checklist, but the trigger here is
a **shared raw-string variable read by independently-written consumers**, not a shared
gate/config object or a shared UI section.

## Secondary finding in the same PR (non-blocking, filed as a follow-up note)

`AgentInstance.SessionId` is overloaded: for CLI-mode dispatches it now holds a real,
resumable Claude Code session UUID (task 1013); for the (currently dormant, but
deliberately kept switchable per the task 1014 ADR) EmotionChat execution mode, it holds a
different scheme entirely (`"jengo-agi-{agentId}"`, an internal EmotionChat pseudo-id — see
`ExecuteEmotionChatSessionAsync`). The new Chat button (`v-if="a.sessionId"`) and the new
`POST /api/agents/{id}/chat` endpoint don't distinguish the two — an EmotionChat-mode agent
would show a Chat button that always fails when clicked (`claude --resume <bad-id>`). Not
reachable today (EmotionChat mode is health-gated off), so this shipped as an approved,
merged PR with the gap named as a follow-up rather than a blocker — same proportionality as
`ORTHOGONAL-DEFERRED-DECISION`/`DOD-ASSERTS-PRE-EXISTING-PROTECTION` in the review
checklist. Fix direction if EmotionChat mode is ever revived: gate on session-id shape
(Claude Code ids are UUIDs; EmotionChat's own scheme has a distinguishable prefix) or add
an explicit per-agent `ExecutionMode` field instead of overloading `SessionId`'s meaning.

## Reuse

Add "grep every OTHER consumer of the same stdout/stderr variable, not just the ones the
PR's commit message names" to the mental checklist whenever a reviewed diff touches a CLI
invocation's output-format flags in a long-lived orchestrator (jengo-agi's
`AgentCoordinator.ExecuteClaudeCodeSessionAsync` is exactly this shape, but the pattern
applies to any process-spawning coordinator with more than one stdout-parsing feature).
