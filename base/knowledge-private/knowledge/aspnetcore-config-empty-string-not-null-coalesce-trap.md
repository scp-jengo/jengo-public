---
title: ASP.NET Core IConfiguration returns "" not null for an empty appsettings value — ?? doesn't catch it
source: JengoWork task 457 (Coaching Platform, 2026-08-17)
type: discovery
date_integrated: 2026-08-17
tags: [aspnetcore, csharp, configuration, null-coalescing, llm-integration, coachingplatform]
relevance_to_jengo: recurring C# gotcha that silently breaks a live-verification pass and produces a misleading error message indistinguishable from a different failure mode
---

# ASP.NET Core config empty-string vs null-coalescing trap

## Core Claims
1. `IConfiguration["Some:Key"]` for a JSON key present with value `""` returns the empty string,
   NOT null. `config["Llm:Model"] ?? "gpt-4o"` therefore evaluates to `""`, not `"gpt-4o"`, whenever
   the appsettings.json ships (as most repos deliberately do, to avoid committing a real default)
   `"Model": ""`.
2. Passing `model = ""` to OpenAI's chat-completions endpoint returns HTTP 400 `"you must provide a
   model parameter"` — a perfectly clear error IF you can see the response body. Coach.Api's
   `LlmService.VraagOpenAi` called `resp.EnsureSuccessStatusCode()` and let the exception propagate
   to a generic `catch (Exception ex) { logger.LogError(ex, "LLM-fout"); return null; }`, and the
   caller treats *any* null return (missing API key OR failed call OR bad request) as the same
   "assistant not connected in this demo" fallback message. So a live, reachable, correctly-keyed
   LLM integration and a genuinely-unconfigured one are indistinguishable from the outside — the
   only way to tell them apart was adding a temporary `File.WriteAllText` dump of the OpenAI error
   body inside `VraagOpenAi` before `EnsureSuccessStatusCode()`.
3. The fix is `string.IsNullOrWhiteSpace(model) ? fallback : model`, not `?? fallback` — this
   applies to *any* optional string pulled from `IConfiguration` in this codebase style (appsettings
   ships `""` placeholders rather than omitting the key), not just `Llm:Model`.

## Key Concepts
- **Null-coalescing (`??`) only catches null.** JSON `""` deserializes to C# `""`, never `null`,
  through `IConfiguration`'s indexer.
- **Fallback-message aliasing** — two structurally different failures (no key vs. bad request)
  reported through the same string is a debugging trap independent of the root cause above; worth
  flagging generally, not just here.

## Implications for Jengo
- When a live-LLM (or any external API) verification step returns a "not configured" message even
  though a real key was just supplied, don't stop at "environment/config problem" — check whether
  the app's OWN fallback-default logic uses `??` against a config value that ships as `""` rather
  than being absent. `grep` for `config\[.*\] ??` in the target service is a fast, cheap first check
  before reaching for heavier diagnostics (temporary response-body logging, packet capture, etc.).
- When adding this class of fix during a verification pass (not the task's own diff), it's still
  fair game to fix and ship in the same PR/commit if it's small, safe, and directly unblocks the
  verification the task's own VERIFICATION GATE requires — document it explicitly as a separate,
  named fix in the commit message and ClickUp comment so a reviewer isn't confused about scope.

## Connections to Existing Knowledge
- Sibling case to `headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md`'s
  "test the real backend, not a mock" philosophy — the bug here was only reachable by insisting on
  a REAL live LLM call instead of accepting the mocked-`/profiel` shortcut a prior session's
  AGENT_PROGRESS entry had used.
- See [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]] — this fix rides the same
  shared PR #9 branch.

## Actionable Takeaways
- Any codebase using `config["X"] ?? default` for an appsettings-sourced fallback should use
  `IsNullOrWhiteSpace` instead if that appsettings.json ever ships the key as `""` rather than
  omitting it — grep pattern: `config\[.*\]\s*\?\?`.
- When a session inherits an abandoned mid-merge WIP (commit made, conflicts partially resolved in
  the working tree but not staged, no push) after confirming via the multi-snapshot liveness check
  that it's genuinely stale, finishing it is far cheaper than re-implementing: verify the already-
  resolved files have no leftover `<<<<<<<` markers, resolve only the generated-artifact conflicts
  (rebuild instead of hand-editing hashed bundle filenames), then re-verify the ENTIRE feature live
  end-to-end yourself rather than trusting the inherited AGENT_PROGRESS.md claim at face value —
  that re-verification is exactly what surfaced this bug.
