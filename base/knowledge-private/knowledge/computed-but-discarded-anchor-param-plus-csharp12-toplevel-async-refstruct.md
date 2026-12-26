---
title: Computed-but-discarded anchor param, and C# 12 top-level-statement async/ref-struct restriction
source: whatsappbridge task 869ecy6kp, 2026-08-03
type: pattern
date_integrated: 2026-08-03
tags: [debugging-pattern, csharp, dotnet, protobuf, whatsappbridge]
relevance_to_jengo: two reusable patterns hit while fixing the WhatsApp on-demand history "backfill" bug — a diagnostic shape worth recognizing quickly in future code reviews, and a C# 12 language-level gotcha specific to top-level-statement Program.cs files that use ref structs (common in this repo's hand-rolled protobuf/binary decoders).
---

# Computed-but-discarded anchor param, and C# 12 top-level-statement async/ref-struct restriction

## Core Claims

1. A recurring, easy-to-miss bug shape: a function computes exactly the right value (correct
   variable names, correct comments explaining *why* it's needed) and then calls the next layer
   down WITHOUT actually passing that value — the computation is real but wired to nothing. Grep
   for the call site immediately after seeing a suspiciously well-commented local variable that
   never reappears in the function's own return/call expression.
2. In C# 12 (not yet C# 13), a top-level-statements `Program.cs` that contains ANY `await` later
   in the file compiles its ENTIRE body as one implicit async `Main` method — including code far
   above the `await`, with no `await` anywhere near it. `ref struct` locals (Span<T>-like types,
   or a hand-rolled protobuf reader built as a `ref struct`) are illegal anywhere in that async
   method body, not just across the actual await boundary. The fix is a `static` local function:
   local functions get their own separate (non-async) method in IL, so `ref struct` locals inside
   them are fine even when called from the async top-level body.

## Key Concepts

- **Anchor param**: in WhatsApp's on-demand history sync protocol (`peerDataOperationRequestMessage`
  → `historySyncOnDemandRequest`), the phone needs `oldestMsgId`/`oldestMsgFromMe`/
  `oldestMsgTimestampMs` to know "give me messages older than this one." Omit it and the phone
  just answers as if this were a fresh sync of the newest N messages — silently wrong, not an
  error, so it manifests as "returned success but delivered nothing new."
- **Top-level statements**: C#'s implicit-`Main` file style. The compiler infers `async Task Main`
  the moment ANY top-level `await` exists anywhere in the file, and that inference applies to the
  WHOLE file, not a per-statement/per-block scope.

## Architecture / Mechanism

The call chain in whatsappbridge for a backfill request was:
`WhatsAppApiController.RequestHistory` → `WhatsAppBridgeService.RequestOnDemandHistoryAsync`
(computed `oldestMsgId`/`oldestFromMe`/`oldestTimestamp` from the in-memory message store) →
`WhatsAppClient.RequestOnDemandHistorySyncAsync(jid, count, ct)` — note: no anchor params existed
on this method's signature at all — → `NoiseProcessor.RequestOnDemandHistorySyncAsync` →
`SendPeerDataOperationRequestAsync` → builds `PeerDataOperationRequestMessage` proto, which only
set `RequestType`/`ChatJid`/`OnDemandMsgCount`. The proto class itself already HAD
`OldestMsgId`/`OldestMsgFromMe` properties with correct field-number comments — they were simply
never assigned. Even the retry-resend path (`_lastPdoRequest` tuple, correctly typed with anchor
fields) hardcoded `(targetChatJid, null, false, 0, count)` on every save. Every layer of the chain
"knew" about the anchor in its types/comments; none of them actually carried the value through.

For the C# 12 issue: `DawaTest/Program.cs` is a top-level-statements file that eventually does
`await app.RunAsync()` near the bottom (it's a combined self-test harness + local WhatsApp-pairing
demo web server). Adding a self-test block using `Dawa.Proto.ProtoReader` (a `ref struct`) as a
plain local variable, ABOVE that `await`, with no `await` anywhere near the new code, still failed
with `CS9202: Feature 'ref and unsafe in async and iterator methods' is not available in C# 12.0.`
Wrapping the exact same code in `static void RunPdoAnchorSelfTest() { ... }` and calling it as a
plain statement fixed it immediately — no other change needed.

## Implications for Jengo

- When reviewing/fixing a "silently does nothing" bug in a request/response protocol wrapper
  (paging, cursors, backfill, sync tokens), specifically grep for the parameter that SHOULD carry
  the pagination/anchor state and verify it's actually threaded to the wire-level encode call, not
  just computed and dropped. This shape recurs anywhere a service layer does the "smart" lookup
  (DB query, cache lookup) and hands off to a thinner client wrapper.
- When adding test/verification code to an existing top-level-statements `Program.cs` in a C# 12
  project (`<LangVersion>` unset or explicitly 12, `net8.0` and similar), and the new code uses any
  `ref struct` (custom Span-wrapping decoders are common in hand-rolled binary-protocol code), wrap
  it in a `static` local function rather than leaving it as bare top-level statements — cheaper
  than adding `<LangVersion>13</LangVersion>` project-wide just to unblock one test block, and
  avoids any risk of that language-version bump affecting other files/behavior in the same project.

## Connections to Existing Knowledge

- Same repo, same task-ID family as prior whatsappbridge Signal/Noise protocol fixes (e.g. the
  MAC verification and stale-identity session-drop fixes referenced in this repo's own
  `AGENT_PROGRESS.md`) — another instance of "the protocol detail was right there in a comment,
  just not wired to the code that runs."

## Actionable Takeaways

- Add "trace every computed variable to its actual use, not just its declaration" as a fast
  pre-check when a bug report says an endpoint "returns success but does nothing."
- Default to `static` local functions for new self-test/verification blocks added to existing
  top-level-statement files that use `ref struct` types, regardless of whether an `await` is
  visibly nearby — the async-Main inference is file-wide, not proximity-based.
