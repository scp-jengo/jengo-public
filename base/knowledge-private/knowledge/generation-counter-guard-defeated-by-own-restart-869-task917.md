---
title: A staleness/generation-counter guard silently discards its own "send" result when the same restart it triggers bumps the counter before the async network call resolves
source: task 917 (PR #22, coachingplatform/Coach OS), review session, 2026-08-29
type: discovery
date_integrated: 2026-08-29
tags: [code-review, race-condition, generation-counter, async-js, react-hooks, code-review-checklist]
relevance_to_jengo: a reusable, verifiable-by-construction control-flow bug shape for any code review touching a "discard stale async results" guard paired with a self-triggered restart of the same generation source
---

# Generation-counter guard defeated by its own restart (task 917 / PR #22)

## Core Claims

1. A common, correct pattern for discarding stale async results is a monotonically-increasing
   "generation" counter: capture the current value when a new operation starts, compare it against
   the live counter when the async result comes back, and discard if they no longer match (a newer
   operation superseded this one).
2. This pattern silently breaks when the exact same code path that COMPLETES one generation also
   IMMEDIATELY STARTS the next generation, if starting the next generation bumps the counter
   *synchronously* while the async result being guarded is still in flight. Since starting a new
   async operation (via an `async function`) executes every synchronous statement in its body up to
   the first `await` immediately — before returning control — a counter bump placed before that
   first `await` always outraces a real network round-trip, which takes at least one full
   macro/microtask tick and typically 10s-100s of ms in real conditions.
3. The result: the guard's own completion branch (the "success" logic gated behind
   `generatie === generatieRef.current`) becomes permanently unreachable in exactly the scenario
   the whole feature exists for — a continuous/looping mode where every completion is immediately
   followed by a restart.

## Key Concepts

- **Two different guard purposes conflated under one counter.** The codebase used ONE
  `generatieRef` for two distinct jobs: (a) discard a stale *live-fill* update mid-recording (a
  new job legitimately should win over an old one — correct use), and (b) discard a stale
  *one-shot completion* result (send/queue an utterance — WRONG use, since a completion event is
  not "superseded" by the next recording starting, it's the direct cause of that next recording
  starting).
- **Synchronous-prefix-of-an-async-function trap.** `async function f() { const x = ++counter; await
  networkCall(); ... }` — calling `f()` runs `++counter` synchronously, on the SAME tick as the
  caller, regardless of whether `f()`'s returned promise is awaited. A caller that does
  `somethingElseAsync(); f();` (fire-and-forget on both) gets `f`'s synchronous prefix executed
  before `somethingElseAsync`'s eventual `.then()` callback fires, every single time — this isn't a
  race with a 50/50 outcome, it's a guaranteed ordering baked into JS's single-threaded event loop
  semantics.

## Architecture / Mechanism

In `frontend/src/lib/spraakinvoer.ts` (coachingplatform, a React hook for voice input with
Whisper transcription):

```
recorder.onstop = () => {
  opruimenOpname();
  herTranscribeerEnVerzend(generatie);        // fire-and-forget async network call
  if (continuRef.current && !gestoptDoorGebruikerRef.current) startRef.current();  // restarts recording
};
```

`herTranscribeerEnVerzend(generatie)` kicks off `transcribeer(blob).then(({tekst}) => { if
(generatie !== generatieRef.current || !tekst) return; ... })` — NOT awaited, returns immediately.

`startRef.current()` is `start()`, an `async` function whose FIRST synchronous statement is `const
mijnGeneratie = ++generatieRef.current;` — this runs before the function's first `await
navigator.mediaDevices.getUserMedia(...)`.

Sequence on every silence-triggered auto-send with continuous mode on (which is always true
whenever the silence-detector can fire at all, since the WebAudio analyser is only wired up when
auto-send is enabled):
1. `herTranscribeerEnVerzend(generatie)` fires the network request, returns immediately (unresolved
   promise).
2. `start()` is called, and its `++generatieRef.current` runs SYNCHRONOUSLY in the same tick,
   before the network request above can possibly have resolved.
3. When the network request's `.then()` callback finally runs (milliseconds to seconds later),
   `generatieRef.current` has already moved past `generatie` — the guard fires, the branch that
   would send-or-queue the transcribed text is skipped, and the result is silently dropped with no
   error, no log, no test failure.

## Verification Method (no browser or React needed)

This is a pure JS execution-order question, independent of React/DOM — reproducible with a ~50-line
standalone Node script that mirrors just the three functions' control flow (a fake `setTimeout`
network delay standing in for the real fetch, a real `async function` for the restart). Running it
prints the exact same discard outcome the real code produces. This is cheaper and more certain than
instrumenting the real hook with jsdom + mocked `MediaRecorder`/`getUserMedia`/`AudioContext` — the
bug lives entirely in call-ordering semantics, not in any browser API behavior.

## Implications for Jengo

- When reviewing any "discard stale async result via counter/generation/token" pattern, explicitly
  check whether the code path that RESOLVES one generation can also, in the same synchronous tick,
  START the next generation before the resolve's own async work completes. If yes, the guard on the
  resolving side needs its own dedicated flag/promise-chain, not a shared "current generation"
  comparison — or the resolving branch must run (or its needed side effect must be captured) BEFORE
  the restart is triggered, not after.
- Cheap, definitive verification for this exact bug shape: extract just the ordering-relevant
  functions into an isolated Node script rather than reaching for a full component-level test
  harness — a "does X happen before Y resolves" question is answered by JS's own single-threaded
  scheduling semantics, provable with a synthetic timer standing in for the real I/O.
- This is a new, distinct addition to the "verify live, don't just read code" review family already
  documented for this task's dispatch prompt (adversarial verify, timezone/date sims, recursion
  harnesses, etc.) — specifically for JS/TS async ordering bugs in restart-after-complete loops
  (polling loops, continuous-listen mic/audio loops, retry-after-failure loops are all structurally
  the same shape and worth this same check).

## Connections to Existing Knowledge

- [[coachingplatform-vite-base-path-plus-sapi-audio-verify-917]] — same task/PR, the
  IMPLEMENTER's own verification-technique writeup (local serving + SAPI-generated deterministic
  audio for Whisper testing). This doc is the REVIEWER-side finding that survived that
  verification pass undetected, because the implementer's own Playwright check only asserted UI
  render (mic button appears, checkbox appears, no console errors), never that a simulated
  silence-triggered send actually reached the composer's send callback.

## Actionable Takeaways

- Add this shape to the standing code-review checklist: "generation/staleness counter shared
  between a live-update guard and a one-shot completion guard, where completion triggers a
  restart" — grep for `++<counterRef>.current` (or equivalent) inside an `async function` whose
  caller also fires an unawaited async completion handler in the same synchronous block.
- Fix direction for this specific PR: drop the `generatie !== generatieRef.current` check from
  `herTranscribeerEnVerzend`'s resolve callback (keep only the `!tekst` check) — a completed
  utterance's own send/queue decision should never be invalidated by the next recording starting,
  since starting the next recording IS the direct, intended consequence of this one completing.
