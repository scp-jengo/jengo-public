---
title: GPT JSON response deserialization silently returns empty/default DTOs without PropertyNameCaseInsensitive
source: task 336 (SEO God, ContentClusterService), 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [dotnet, system.text.json, openai, gpt, deserialization, silent-failure, code-review-gap]
relevance_to_jengo: SEO God has 15+ services (now including ContentClusterService) that prompt
  GPT-4o/GPT-4o-mini for structured JSON and deserialize the response into C# DTOs. This is a
  recurring class of bug worth recognizing on sight in review, not just fixing reactively.
---

# GPT JSON response deserialization silently returns empty/default DTOs without PropertyNameCaseInsensitive

## Core Claims

1. `System.Text.Json`'s `JsonSerializer.Deserialize<T>(json)` is case-SENSITIVE by default. A
   prompt that instructs GPT to return `{"title": "...", "wordCount": 3000}` (lowercase-camelCase,
   because that's what every JSON style guide and every GPT training example uses) will NOT
   populate a C# DTO with PascalCase properties (`Title`, `WordCount`) unless
   `PropertyNameCaseInsensitive = true` is passed explicitly.
2. The failure is silent, not loud: no exception, no null result if the outer object type
   matches — every unmatched property just keeps its C# default (`""`, `0`, `new()`). A caller
   that only null-checks the top-level object (`if (data == null) throw ...`) sees a "successful"
   deserialization of an object where every field is empty/zero.
3. If the JSON shape is a wrapper object whose OWN key also doesn't case-match a property
   (e.g. `{"spokes": [...]}` deserializing into `class SpokesData { List<X> Spokes }`), the
   nested list comes back **empty**, not populated with default-valued items — the mismatch
   fails one level higher than a leaf-field mismatch, producing a different-shaped bug (empty
   collection vs. populated-with-defaults collection). Both are silent.
4. This exact codebase (SEO God) already has the correct fix applied in 14+ other files
   (`ContentEnhancementService`, `AiVisibilityService`, `WordPressService`,
   `FactCheckService`, etc.) — `new JsonSerializerOptions { PropertyNameCaseInsensitive = true }`
   passed inline to the `Deserialize` call is the established codebase convention. A new
   AI-response-parsing service can still ship without it, because there's no compiler warning,
   no analyzer rule, and no test forcing the author to hit this case — it only surfaces when a
   human runs the live feature and notices the output looks empty.

## Key Relations

- GPT prompt JSON key casing (lowercase-camelCase, prompt-author's natural style) →
  case-sensitive `Deserialize<T>` into PascalCase DTO → silent all-default result → API returns
  200 OK with an empty/hollow payload → looks like "the AI didn't generate anything" or "the
  feature is broken" to a human tester, not like a deserialization bug.
- Established codebase convention (`PropertyNameCaseInsensitive = true`) existing elsewhere does
  NOT prevent a new file from omitting it — there's no lint/analyzer enforcing this convention,
  so it's a pure "did the author know to grep for the pattern" gap.

## Implications for Jengo

- **When reviewing or implementing any new service that deserializes an LLM's JSON response**
  (SEO God, any `SEOGod.Services/AI/*.cs` file, or the equivalent in any other project), grep the
  file for `JsonSerializer.Deserialize` and confirm every call passes
  `PropertyNameCaseInsensitive = true` (or an equivalent shared static `JsonSerializerOptions`) —
  do this proactively during implementation/review, not only after a live bug report.
- **A "generation returns 200 but empty content" bug report should immediately raise this
  hypothesis** before any other diagnosis (bad prompt, quota/rate-limit silently swallowed,
  wrong model) — it is cheap to check (grep the two lines) and has now been the confirmed root
  cause at least once in this exact codebase.
- **Grep-for-precedent before writing new AI-response-parsing code**: `grep -r
  PropertyNameCaseInsensitive backend/SEOGod.Services` surfaces the established pattern in
  seconds; do this BEFORE writing a first Deserialize call in a new service, not after a bug
  report forces a retrofit.

## Connections to Existing Knowledge

- Same repo, same underlying idea as `ef-inmemory-does-not-enforce-required-columns-plus-null-default-revert-antipattern.md`
  — a silent, no-exception failure mode that only ever surfaces in a live/integration check, never
  in a compile or unit-test pass that doesn't specifically assert on populated field VALUES (not
  just non-null top-level objects).
- Related to the general "verification gate" principle in `CLAUDE.md` (jengo-system-private):
  a build succeeding and a top-level null-check passing are not proof of correctness for this
  class of bug — only a test asserting actual field values catches it, which is why the fix PR's
  regression tests deserialize real GPT-shaped sample JSON and assert on field VALUES, not just
  object identity/non-null.

## Actionable Takeaways

- Standardize a single shared `static readonly JsonSerializerOptions` (case-insensitive) at a
  higher shared layer (e.g. a base class or a `SEOGod.Services.AI` static helper) instead of
  re-declaring `new JsonSerializerOptions { PropertyNameCaseInsensitive = true }` inline in 15+
  files — reduces the chance a 16th new file forgets it. (Not done in the task 336 fix itself,
  to keep the fix minimal and consistent with the existing inline-pattern convention already used
  15 times over — but worth raising as a follow-up cleanup task if this class of bug recurs again.)
- When writing a unit test for any GPT-response-parsing DTO, always include one test that
  deserializes JSON shaped EXACTLY like the embedded prompt's own example/schema block (copy it
  verbatim, don't hand-roll a differently-cased sample) and asserts on real field values — this
  is the only test shape that would have caught this bug before it shipped.
