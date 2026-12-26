---
title: A tool-calling AI agent that must resolve relative time expressions needs "now" injected per message, not assumed
source: JengoWork task 1460 (JengoMail, "Send later + undo send"), 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [ai-agent, tool-use, llm, system-prompt, date-time, cross-project]
relevance_to_jengo: Every Jengo-built product with an AI chat/tool loop (JengoMail's AgentService, and structurally any sibling product with a similar "AI proposes an action with a date/time parameter" tool) can carry this exact gap silently, since nothing fails loudly — the model just guesses a plausible-looking but wrong date.
---

# A tool-calling AI agent that must resolve relative time expressions needs "now" injected per message, not assumed

## Core Claims
1. An LLM has no reliable, in-band knowledge of "what time is it right now" — training-data knowledge cutoff is not the same as wall-clock time, and nothing in a typical system prompt corrects for this unless it's explicitly told.
2. A tool schema that asks the model to emit an absolute timestamp (ISO 8601) for a relative phrase ("tomorrow morning", "next Monday", "in an hour") will silently produce a plausible-but-wrong date if the model is never told the current date/time — there is no error, no exception, just a wrong value that only surfaces later when the scheduled action fires on the wrong day.
3. JengoMail's `AgentService.cs` already had exactly this exposure for its `create_calendar_event` tool (system prompt asks for "ISO 8601-tijden met offset" with zero date-of-reference given) before this task — task 1460 added a second exposure (`send_mail`'s new `sendAt` parameter) and, rather than duplicate the gap, fixed the underlying cause once for both.

## Key Concepts
- **In-band time anchor**: the current local date/time (with timezone) sent as part of the conversational context on every message — not just once in the system prompt, since a conversation can span real elapsed time (a chat thread reopened the next day should not use yesterday's "today").
- **Silent-wrong vs. loud-failure**: this class of bug is dangerous specifically because it never throws — the model happily emits a syntactically valid ISO 8601 timestamp that is simply the wrong calendar day, and validation (`DateTimeOffset.TryParse`) passes.

## Architecture / Mechanism
Fix applied in `AgentService.StartOrContinueAsync` (JengoMail): every user message, not just the first one in a run, gets a `[Datum/tijd — nu is het {nowLocal} ({tz.Id})]` block appended (nl-NL culture, `dddd d MMMM yyyy HH:mm` format, matching the existing `CalendarService.FormatSlots` convention for consistency). This had to be a PER-MESSAGE injection, not a one-time system-prompt value, because:
- A run can be resumed hours/days later (`ResumeAfterDecisionAsync`), and the system-prompt-only approach would freeze "now" at the run's creation time.
- The existing `[Schermcontext]` block already used exactly this per-message-append pattern for the same reason (screen context also changes over a conversation) — the date/time block was added following that established precedent, not inventing a new one.

Care point: any downstream code that strips a per-message meta block for user-facing display (JengoMail's `ChatController.RenderMessages` truncates at `"\n\n[Schermcontext"`) needs its anchor string updated to match whichever block now comes FIRST in the appended sequence, or the earlier block leaks into what the user sees.

## Implications for Jengo
- Before adding ANY new AI-tool parameter that accepts a date/time value derived from natural language, check whether the surrounding agent loop already injects a current-time anchor into the conversation. If not, that's a pre-existing latent gap worth fixing at the same time (as here), not a new problem to work around locally.
- This generalizes past JengoMail: any Jengo-adjacent product with an LLM tool loop that can emit a scheduled/relative timestamp (reminders, snooze, follow-ups — cf. sibling JengoMail task 1459 "Auto-reminders + follow-up-drafts + snooze", open concurrently as PR #9 at the time of this task) should be checked for the same gap rather than assumed safe.

## Connections to Existing Knowledge
- Distinct from, but adjacent to, the general LLM-substrate-awareness protocols (`LLM_SUBSTRATE_AWARENESS.md`) — this is a narrow, mechanical context-completeness gap (missing a fact the model needs and has no other way to obtain), not a bias/alignment concern.

## Actionable Takeaways
- When reviewing or building any system prompt / tool schema that asks a model to compute an ISO 8601 timestamp from human phrasing, verify a current-date-and-time anchor is present in the SAME context window as that instruction, refreshed per turn, not just at conversation start.
