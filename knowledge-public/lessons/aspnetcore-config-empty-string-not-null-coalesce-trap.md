---
title: ASP.NET Core IConfiguration returns "" not null for an empty appsettings value, so ?? does not catch it
type: pattern
tags: [aspnetcore, csharp, configuration, null-coalescing]
---

# Config empty-string versus null-coalescing

## Core claims

1. `IConfiguration["Some:Key"]` for a JSON key present with value `""` returns the empty string, not null. `config["Llm:Model"] ?? "default-model"` therefore evaluates to `""` whenever appsettings ships the key as `""` (common, to avoid committing a real default).
2. Passing an empty model name to an LLM API returns HTTP 400 ("you must provide a model parameter"). If the code calls `EnsureSuccessStatusCode()` and a generic catch returns null, and the caller treats any null as "assistant not configured", then a correctly keyed integration and a genuinely unconfigured one look identical from outside.
3. Fix: `string.IsNullOrWhiteSpace(value) ? fallback : value`, not `?? fallback`.

## Takeaways

- When a live verification of an external API reports "not configured" although a real key was supplied, grep for `config\[.*\]\s*\?\?` in the service before reaching for heavier diagnostics.
- Two structurally different failures reported through one fallback message is a debugging trap in its own right. Log the response body or distinguish the failure causes.
- If a small, safe fix directly unblocks a required verification, ship it in the same PR but name it as a separate fix in the commit message.
