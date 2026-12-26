---
title: FactAccuracyJudge is SEO God's canonical reference for a new LLM-judge/classifier signal
source: JengoWork task 1139 (refinement), SEO God, 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [seo-god, ai-classifier, citability-score, token-gating, refinement]
relevance_to_jengo: task 790's competitive analysis flagged multiple future Citability signals (non-promotional-tone, answer-first-format) as needing a real LLM judgment rather than a heuristic - this doc points every one of those future refinement/implementation sessions at the same reusable code shape instead of re-deriving it.
---

# FactAccuracyJudge is SEO God's canonical reference for a new LLM-judge/classifier signal

## Core Claim
SEO God already has one clean, working example of "call an LLM to classify something into a
fixed set of labels, return structured JSON, never let a bad response propagate as an exception":
`SEOGod.Services/AI/FactCheck/FactAccuracyJudge.cs` (`IFactAccuracyJudge.JudgeAsync`). Any future
task that needs a new LLM-backed classifier signal (found while refining task 1139, non-promotional
page tone, itself split off task 790's CiteWP gap analysis) should be pointed at this file as the
shape to mirror, not asked to invent the JSON-parsing/error-handling approach from scratch.

## Key Concepts
- **Prompt shape**: system prompt names the fixed output labels explicitly in the prompt text
  itself (e.g. `correct|outdated|wrong|hallucinated|absent`) plus a literal JSON schema example;
  user prompt carries only the case-specific data.
- **Call**: `OpenAIService.CompleteAsync(systemPrompt, userPrompt, maxTokens, temperature: 0)` -
  temperature 0 for a classification/judgment call, not a generative one.
- **Parsing**: extract the JSON object by first-`{`/last-`}` slice (tolerant of the model wrapping
  it in prose), `JsonDocument.Parse`, validate the label against a known-set allowlist rather than
  trusting whatever string comes back.
- **Failure path**: a bad/empty LLM response or a parse exception returns a result object with an
  `Error` field set and `Verdict = null` - the caller treats this identically to any other
  provider-call failure (skip/log, never silently score as a specific verdict).

## Implications for Jengo
- Task 790's analysis named two future signals needing "real NLP/LLM investment": non-promotional
  tone (task 1139, this refinement) and answer-first-format. When answer-first-format (or any other
  CiteWP-gap LLM signal) gets its own task, point it at this same file - don't re-litigate the
  JSON-verdict-with-non-throwing-failure-path design.
- Pair with [[seo-god-token-gate-background-sync-ai-call]] for the cost side: `FactCheckService.cs`
  (the caller of `FactAccuracyJudge`) is also the reference for the manual token-gate shape
  (`TokenCostService.GetCost` + `ITokenBalanceService.HasSufficientBalanceAsync`/`DeductTokensAsync`,
  keyed off the website owner's user id rather than `HttpContext`) - the two files together are a
  complete "new LLM classifier signal, correctly metered" reference pair.

## Connections to Existing Knowledge
- [[seo-god-citewp-competitive-analysis-cite-score-790]] - names the two future signals this
  pattern applies to.
- [[seo-god-token-gate-background-sync-ai-call]] - the cost-metering half of the same pair.

## Actionable Takeaways
- Before drafting Technical notes for any future "add an LLM classifier signal" SEO God task, grep
  for `FactAccuracyJudge` / `IFactAccuracyJudge` first - it is very likely still the best reference,
  not a one-off worth re-discovering each time.
