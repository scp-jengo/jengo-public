---
title: OpenAI tool-calling round trip — live API verification pattern + nested-JSON-escaping test gotcha
source: JengoWork task 2959 (TaskManager AI chat tool-calling)
type: discovery
date_integrated: 2026-09-07
tags: [openai, tool-calling, function-calling, testing, taskmanager, headless-verification]
relevance_to_jengo: Jengo builds tool-calling loops on top of OpenAI-compatible chat-completions
  APIs in multiple codebases (TaskManager's AI chat, jengo-agi's own agent dispatch, SEO God's
  content tools). Both halves of this pattern — the live-API sanity check and the test-assertion
  gotcha — recur wherever a service round-trips `tool_calls` back to the model.
---

# OpenAI tool-calling round trip: verification pattern + JSON-escaping gotcha

## Core Claims

1. A tools-array schema and round-trip loop can be verified against the REAL OpenAI
   chat-completions API in seconds, using an existing vault-stored production key, with zero
   app deployment — this is a legitimate, cheap supplement to mocked integration tests, not a
   replacement for them.
2. When a test captures the raw HTTP request body of a follow-up tool-calling round (to prove
   a tool's real result actually flowed back to the model, not just that some reply came
   back), any JSON key/value pair that lives INSIDE the tool's own JSON-serialized result is
   double-encoded in that raw body — its quotes appear escaped (`\"key\":\"value\"`), not
   plain (`"key":"value"`). Asserting on the plain form silently never matches.

## Key Concepts

- **Tool round trip:** round 1 — the model returns `choices[0].message.tool_calls` (content is
  `null`); the caller executes the named function(s), then appends BOTH the original assistant
  message (verbatim, via `JsonElement.Clone()` if extracted from a `JsonDocument` that will be
  disposed) AND one `{role:"tool", tool_call_id, content: <JSON string>}` message per call;
  round 2 — the model answers using that data.
- **Double-encoding:** the tool's JSON result (e.g. `{"linked":false,"message":"..."}`) becomes
  the STRING value of the outer `content` field. When the whole `messages` array is serialized
  again for the round-2 HTTP request, every `"` inside that string gets escaped to `\"`. A raw
  substring search for `"status":"todo"` against the captured request body will never match;
  searching for the outer wrapper's own top-level fields (`"tool_call_id":"call_1"`, which is a
  SIBLING of `content`, not nested inside its string value) or for plain alphanumeric text with
  no quotes (`"todo"`, a distinctive marker string) works fine at any nesting depth.

## Architecture / Mechanism

Verified end-to-end against `api.openai.com` directly (curl, no app involved), using the same
tools array TaskManager's `TaskAiChatService` sends:

1. POST with `tools: [...]` and a user question ("Is the pull request for this task merged?")
   → real response: `tool_calls: [{function: {name: "check_pr_status", arguments: "{}"}}]`
   (confirms the schema is accepted and the description text alone is enough for the model to
   pick the right tool for a natural-language question).
2. Append the assistant message + a `{role:"tool", tool_call_id, content: "{\"linked\":false,...}"}`
   message, POST again → real response: "There is currently no pull request linked to this
   task." (confirms the round trip produces a coherent, factual answer instead of a
   hallucinated guess).

This two-call sequence is the exact shape any bounded tool-calling loop (`for round in
0..MaxRounds`) must implement — a broken loop implementation (wrong message shape, missing
`tool_call_id`, not cloning a `JsonElement` before its parent `JsonDocument` disposes) shows up
immediately as a 400 from the real API or a nonsensical/repeated tool_calls response, which is
a stronger signal than a mocked test alone (a hand-rolled mock response can accidentally encode
a shape the real API would never actually produce).

## Implications for Jengo

- **Verification playbook addition:** for ANY task adding or changing an OpenAI-style
  tool-calling loop, do a live 2-request curl round trip (vault key → tools array → real
  question → capture tool_calls → hand-build the tool result → send it back → read the final
  content) as part of the VERIFICATION GATE evidence, on top of mocked integration tests. It's
  cheap (2 HTTP calls, no app boot) and catches schema/shape bugs mocked tests structurally
  can't (a hand-written mock response only proves your OWN assumed shape round-trips, not that
  the real API produces/accepts that shape).
- **Test-writing rule:** when a test captures a full HTTP request body to prove a tool result
  reached the model (vs. just checking a status code or a final reply), assert on the OUTER
  message wrapper's own fields (`role`, `tool_call_id`) or on plain unquoted substrings from
  the tool's payload — never on a quoted `"key":"value"` pair that lives inside the nested
  JSON-as-string `content` field, since it will be escaped in the raw body text.

## Connections to Existing Knowledge

[[taskmanager-git-branch-pr-status-no-existing-plumbing-1732]] — the `check_pr_status` tool
built this session deliberately always answers "not linked yet" because that predecessor
task's own gap map already established no task-to-branch/PR field exists anywhere in
TaskManager's schema; this doc's live-API check is what confirmed the tool selection and
honest-answer behavior actually works end-to-end, not just that the code compiles.

## Actionable Takeaways

Before shipping ANY new OpenAI tool-calling surface (this repo or another Jengo-adjacent
codebase), budget ~5 minutes for a live 2-call curl round trip against the real API using an
existing vault key, and when writing a test that inspects a captured multi-round request body,
default to checking the outer wrapper fields or plain-text markers rather than nested
quoted key/value pairs.
