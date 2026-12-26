---
title: Claude Code CLI --output-format stream-json/json schema, and --resume works across working directories
source: task 1013 (jengo-agi, "Chat with completed agents via Claude Code session resume")
type: discovery
date_integrated: 2026-09-05
tags: [claude-code-cli, jengo-agi, session-resume, stream-json, orchestration, agent-coordinator]
relevance_to_jengo: jengo-agi's AgentCoordinator spawns every dispatched task as a Claude Code CLI subprocess via orchestration-launch.ps1 — this is the exact mechanism, verified by direct experiment on this host, not documentation.
---

# Claude Code CLI --output-format stream-json/json schema, and --resume works across working directories

## Core Claims

1. `claude --print --output-format stream-json` REQUIRES `--verbose` or the CLI refuses to start ("Error: When using --print, --output-format=stream-json requires --verbose") — confirmed by direct experiment, not documented anywhere obvious.
2. `--output-format stream-json --verbose` emits one JSON object per stdout line: a `system`/`init` event first (carries `session_id` immediately, before any real work happens), zero or more `assistant`/`user`/`rate_limit_event`/tool-call events, and always a final `type:"result"` event carrying the authoritative `session_id`, `result` (final text), `usage` (`input_tokens`/`output_tokens`/...), `total_cost_usd`, `is_error`, `num_turns`.
3. `--output-format json` (no `--verbose` needed) is the single-shot variant: the process blocks until done and prints exactly ONE JSON object, shaped identically to the stream variant's final `result` line.
4. **`claude --print --resume <sessionId> ...` works from ANY working directory, not just the one the original session ran in** — confirmed by resuming the same session from `C:\temp` and then again from a completely different repo directory (`<jengo-root>-agi`); both resumes returned the correct, contextually-aware reply. Session lookup by `--resume` is NOT scoped to cwd.
5. Piping the follow-up prompt via stdin (no positional argument) works identically with `--resume` as it does on a fresh `--print` call — this means a resume caller never needs to shell-escape arbitrary user text into a command-line argument.

## Key Concepts

- **stream-json vs json**: `json` = one blocking response, use for a single Q&A turn. `stream-json` = one line per event as it happens, use for long-running dispatches where a live console/log needs to show progress; `--verbose` is a hard requirement, not optional, whenever the two are combined with `--print`.
- **The `result` event is authoritative**: earlier `assistant`/`system` events can also carry a `session_id` field, but only the LAST line (`type:"result"`) should be trusted as the final state — a session that dies mid-run (killed, crashed) may have emitted `assistant` events without ever reaching `result`.
- **Session resume is cwd-independent**: this is a strong, verified property. It means an orchestrator does not need to track a "working directory" per agent instance in order to support resuming its session later — the session id alone is sufficient. (jengo-agi's `AgentCoordinator.AgentInstance` had no such field before this task, and none was added — `SendChatMessageAsync` just runs the resume call from a fixed constant directory, `GetJengoRoot()`, purely as a stylistic convention matching the original dispatch's own cwd, not because resume requires it.)

## Architecture / Mechanism

Captured, real (trimmed) samples from this host:

```json
{"type":"system","subtype":"init","cwd":"C:\\temp","session_id":"5119a736-...","model":"claude-sonnet-5"}
{"type":"assistant","message":{"content":[{"type":"text","text":"OK"}]},"session_id":"5119a736-..."}
{"duration_api_ms":2093,"stop_reason":"end_turn","session_id":"5119a736-...","total_cost_usd":0.03,"usage":{"input_tokens":2,"output_tokens":4},"is_error":false,"num_turns":1,"subtype":"success","result":"OK","type":"result"}
```

A resume call, single-shot json format:
```json
{"session_id":"5119a736-...","total_cost_usd":0.0047,"usage":{"input_tokens":2,"output_tokens":16},"is_error":false,"result":"You asked me to reply with exactly: OK","type":"result"}
```

Extraction logic (verified against both a hand-written synthetic sample AND the real captured output above — see `JengoAGI.Services.AgentCoordinator.ExtractResultSessionId`/`ParseChatCliResult`): scan stdout lines from the END (tolerates trailing blank lines or crash noise after the JSON), parse the first line that starts with `{` and try-parses as JSON, check `type=="result"`, read `session_id`/`result`/`usage`/`total_cost_usd` off it. Never throw on a non-JSON line — a session that produced plain `--print` text (older launcher, or a hard crash before any JSON output) must fail closed to "no session id captured", not crash the caller.

## Implications for Jengo

- Any future jengo-agi feature that needs to know a dispatched session's real Claude Code session id (not the `jengo-agi-{agentId}` synthetic id emotion-chat mode used) must go through `--output-format stream-json --verbose` (long-running dispatch) or `--output-format json` (single-shot call) — there is no other way to get `session_id` out of the CLI in `--print` mode.
- Because resume is cwd-independent, a future feature needing to resume a session does NOT need to persist/track the agent's working directory — only the session id. This simplifies `AgentInstance` and avoids a whole class of "which directory was this in" bugs.
- `--verbose` being mandatory with `stream-json` is a real CLI validation rule that will bite anyone hand-rolling a `claude --print --output-format stream-json` invocation without it — the error message is clear, but only once you're already looking at a failed spawn.

## Connections to Existing Knowledge

- `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` — this task's own verification used a new variant of that harness family: a console app that `ProjectReference`s the real `JengoAGI.csproj` and makes REAL `claude` CLI subprocess calls (not mocked), the first isolated-harness use case in that doc's history to deliberately spawn a real external CLI process with real API cost as part of "isolated" verification. Worth a cross-reference update to that file if a similar case recurs.
- `jengo-agi-project-configuration-reads-from-bindir-not-source-root-1148.md` and the wider "bin dir vs content root" family — `GetJengoRoot()`'s fallback constant (`<jengo-root>`) happened to already be correct on this host with zero setup, which is why the harness needed no `configuration.json` at all; a different host would need one, matching the existing pattern documented elsewhere for `ProjectConfigurationService`.

## Actionable Takeaways

- When spawning `claude --print` for a long-running task where BOTH live console streaming AND the final session id are needed, always pair `--output-format stream-json` with `--verbose` — never try one without the other.
- When only a single Q&A-shaped turn is needed (a chat reply, a one-off probe), prefer `--output-format json` over `stream-json` — simpler to parse (one JSON blob, not N lines) and doesn't require `--verbose`.
- Don't add "working directory" tracking to any future agent-session data model on the assumption that session resume needs it — it doesn't, verified live, twice, from two different directories.
