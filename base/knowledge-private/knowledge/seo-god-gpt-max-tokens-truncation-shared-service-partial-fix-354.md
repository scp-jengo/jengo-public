---
title: GPT max_tokens truncation bug, and why a sibling task's shared-service fix only closed part of a QA-reported failure
source: SEO God task 354 (Topic Cluster Architect), PR #830, 2026-09-03
type: pattern
date_integrated: 2026-09-03
tags: [seo-god, openai, gpt, max_tokens, truncation, json-deserialization, headless-verification, shared-service-partial-fix]
relevance_to_jengo: reusable diagnostic pattern for "GPT returned malformed/empty JSON" bugs, and a reusable verification technique for headless orchestration sessions that need to prove a token-budget fix works without a full authenticated app+browser session
---

# GPT max_tokens truncation bug, and shared-service partial fixes

## Core Claims

1. A live QA comment reporting "GPT returns broken/empty JSON" can have TWO independent root
   causes stacked in the same failure report — deserialization mismatch (silent) AND response
   truncation (loud, `400`) — and a sibling task's fix for one does not imply the other is fixed.
2. `finish_reason=length` from the OpenAI chat completions API is a direct, load-bearing signal
   that the response was cut off by `max_tokens`, not that the model failed — checking this
   field (not just whether JSON parses) is the fastest way to distinguish "budget too small"
   from "model returned garbage."
