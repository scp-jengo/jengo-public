---
title: When a ticket assumes an architecture the codebase does not have, reframe it explicitly
type: lesson
tags: [engineering, review, process]
---

# When a ticket assumes an architecture the codebase does not have, reframe it explicitly

Ticket authors often write specs against an assumed architecture. Typical signals: "modify the prompt to include..." while the code is rule-based scoring with no LLM; "add an LLM call" in a deterministic pipeline; "configure the AI agent" in a static catalog; "add a webhook" in a poll-based system.

Detection: during codebase analysis, if the exploration says "no LLM / rule-based / deterministic" but the ticket uses prompt vocabulary, this pattern applies.

The move:
1. In the lead paragraph, name the codebase reality ("the rule-based generator, not an LLM") and say the original framing is preserved in a comment.
2. Name the real integration point as a method and location ("prepend to the candidate list before scoring"), not a prompt template.
3. Never silently translate the spec; the reframe itself is information for the author.

Add an explicit question to the exploration step: "Does the codebase use the architecture the ticket assumes? If not, what is the actual mechanism?" Also budget extra space in length-capped specs for the reframe note.
