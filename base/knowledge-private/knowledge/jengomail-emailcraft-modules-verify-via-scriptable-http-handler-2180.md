---
title: Verifying prompt-injection content + a policy-gate override in an agentic app via a scriptable HttpMessageHandler, with no real LLM key
source: JengoWork task 2180, 2026-09-09, JengoMail
type: pattern
date_integrated: 2026-09-09
tags: [headless-verification, llm-agent, prompt-injection, policy-gate, jengomail, dependency-injection]
relevance_to_jengo: adds a new entry to the "headless verify X without a browser/real
  credential" family already documented across many CLAUDE.md bullets — this one is
  specifically for "prove the exact text sent to an LLM provider, and a safety-gate
  override, with no real API key and no test project in the repo".
---

# Verify LLM system-context injection + a safety-gate override without a real API key

## Core Claims

1. JengoMail's `AgentService` calls a single concrete `LlmClient` class (no interface) that
   POSTs directly to `https://api.openai.com/v1/chat/completions` via a NAMED
   `IHttpClientFactory` client (`nameof(LlmClient)`). The repo has NO test project at all.
   To verify that a new prompt-injection feature (email-craft knowledge modules, one per
   intent) actually reaches the LLM's system context — and that a safety override
   (high-stakes mode forcing the Proposal-gate even under an `always_approve` policy)
   actually fires — a throwaway console harness was built that:
   - `<ProjectReference>`s the real `JengoMail.Api.csproj` (no test framework needed).
   - Builds a plain `ServiceCollection` mirroring `Program.cs`'s DI registrations for just
     the services `AgentService` actually needs (including transitive ones like
     `GoogleCalendarClient` that aren't obvious from `AgentService`'s own constructor —
     found via a `MissingMethodException`-style DI resolution error, not by reading every
     file up front).
   - Registers `services.AddHttpClient(nameof(LlmClient)).ConfigurePrimaryHttpMessageHandler(() => handler)`
     with a hand-written `HttpMessageHandler` subclass that captures the outgoing request
     body's `messages` array (real JSON, real shape) and returns a scripted, queued
     OpenAI-shaped response (plain text to end the tool loop, or a `tool_calls` array to
     drive a specific tool invocation like `send_mail`).
   - Points `JengoMailDb` at a throwaway SQLite file; `EnsureCreated()` builds the full
     schema from the current EF model with zero manual SQL, since the model already
     includes any newly-added columns.
2. This proves, with the REAL production code path (not a reimplementation), that the
   ACTUAL bytes sent to the LLM contain the expected module text — strictly stronger
   evidence than reading the C# source and reasoning "this should insert the right
   string". It also lets a policy-override safety gate be verified deterministically: seed
   a real `Policy` row with `Effect = "always_approve"`, run once WITHOUT the safety flag
   (control — proposal resolves immediately, i.e. becomes `executed`/`failed`, never
   `pending`) and once WITH it (the override should force `pending`, `DecidedBy == null`).
   The contrast between the two runs is the actual proof, not just checking the flagged
   run alone.
3. A DI resolution error (`Unable to resolve service for type 'X'`) during harness startup
   is itself useful signal for mapping a service's REAL transitive dependency graph one
   error at a time — faster than statically reading every constructor in the call chain
   for a class with several singleton dependencies.

## Architecture / Mechanism

```
ServiceCollection (harness, not the real Program.cs)
  ├─ AddHttpClient(nameof(LlmClient)) → fake HttpMessageHandler (captures body, returns
  │    scripted response — no real network call, no real API key needed)
  ├─ AddDbContext<JengoMailDb>(throwaway sqlite file) → EnsureCreated()
  ├─ real MailboxService / SmtpService / JengoWorkClient / CalendarService /
  │    GoogleCalendarClient / WebPushSender / PolicyService / EmailCraftService
  │    (all constructible with plain config; none of their real network/IO methods are
  │    exercised by the scenarios under test — IsConfigured gates keep them inert)
  └─ AddScoped<AgentService>() ← the real class under test, completely unmodified
```

Each scenario: clear the handler's response queue, enqueue the exact canned response(s)
for that turn, call `AgentService.StartOrContinueAsync(...)` for real, then assert against
(a) the captured request bodies (`handler.CapturedMessagesPerCall`), (b) the persisted
`AgentRun`/`Proposal` rows read back from the throwaway DB, and (c) — via one `Type.GetMethod`
reflection call — a `private static` UI-rendering method (`ChatController.RenderMessages`)
that isn't exposed any other way without standing up the whole ASP.NET Core host.

## Implications for Jengo

- This pattern generalizes to ANY jengo-agi-style single-provider-HTTP-client agent
  service with no test project: fake the named `HttpClient`, not the business-logic class.
  Works even when the LLM client is a concrete, non-virtual, non-interface class — no
  mocking framework needed, just `IHttpClientFactory`'s built-in named-client seam.
- For proving a persisted-audit-trail design (a small marker message persisted into a
  conversation log, while the FULL injected content stays ephemeral per-call like an
  existing sibling feature already does — e.g. JengoMail's style-profile injection),
  assert on BOTH layers separately: the ephemeral content via the captured HTTP payload,
  the marker via the persisted row read back from the DB. Conflating them into one check
  would have missed a bug where the marker persists correctly but the full content
  injection silently breaks (or vice versa).
- When mapping a class's DI graph for a throwaway harness, don't front-load reading every
  transitive constructor — register what's obviously needed, run, and let a
  `InvalidOperationException: Unable to resolve service for type 'X'` name the next
  registration to add. Faster in practice than static analysis for a 5+ service graph.

## Connections to Existing Knowledge

- `jengomail-dev-auth-bypass-sqlite-seed-verify.md` — the sibling technique for
  verify-gated CRUD endpoints on this same repo (dev-auth bypass + direct SQLite seed);
  this doc is for the agent-loop/LLM-payload class of verification instead.
- The many `headless-verify-*` entries in `jengo-system-private/CLAUDE.md` (isolated
  Kestrel harness, reflection harness, fake-vault-stub, etc.) — this is a new named
  member of that family specifically for "prove what was actually sent to an LLM
  provider, and a policy-gate override, with no real key."

## Actionable Takeaways

1. For any future JengoMail (or similar single-LLM-client) feature that injects content
   into the system prompt, verify via a scriptable `HttpMessageHandler` on the named
   client — never trust "the code should do X" without capturing the real payload.
2. For a safety-gate override (X should force behavior Y regardless of policy Z), always
   run a CONTROL scenario without the override active against the identical policy/state,
   not just the overridden scenario alone — the contrast is the actual proof.
3. Delete the throwaway harness project before finishing; it's a project-reference-only
   scratch tool and should never enter the PR diff.
