---
title: A tool-calling AI agent that resolves relative time needs "now" injected per message
type: pattern
tags: [ai-agent, tool-use, llm, system-prompt, date-time]
---

# A tool-calling AI agent that resolves relative time needs "now" injected per message

## Core claims

1. An LLM has no reliable in-band knowledge of the current wall-clock time. Its training cutoff is not "now", and nothing in a typical system prompt corrects that unless you say so.
2. A tool schema that asks for an absolute timestamp (ISO 8601) for a relative phrase ("tomorrow morning", "next Monday", "in an hour") silently produces a plausible but wrong date when the model is never told the current date. There is no error: the value parses fine and the wrong day only surfaces when the scheduled action fires.
3. This is a silent-wrong failure, not a loud one, which is why it persists. Check every tool with a date/time parameter, not only the one you are adding.

## Fix

Append a current date/time block (with timezone) to every user message, not just once in the system prompt. A conversation can be resumed hours or days later, so a system-prompt-only value freezes "now" at the run's creation time. If another block is already appended per message (for example screen context), follow that precedent.

Care point: any code that strips per-message meta blocks before showing messages to the user must be updated so the first appended block is still cut off, or it leaks into the UI.

## Takeaway

When reviewing or building a prompt or tool schema that asks a model to compute a timestamp from human phrasing, verify that a current-date-and-time anchor is in the same context window, refreshed each turn.
