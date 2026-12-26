---
title: JengoMail mailbox-processor (1733) - enforcing a hard proposal cap on an LLM tool loop by emptying the tools array, not by trusting the prompt
source: Task 1733 (JengoWork board 37, JengoMail)
type: pattern
date_integrated: 2026-09-09
tags: [jengomail, agentservice, tool-loop, hard-cap, testing, llmclient, virtual-method]
relevance_to_jengo: reusable pattern for any AgentService-style tool-calling loop (in this
  repo or others) that needs a code-enforced upper bound on how many write-actions a single
  run may take, when the loop's own iteration cap (MaxToolIterations) only bounds round-trips,
  not proposal/action count
---

# Code-enforced proposal cap on an LLM tool loop: reject the write, then starve the model of tools

## Core Claims

1. `[[jengomail-agentrun-proposal-architecture-maturity-1733]]` (refinement-time finding on
   this same task) correctly identified that `AgentService.MaxToolIterations = 15`
   (`AgentService.cs`) bounds LLM round-trips, not proposal count, and that prompt wording
   alone ("propose at most 8 actions") is not a real limit for a tool-calling loop - a model
   can, and in adversarial/edge cases will, ignore or miscount instructions.
2. The implemented fix lives entirely in `AgentService.RunLoopAsync`, not in the prompt:
   - Before executing any write-tool call (`ProposalActionTypes.All.Contains(name)`), query
     `db.Proposals.CountAsync(p => p.AgentRunId == run.Id)` live against the database. If the
     count already meets `run.MaxProposals`, return a `{"status":"cap_reached"}` tool result
     instead of executing - this rejects the (cap+1)th, (cap+2)th, ... attempt even if the
     model requested several write tools in a single burst (`tool_calls` batch) after the cap
     was already hit earlier in that same batch.
   - After each iteration's tool-call batch finishes, re-check the same count; if it has
     reached the cap, set a `capReached` flag.
   - On the NEXT loop iteration, if `capReached`, call `LlmClient.CompleteAsync` with an
     **empty `JsonArray` for `tools`** instead of the real tool list. OpenAI's function-calling
     API cannot return `tool_calls` when no tools were offered, so the model is *structurally*
     forced into a text-only response - this is what actually stops the loop (the `if
     (toolCalls == null || toolCalls.Count == 0) break;` at the top of the loop fires
     naturally), not a hope that the model "obeys" a stop instruction.
   - This is why the cap is described as code-enforced: it does not depend on the model
     reading the prompt correctly, honoring a count, or even being well-behaved - a hostile or
     confused model gets the exact same hard stop as a cooperative one.
3. `Proposal` count (not `Proposal` *execution* count) is what's capped: a `Proposal` counts
   toward the cap the instant it's created (`db.Proposals.Add(proposal)`), regardless of
   whether the write resolves as `pending`, `always_approve`→`executed`, or
   `always_deny`→`denied`. This matches the ticket's own framing ("Run proposes 5-8 actions")
   - it's a cap on how many *decisions get put in front of the pipeline*, not on how many end
     up executed.
4. To unit-test this without a real OpenAI call, `LlmClient.CompleteAsync` was made `virtual`
   (previously a concrete, non-virtual method) - the single smallest change that lets a test
   subclass override it with a scripted response queue. The rest of `LlmClient`'s surface
   (constructor, `EmbedAsync`) was left untouched; no interface extraction, no DI abstraction
   layer added, since this repo's whole `Services/` folder is concrete classes wired via
   `AddSingleton<T>()`/`AddScoped<T>()` with no interfaces anywhere - matching that existing
   convention was cheaper and less invasive than introducing the first interface in the
   project.
5. A real integration-style test can still avoid needing a live IMAP server: `create_jengowork_task`
   is the one write-tool whose `HandleWriteToolAsync` path never touches `MailboxService`
   (`ResolveItemsAsync` only fires for the message-uid action types: move/delete/mark) and,
   with no `Policy` rows seeded, resolves to `always_ask` (pending, no execution) - so a fake
   LLM script that spams `create_jengowork_task` calls exercises the real `RunLoopAsync` cap
   logic against a real SQLite-in-memory `JengoMailDb`, with zero network calls anywhere in
   the dependency graph (`MailboxService`/`JengoWorkClient`/`WebPushSender`/`CalendarService`
   are all still constructed for real DI wiring, just never actually invoked in this path).

## Key Relations

- Builds directly on `[[jengomail-agentrun-proposal-architecture-maturity-1733]]` (predicted
  this exact gap during refinement) and connects to
  `[[jengomail-scheduled-agent-run-maxtooliterations-silent-truncation-1463]]` (documents the
  sibling risk that `MaxToolIterations` itself can silently truncate a large unattended run
  with no distinct status - the mailbox-processor's fixed goal prompt sidesteps this in
  practice by instructing the model to use one batched `search_messages` call instead of
  reading every message individually, keeping typical iteration count to ~2-3, but the
  underlying 15-iteration ceiling is unchanged and still applies to any other AgentService
  consumer).

## Implications for Jengo

Any future AgentService-style (or similarly-shaped) tool-calling loop in ANY repo that needs
a hard ceiling on how many write-actions/side-effects a single run may cause should use this
two-part pattern rather than prompt wording alone: (1) reject over-cap writes at the point of
execution using a live DB count, not a running in-memory counter that could drift from what
was actually persisted; (2) once the cap is hit, remove the model's ability to call tools at
all on its next turn (empty tools array) rather than just telling it to stop - this converts
"the model should stop" into "the model structurally cannot continue", which is the actual
bar for something to be called code-enforced rather than prompt-enforced.

## Actionable Takeaways

- When a ticket says "cap enforced in code, not prompt wording", the empty-tools-array trick
  on the next LLM turn is a cheap, general way to satisfy that literally, for any
  OpenAI-function-calling-shaped tool loop.
- When adding the first test project to a concrete-classes-no-interfaces repo, prefer making
  the one method you need to fake `virtual` over introducing an interface layer - it's a
  smaller diff and matches the existing convention.
- `create_jengowork_task` (or any write-action whose executor never touches the
  IMAP-dependent service) is the cheapest write-tool to script in a fake-LLM test when you
  need to exercise proposal-creation logic without a real mailbox.