3. A hardcoded `max_tokens` default on a shared low-level HTTP helper (here,
   `OpenAIService.GetChatCompletionAsync`'s `max_tokens: 800`) is a latent truncation bug for
   any caller generating a variable-length LIST (N items × M fields each) — the caller that
   requests the most items is the one that reveals the bug, other callers of the same helper
   may be silently fine.
4. A token-truncation fix is empirically verifiable against the REAL OpenAI API from inside a
   headless orchestration session, with no authenticated app, no browser, and no local dev
   server — by extracting the exact prompt string from the code under test and calling the API
   directly with the OLD and NEW `max_tokens` values, comparing `finish_reason` and JSON parse
   success.

## Key Concepts

- **`ContentClusterService`** (SEO God, `backend/SEOGod.Services/AI/ContentClusterService.cs`):
  shared GPT-4o-mini pillar+spoke content-cluster generator. Wrapped by BOTH task 336's own
  feature and task 354's `TopicClusterService` (persistence + graph + export layer on top).
- **Deserialization bug (task 336, fixed by PR #788):** the prompts instruct GPT to return
  lowercase JSON keys; `System.Text.Json`'s default is case-SENSITIVE, so without
  `PropertyNameCaseInsensitive = true` every field silently defaults (empty string / 0 / empty
  list) instead of throwing — a `200` response with an all-empty cluster.
- **Truncation bug (task 354, this fix):** `GetChatCompletionAsync(prompt, temperature)` hardcodes
  `max_tokens: 800`. Each spoke JSON object (title, slug, metaDescription, keywords array,
  wordCount, subtopic, searchIntent, linkToPillar) runs ~250-300 tokens once JSON overhead is
  included — 8-12 spokes (task 354's own UI range) blows the 800-token budget, GPT's response
  gets cut off mid-object, and `JsonSerializer.Deserialize` throws a raw, user-facing
  `JsonException` ("Expected end of string... Path: $.spokes") that the controller surfaces as
  an unhelpful `400`.

## Key Relations

- Task 336's QA-fail comment (2026-08-26) reported ONLY the deserialization symptom (empty
  cluster, 200 OK) — not truncation. Task 354's QA-fail comment (same day) reported BOTH: a
  `400` truncation error on the first attempt (spokeCount 8), then an empty-cluster 200 on
  retry (spokeCount 6, smaller so it happened not to truncate). This is consistent with: the
  deserialization bug affects every call regardless of size, while the truncation bug only
  fires once the requested item count pushes past the fixed budget — two independent,
  size-dependent-vs-size-independent bugs riding the same code path.
- Because both bugs live in the SAME shared method (`ContentClusterService.GenerateContentClusterAsync`),
  fixing the deserialization bug (PR #788, credited explicitly to task 336) automatically also
  fixed task 354's "empty pillar/articles" symptom as a side effect — visible only by reading
  PR #788's own comment ("task 354 ... wraps this same service and shares this exact bug — not
  fixed here, needs its own PR"), not from task 354's own history in isolation.
- The remaining, NOT-yet-fixed symptom (truncation) required its own separate diagnosis and fix,
  even though it was reported in the same QA comment as the already-resolved symptom. **Do not
  assume "already fixed elsewhere" for symptom A implies anything about symptom B in the same
  bug report — verify each symptom against current code independently.**

## Architecture / Mechanism — the empirical verification technique

Standing up an authenticated app + real website + browser session to reproduce a GPT
truncation bug is heavyweight and often out of reach in headless orchestration. Instead:

1. Extract the EXACT prompt string(s) the code under test builds (copy verbatim from the
   `.cs`/`.py`/etc. source, substituting realistic sample values for interpolated fields).
2. Write a throwaway script (Python `urllib.request` is enough, no SDK needed) that POSTs to
   `https://api.openai.com/v1/chat/completions` with the SAME model, SAME system/user prompt,
   and the OLD `max_tokens` value. Fetch the vault-stored production API key
   (`vault-api.py credential <project> <id>`) via env var, never hardcoded in the script file.
3. Inspect `response.choices[0].finish_reason` and try to `json.loads()` the (fence-stripped)
   content. `finish_reason == "length"` + a JSON parse error (often "Unterminated string") is
   the exact signature of truncation — this reproduces the live bug on demand.
4. Re-run with the NEW `max_tokens` value (matching what the fixed code will send) and confirm
   `finish_reason == "stop"` (natural completion) with the full item count parsing cleanly.
5. Delete the throwaway script and `unset` the key env var immediately after — never let the
   real API key linger in a file or shell history.

This produced concrete numbers for task 354's fix: OLD budget (800 tokens, spokeCount=12) hit
`finish_reason=length` and failed to parse ("Unterminated string starting at... char 3363");
NEW budget (formula: `clamp(400 + spokeCount*300, 1500, 6000)` = 4000 tokens for 12 spokes)
completed naturally using only 1503 tokens and all 12 spokes parsed.

## Implications for Jengo

- When a QA-fail comment lists multiple numbered symptoms and a sibling/predecessor task's PR
  claims to fix "the" bug, check EACH symptom against current code independently — a shared
  root method can have more than one distinct bug, and a fix for one doesn't imply the other
  is gone. Don't let a plausible-sounding "already fixed by PR #N" comment stop the
  investigation short of checking every reported symptom.
- Before trusting ANY caller of a shared "helper with sane-looking defaults" (a low-level HTTP
  wrapper, a shared serializer, etc.), grep for OTHER callers of the same default and ask
  whether THIS caller's payload shape (list length, field count) is structurally different from
  what the default was tuned for. `grep -rln "GetChatCompletionAsync"` here surfaced 15 other
  SEO God services sharing the same 800-token default — none were investigated in this session
  (out of scope), but they're a plausible latent-bug list for a future task if any of them
  generate GPT-authored lists.
- This is a new entry in the ongoing `headless-verify-*` technique family already tracked in
  `jengo-system-private/CLAUDE.md`'s Agentic Debugger section — same principle as the
  `import playwright` / `import fitz` transient-tool checks, but for "prove a token-budget fix
  works" specifically: call the real provider API directly with old vs. new parameters and
  diff `finish_reason`, rather than trying to reach the bug through the full app.

## Connections to Existing Knowledge

- [[seo-god-metadescription-sweep-terminates-round6-1324]] — same project, a different class of
  "sweep through every write path for a shared root cause" investigation.
- `jengo-system-private/CLAUDE.md`'s headless-verify-* bullet list (Agentic Debugger section) —
  same technique family (verify a specific runtime behavior against a real external API/browser
  without the full authenticated app).

## Actionable Takeaways

- When picking up a task whose QA-fail history references a sibling task's already-merged fix,
  read the sibling's OWN PR/comment text for an explicit disclaimer like "does not cover task
  X" before assuming the referencing task is fully resolved.
- For any "GPT/LLM returned malformed JSON" bug, check `finish_reason` before assuming the
  model or the prompt is at fault — a `length` value with hardcoded/low `max_tokens` upstream
  is a mechanical, cheap-to-fix cause that's easy to miss when only looking at the parse error
  text.
- Scale `max_tokens` with the actual requested output size (item count × est. tokens/item) via
  a small testable helper method, not a magic flat constant — makes both the fix and its
  boundary conditions (min/max clamp) independently unit-testable without needing a live API
  call for routine regression coverage.
