---
title: Verbose exception logging (ex.ToString() vs ex.Message) turns a single bug fix into a multi-bug sweep, and DI-constructor config bugs recur identically across sibling classes
source: task 475 (jengo-agi, "Empty ClickUp:ApiKey crashes the entire jengo-agi host at startup")
type: pattern
date_integrated: 2026-08-18
tags: [jengo-agi, csharp, dotnet, exception-handling, dependency-injection, fail-safe-config, verification]
relevance_to_jengo: jengo-agi is a repo Jengo edits constantly; this exact bug shape (empty-vs-missing config value crashing DI construction) is structurally likely to recur in any new *Monitor/*Scanner class that reads a shared config key the same copy-pasted way.
---

# Verbose exception logging multiplies bug discovery; sibling-class config bugs recur identically

## Core Claims

1. A `catch (Exception ex) { Console.WriteLine($"...: {ex.Message}") }` around a top-level host-startup try/catch hides WHICH component crashed — `ex.Message` alone for a `FormatException` thrown deep in `HttpHeaders.Add` gives zero indication of the call site. Switching to `ex.ToString()` (full type + message + stack trace) is a one-line, permanent, low-cost change that turns every future startup crash from "somewhere in DI construction" into "this exact constructor, this exact line".
2. That one change did more than aid diagnosis THIS time — it changed the SHAPE of the fix. The task as filed named exactly one crash site (`ClickUpMonitor`'s constructor). Fixing only that and re-running would have crashed again, at a DIFFERENT constructor, with the SAME unhelpful bare-message error the task complained about in the first place — because .NET's DI container constructs services in dependency order, and the exception always surfaces at whichever one is constructed FIRST. Only the stack trace from the `ex.ToString()` fix revealed the second crash site (`ClickUpFolderScanner`) — and grepping the whole repo for the same code shape (`config["ClickUp:ApiKey"]` combined with `.Add("Authorization", ...)`) found a THIRD (`OrchestrationService`), which a stack trace alone would never have surfaced (it would have been masked behind whichever of the first two crashed earlier in construction order).
3. A bug born from a copy-pasted pattern (three separate classes, presumably written by copying the same "get ClickUp key, add auth header" snippet) recurs byte-for-byte identically across all copies. Fixing the ONE class named in a bug report and treating the task as done is a common, easy way to leave 2 more live copies of the same bug in the codebase — they just haven't been hit yet, because whichever constructor DI happens to build first is the only one whose crash is ever visible.

## Key Concepts

- **Empty vs. missing config value:** `config["X"] ?? throw new Exception(...)` only guards against a truly MISSING key (returns `null`). An empty string (`""`) — a very common "not configured yet" default in checked-in `appsettings.json` — passes the null-coalescing check fine, then fails downstream in a way that has nothing to do with "missing", usually with a much less legible error (`FormatException: The format of value '' is invalid.` from `HttpHeaders.Add`, not `ArgumentException: header value required` or similar). The fix is `string.IsNullOrWhiteSpace(value)`, not `value == null`.
- **DI-construction-order masking:** In an ASP.NET Core host, `IHost.StartAsync()` constructs every singleton/hosted-service in the dependency graph before `app.RunAsync` ever starts listening. If constructor N throws, constructors N+1..end never run THIS process lifetime — so their own latent bugs stay invisible until N's bug is fixed and the process is re-run, at which point N+1's bug (if any) becomes the new single visible crash. A single test run proves at most one masked bug at a time; it does not prove the others don't exist.
- **Fail-safe config pattern (established in this repo by `JengoWorkMonitor`):** expose an `IsConfigured` bool (`!string.IsNullOrWhiteSpace(apiKey)`), only call `.Add()` the header when true, log a warning when false, and let every downstream call fail closed (401/400, caught by that method's own try/catch) instead of the constructor throwing. New DI-constructed services reading a shared optional secret should copy THIS pattern, not the older unguarded one still present elsewhere in the same file family.

## Architecture / Mechanism

1. Bug reported against ONE constructor (`ClickUpMonitor`).
2. Fix the named constructor + fix the DIAGNOSTIC (top-level catch: `ex.Message` → `ex.ToString()`).
3. Locally reproduce with the real checked-in empty config default (no env var override needed — that's literally what ships).
4. The now-verbose crash log reveals crash site #2, NOT the one named in the task.
5. Fix #2. Before re-testing, proactively `grep` the whole repo for the same code SHAPE (not just the same config key name) — the combination of "reads this config key" + "unconditionally `.Add()`s a header/uses the value" — to find any remaining un-triggered copies without needing N more expensive re-run-and-crash cycles.
6. Fix #3, found this way (`OrchestrationService`) with zero additional crash-and-observe cycles.
7. Re-run once more to confirm a CLEAN start (host listens, a previously-unreachable unrelated endpoint like `/api/backups` now returns 200) — this is the only way to be confident there isn't a #4 still masked behind #3.

## Implications for Jengo

- When a bug report names one crash site inside a `catch (Exception ex) { ...ex.Message... }` block, treat improving that log line to `ex.ToString()` as part of the fix itself (not just a debugging aid to revert afterward) — the fuller log is what makes it possible to discover whether the reported bug is an isolated instance or the first-visible instance of a repeated pattern.
- After fixing a bug that has an obvious "same shape, different class" signature (a copy-pasted snippet, a repeated config-read pattern), always grep the rest of the repo for the same shape before closing the task — don't rely on a single successful re-run as proof of completeness; DI-construction order can mask siblings.
- This generalizes past ClickUp/jengo-agi: any DI container (ASP.NET Core, but also generic `Microsoft.Extensions.DependencyInjection` hosts) has this exact masking property. Any constructor-time crash investigation in such a host should assume "there may be more than one" until a grep-based sweep says otherwise.

## Connections to Existing Knowledge

- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — its 2026-08-18 update (from the SAME originating task, 473, one session earlier) first documented that an empty `ClickUp:ApiKey` crashes the whole host, and even shows the identical temporary `ex.Message` → `{ex}` diagnostic swap — but that session explicitly REVERTED the diagnostic change before committing ("it's a debugging aid... not a real code improvement"). Task 475 was filed specifically because that revert meant the improved diagnosability didn't ship — this doc's fix makes the `ex.ToString()` change PERMANENT, and the multi-bug discovery in Core Claim #2 is the concrete proof of why it should be permanent, not temporary.

## Actionable Takeaways

- Prefer `ex.ToString()` over `ex.Message` in any top-level/last-resort exception log in a long-lived host process — the cost (slightly more verbose log line) is trivial next to the diagnostic value, and reverting it "to keep the log clean" throws away exactly the signal that finds masked sibling bugs.
- For any new class added to a `*Monitor`/`*Scanner`-family file that reads a shared optional secret (`ClickUp:ApiKey`, `GitHub:Token`, etc.) at DI-construction time: copy `JengoWorkMonitor`'s `IsConfigured` guard pattern, not an ad-hoc `?? throw` or unconditional `.Add()`.
- After any "fix constructor X's crash" task, grep the rest of the repo for the same code shape before declaring done — a copy-pasted bug is never proven singular by one clean re-run alone.
