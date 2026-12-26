---
title: Two incompatible OpenAI tool-calling shapes in the same codebase — adding an info-only tool to a single-shot "voorstel" flow
source: task 921 (coachingplatform, board 8, PR #28)
type: pattern
date_integrated: 2026-08-30
tags: [coachingplatform, openai-tool-calling, llm-agent-design, ai-capability-awareness]
relevance_to_jengo: reusable across every project where Jengo adds a new tool to an existing multi-tool LLM chat surface — the two shapes below look identical at the schema level but need opposite handling.
---

# Two incompatible OpenAI tool-calling shapes, one codebase

## Core Claims
1. `backend/Coach.Api/Services/LlmService.cs` (coachingplatform) contains TWO structurally different tool-calling implementations against the same OpenAI Chat Completions API, and they are not interchangeable.
2. `DeelnemerTools` + `ChatMetTools`/`ChatMetToolsStream` is a real agentic loop: tool call → execute → feed result back → let the model produce final text (up to 5 rounds). Adding a new info-returning tool here is trivial — one `case` in the executor switch.
3. `CoachTools` + `CoachChatOpenAi` (the content-editor chat) is NOT a loop — it makes ONE completion call, and if the model calls a tool, the code converts `tool_calls[0]` directly into a `CoachVoorstelResultaat` ("proposal") object for the coach to approve/reject in the UI. It never sends the tool's result back to the model.
4. Adding an *info* tool (e.g. `get_app_help`, no coach approval needed, just "answer the question") to the single-shot flow breaks if you follow the schema-only pattern (like the deelnemer flow) — the info would get wrapped as a "voorstel" the coach has to click, which is wrong for the wrong reason (approval theater on a read-only question), or produce a `voorstel` object with no matching `switch` case, which produces the default `null` fallback text.

## Key Concepts
- **Looping tool flow**: model may call a tool, execution happens server-side, result is appended as a `{"role":"tool", "tool_call_id":..., "content":...}` message, and a SECOND (or Nth) completion call lets the model produce the actual reply citing the tool result.
- **Single-shot proposal flow**: the FIRST tool call IS the answer (it *is* the action, gated on human approval) — there is deliberately no loop, because sending the proposal straight to the model for a "final answer" would defeat the approval UX.

## Architecture / Mechanism
Fix applied (task 921, PR #28): in `CoachChatOpenAi`, special-case `naam == "get_app_help"` BEFORE the `voorstel = naam switch {...}` block. On that one tool name, build the `assistant` message (with the exact `tool_calls` array the API returned) + a synthetic `{"role":"tool", ...}` result message, and fire ONE additional completion call using those messages — a bounded, single extra round-trip scoped to only that tool name. Every other tool name (`update_script`, `update_titel`, ...) falls through to the existing `voorstel` switch untouched, so the approval UX for real content edits is unaffected.

```csharp
if (naam == "get_app_help")
{
    var callId = tc[0].GetProperty("id").GetString();
    var vervolgLijst = new List<object>(lijst)
    {
        new { role = "assistant", content = (string?)null, tool_calls = new[] { new { id = callId, type = "function", function = new { name = "get_app_help", arguments = ... } } } },
        new { role = "tool", tool_call_id = callId, content = appHulpTekst },
    };
    // ... one more HTTP call, return CoachChatResultaat with real text, voorstel: null
}
```

`appHulpTekst` is precomputed by the CALLER (an `AppHelpService`, scoped DI, depends on `CoachDbContext`/`TenantContext`) and passed as a plain string parameter into the (singleton) `LlmService` — a singleton can't constructor-inject a scoped service, so the tool "execution" for coach info tools has to happen before the LLM call, not inside a callback like the deelnemer flow's `Func<string, JsonElement?, Task<string>> voerToolUit`.

## Implications for Jengo
- Before adding a new tool to ANY existing multi-tool LLM chat surface, first classify the existing flow: does it loop (feed tool results back for a final model-authored reply), or is it single-shot (the tool call itself is consumed structurally, e.g. converted into a UI action/proposal)? Grep for how the FIRST implementation's tool result is used — fed back into another API call, or read directly by application code.
- An info-only tool (answers a question, no side effect, no approval needed) belongs in a looping flow by default. If the only available surface is single-shot/proposal-style, don't force it through the proposal path — add a narrowly-scoped bounded extra round-trip instead, gated by tool name, leaving the existing proposal tools' single-shot behavior completely untouched.
- When the tool's answer content depends on scoped services (DB, tenant context) but the chat method lives on a `Singleton`-registered service, precompute the tool result in the caller (the Minimal API endpoint, which has full scoped DI) and pass it in as a plain parameter — don't try to inject scoped services into the singleton.

## Connections to Existing Knowledge
- Same session also produced `AppHelpService`: a single service that computes real, live feature flags (content library present, ElevenLabs voice configured) and builds BOTH the short "capability line" prompt-prefix AND the full tool-returned manual from the same flag values — worth reusing as the template for any future "AI assistant must never deny/promise app features" task (the ARI/a client-chat production reference cited in task 921's own description follows the same shape).
- Verification technique used: added a temporary unauthenticated `GET /api/debug/apphelp?rol=X` endpoint, started the real dev server against the real seeded tenant DB, curled it to prove the flag-conditional text actually reflects live DB/config state, then deleted the endpoint before the final commit. Cheaper than seeding a throwaway DB when a realistic, already-seeded dev tenant already exists — but remember to `git checkout --` any `*.db-wal`/`*.db-shm` sidecar files the dev server touches just by running, and delete any tenant directories a debug call accidentally auto-provisions, before staging the real diff.

## Actionable Takeaways
- Grep-classify tool flow shape (loop vs single-shot) before writing a new tool's execution code, not after.
- A scoped-DI-dependent tool result for a singleton LLM service = precompute in the caller, pass as a parameter.
- Debug-endpoint-then-delete is a valid, low-effort live-verification technique when a realistic seeded dev environment already exists and no test project does.
