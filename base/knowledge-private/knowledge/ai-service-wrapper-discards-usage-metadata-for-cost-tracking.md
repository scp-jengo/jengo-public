---
title: AI-service wrapper methods commonly discard token/character usage metadata needed for cost tracking
type: pattern
date_integrated: 2026-08-08
tags: [llm, cost-tracking, api-design, csharp, review]
relevance_to_jengo: recurring shape for any "log AI usage / estimate AI cost" task across any repo with an LLM or TTS service wrapper
---

# AI-service wrapper methods commonly discard usage metadata

## Core Claims

1. When a codebase wraps an LLM or TTS provider call behind a helper method that returns just the
   generated content (`Task<string?> Vraag(...)`, `Task<byte[]?> MaakAudio(...)`), the wrapper's
   HTTP-response parsing code almost always reads the FULL JSON body — including the provider's
   own usage block (`usage.prompt_tokens`/`usage.completion_tokens` for OpenAI,
   `usage.input_tokens`/`usage.output_tokens` for Anthropic) — but then only extracts and returns
   the content field, discarding the usage numbers on the same line. This is invisible until a
   task explicitly asks to measure/log AI cost; up to that point the discarded data was simply
   never needed by any caller.
2. The minimal-invasive fix is to change the wrapper method's return type from the bare
   content type to a small record `(Tekst, TokensIn, TokensUit)` — NOT to add a new parallel
   `VraagMetGebruik`-style method. A parallel method duplicates the entire HTTP-call/parsing body
   and both versions silently drift the next time the provider's request shape changes (new
   model param, new tool-calling format). Changing the one shared method's signature and updating
   every call site (`.Tekst` instead of the bare string) is more edits up front but leaves exactly
   one code path per provider integration.
3. Not every call site of the now-usage-aware method should ALSO start writing usage-log rows —
   a task's scope is often narrower than "every call site of this method." Distinguish by reading
   the task's own AI-aanroeppunten / call-site list literally: call sites explicitly named get
   logging added; call sites NOT named still need their code adapted to the new return shape (to
   keep compiling) but should NOT get a new logging call bolted on, even though it would be
   trivial to add. Silently expanding logging to unlisted call sites is scope creep on a "just
   measure, don't touch business logic" task, even though it feels helpful.
4. A multi-round tool-calling chat loop (the model calls a tool, gets a tool result appended to
   the conversation, then is re-invoked) makes MULTIPLE separate provider calls per single logical
   "chat turn" from the caller's point of view. Each round has its own `usage` block; the wrapper
   must sum tokens across ALL rounds before returning, not just capture the final round's usage —
   otherwise multi-round conversations (which use MORE tokens, the exact ones a cost-tracking
   feature cares most about) systematically undercount.
5. A character-based cost unit (ElevenLabs TTS, billed per character of input text) is simplest to
   capture as the length of the ORIGINAL text handed to the synthesis method, not the length after
   internal reformatting (added pause markers, split-and-rejoined segments for a multi-segment PCM
   pipeline) — the reformatting differences are a rounding error against the ticket's own framing
   ("geschatte kosten" / estimated cost), and using the pre-transformation length keeps the metric
   simple to verify by inspection.

## Architecture / Mechanism

```
LlmService.Vraag(systeem, berichten)
  → HTTP call to provider
  → parse response JSON: content field (existing) + usage block (NEW: extract, don't discard)
  → return LlmAntwoord(Tekst, TokensIn, TokensUit)   // was: return string

Caller (logging call site):
  var resultaat = await llm.Vraag(...);
  if (resultaat is not null)
      await gebruik.Log(type, deelnemerId, resultaat.TokensIn, resultaat.TokensUit);
  var tekst = resultaat?.Tekst ?? Fallback;

Caller (out-of-scope call site, same method, no logging added):
  var tekst = (await llm.Vraag(...))?.Tekst;   // adapted to compile, nothing else changes
```

The usage-log write itself should be its own small service with its OWN try/catch around the DB
write (`AiGebruikService.Log` in this task) — a failing log write must never surface as a failure
of the underlying AI-powered feature the user is actually waiting on.

## Implications for Jengo

- On any "measure/log AI usage" or "add cost tracking" task, the FIRST thing to check is whether
  the project's LLM/TTS wrapper methods currently discard usage data that the provider's response
  already contains — this is the default state, not the exception, across every codebase seen so
  far with a thin custom wrapper (as opposed to an official SDK that already surfaces usage).
- When the wrapper method is shared across MORE call sites than the task's own scope names, plan
  for two categories of edit: (a) call sites the task explicitly lists → get both the signature
  adaptation AND a new logging call; (b) all other call sites of the same shared method → get ONLY
  the signature adaptation, to keep the build green, with zero new logging behavior. Do not let
  "it's just one more line" pull unlisted call sites into scope.
- For any multi-round/tool-calling chat helper, grep for the response-parsing loop and confirm
  usage is summed across ALL rounds, not read once outside the loop or only from the last round.
- For character-billed TTS, prefer the pre-transformation input length as the logged unit unless
  the task explicitly asks for a bit-exact billing reconciliation — simplicity and verifiability
  usually outweigh the small accuracy gap for an "estimated cost" feature.

## Connections to Existing Knowledge

- Related: the schema-side half of the same implementation (new `AiGebruik` table + migration-safety pattern)
- `a client-*` LLM-related tasks in this knowledge base are a plausible next place this exact
  discarded-usage pattern will recur, since a client Insights also wraps an LLM provider behind a
  thin custom service rather than an official usage-aware SDK

## Actionable Takeaways

- Grep any LLM/TTS wrapper's HTTP-response-parsing code for `usage`/`prompt_tokens`/
  `input_tokens` in the raw JSON before assuming usage data isn't available — it is almost always
  already in the response, just not read past the content field.
- Prefer changing the one shared wrapper method's return type over adding a parallel
  usage-returning method, and prefer scoping new *logging calls* narrowly to only the call sites
  a task's own text names, even while adapting every call site to the new signature.
