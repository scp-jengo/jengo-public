---
id: iconfiguration-null-coalescing-empty-string-checked-in-default-defeats-fallback
tags: [dotnet, configuration, review-check, aspnetcore]
domain: backend
---
# `config["X"] ?? "default"` silently never fires when the checked-in appsettings.json ships `"X": ""`

**Pattern:** A C# `IConfiguration` indexer (`config["Llm:Model"]`) returns an **empty string**, not
`null`, whenever the JSON key exists with an empty string value — `??` only substitutes on `null`,
so a checked-in `"Model": ""` default silently defeats an intended `?? "gpt-4o"`-style fallback,
with no exception, no log line, just a downstream 400 from whatever API the empty value gets sent to.
**Context:** JengoWork task 411 (board 8, coachingplatform repo), PR #9 commit `e5300f1c7`
**Date:** 2026-08-16

## The bug

```csharp
// LlmService.cs Prep()
return (factory.CreateClient("llm"), apiKey, provider, config["Llm:Model"] ?? "gpt-4o");
```

`appsettings.json` (checked in, the repo's own default template):
```json
"Llm": { "Provider": "openai", "ApiKey": "", "Model": "" }
```

With a real, working API key supplied via env var (`OPENAI_API_KEY`) but `Llm:Model` left at its
checked-in `""`, every `Vraag()` call sends `{"model": "", ...}` to OpenAI, which rejects it with
`{"error":{"message":"you must provide a model parameter", ...}}` (HTTP 400). The catch block in
`Vraag()` swallows this into a generic `null` return, which the caller then renders as a
user-facing "assistant not connected yet" fallback message — indistinguishable from a genuinely
missing API key. Nothing in the stack trace or the visible symptom points at `Model` being the
actual problem.

## Live reproduction (not just static reading)

1. Set a real, independently-verified-working `OPENAI_API_KEY`, leave `Llm:Model` unset →
   every chat/profile-generation call fails with the generic fallback message; server log (once
   patched to print the response body) shows `"you must provide a model parameter"`.
2. Same key, explicitly set `Llm__Model=gpt-4o` → identical code path succeeds immediately,
   real grounded LLM output.

This is the definitive way to isolate this class of bug: if a supposedly-defaulted config value
misbehaves, don't trust `??`/`?:` reasoning from reading the C# alone — the JSON's *actual* stored
value (empty string vs. absent key vs. null) changes what `IConfiguration`'s indexer returns, and
that distinction is invisible from the C# call site.

## Why this wasn't currently live-breaking

Production (this specific repo) already works, because the project's own `PLAN.md` deploy runbook
explicitly instructs the human deployer to fill in `Model` "navenant" (accordingly) alongside the
API key — a manual step outside the code, confirmed by live-curling the real production tenant
and getting a correctly grounded answer. So this is a **latent fragility**, not a shipped
regression: it only bites a *future* deploy/environment that fills in the key but forgets the
undocumented-in-JSON requirement to also set `Model`.

## Review-check to add

When a PR's own new code exercises a shared config-driven service for the first time (a new
endpoint calling an existing `LlmService`/similar helper), and that helper has a `config[...] ??
"<hardcoded default>"` pattern, check the actual checked-in default value for that key in
`appsettings.json` — if it's `""` rather than the key being *absent*, the fallback is dead code.
Fix: `string.IsNullOrWhiteSpace(config["Llm:Model"]) ? "gpt-4o" : config["Llm:Model"]`.

## Generalization

Any C#/.NET codebase using `IConfiguration` indexer + `??` for a default value is vulnerable to
this exact trap whenever the corresponding `appsettings.json`/`appsettings.{Env}.json` ships the
key with an empty-string placeholder (a common convention for "fill this in per-environment,
secrets don't belong in git") rather than omitting the key entirely. This is NOT specific to LLM
config — any string/URL/model-name config value defaulted this way has the same latent bug.

## Related

- [[jengo-config-appsettings-empty-string-placeholder-convention]] (if it exists — the broader
  convention of checked-in empty-string placeholders for secrets across Jengo-adjacent repos)
- Review protocol's existing NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS CHECK and
  FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS CHECK are sibling patterns (a default that looks safe on
  paper but isn't exercised by the config actually shipped) — this is a third variant, specific to
  the `IConfiguration` indexer's null-vs-empty-string semantics.

---
**Tags:** dotnet, configuration, iconfiguration, null-coalescing, review-check, coachingplatform
**Outcome:** Not blocking for task 411 (pre-existing shared code, production independently
verified live and unaffected); flagged as a one-line follow-up recommendation in the task's
ClickUp/JengoWork comment rather than a CHANGES REQUESTED verdict.
