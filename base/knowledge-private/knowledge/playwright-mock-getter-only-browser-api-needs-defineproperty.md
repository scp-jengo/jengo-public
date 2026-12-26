---
title: Playwright mocking a getter-only browser API (window.speechSynthesis) needs Object.defineProperty, plain assignment silently no-ops
source: task 918 (coachingplatform), Playwright verification of browser-TTS read-aloud feature
type: pattern
date_integrated: 2026-09-19
tags: [playwright, browser-api, mocking, verification, speechSynthesis, headless-verify]
relevance_to_jengo: applies to any headless Playwright verification that needs to mock a browser Web API property rather than a plain object/function
---

# Playwright: mocking `window.speechSynthesis` (or any getter-only Window property) needs `Object.defineProperty`

## Core Claim

`page.add_init_script("window.speechSynthesis = { ...fakeImpl };")` compiles and runs with zero
error, but silently does NOT replace the real `speechSynthesis` — the app under test keeps
calling the browser's real implementation. In headless Chromium the real `speechSynthesis.speak()`
call itself doesn't throw either (no audio device needed), but nothing observable happens: no
`onstart`/`onend` ever fires (there's no real TTS engine driving them), so any assertion built
around a spy capturing `speak()` calls or utterance completion callbacks silently sees zero
calls, looking exactly like a real regression in the feature under test rather than a mocking bug.

## Why

`Object.getOwnPropertyDescriptor` on `window`'s prototype chain shows `speechSynthesis` (and
several other Web API singletons — `navigator.geolocation`, `document.fonts`, etc.) is a
**getter-only accessor property** (`get` present, `set` absent) defined on `Window.prototype`,
not a plain data property on the `window` instance itself:

```js
{ configurable: true, hasSetter: false, hasGetter: true, writable: null }
```

A bare `window.speechSynthesis = value` assignment against a property with no setter is a no-op
in non-strict mode (the default inside an injected `<script>` via `add_init_script`) — it doesn't
throw, doesn't warn, just silently discards the write. This is easy to miss because the SAME
technique (`window.X = fakeValue`) works fine for the vast majority of `window` properties, which
usually ARE plain writable data properties.

## Fix

Since the descriptor's `configurable` flag is `true`, `Object.defineProperty` can still replace
it — this is the one operation that bypasses the missing setter, because it redefines the
property descriptor itself rather than invoking the (non-existent) setter:

```js
Object.defineProperty(window, 'speechSynthesis', {
  value: fakeSynth,
  configurable: true,
  writable: true,
});
```

Place this inside a Playwright `page.add_init_script(...)` (Python) / `page.addInitScript(...)`
(JS) BEFORE `page.goto(...)`, so it runs before any application code reads `window.speechSynthesis`
on page load. A minimal fake covering the common surface used by a read-aloud/TTS feature:

```js
window.__speakCalls = [];
window.__cancelCalls = 0;
const fakeVoice = { name: 'Fake NL', lang: 'nl-NL', default: true, localService: true, voiceURI: 'fake-nl' };
const fakeSynth = {
  getVoices: () => [fakeVoice],
  addEventListener: () => {},
  removeEventListener: () => {},
  speak: (utterance) => {
    window.__speakCalls.push({ text: utterance.text, lang: utterance.lang, rate: utterance.rate });
    setTimeout(() => { if (utterance.onstart) utterance.onstart(); }, 5);
    setTimeout(() => { if (utterance.onend) utterance.onend(); }, 15);
  },
  cancel: () => { window.__cancelCalls += 1; },
};
Object.defineProperty(window, 'speechSynthesis', { value: fakeSynth, configurable: true, writable: true });
window.SpeechSynthesisUtterance = function (text) {
  this.text = text; this.lang = ''; this.rate = 1; this.voice = null;
  this.onstart = null; this.onend = null; this.onerror = null;
};
```

Firing `onstart`/`onend` via `setTimeout` (not synchronously) matters when the code under test
uses them to drive side effects with their own async timing (e.g. pausing/resuming a
`MediaRecorder` around the "speaking" window) — a synchronous call can race the app's own state
updates in ways a real async Web Speech engine never would.

## How to detect this class of bug in general

Before trusting a `window.X = fakeValue` mock for ANY browser Web API singleton, check its
descriptor first:

```js
page.evaluate(`(() => {
  let proto = window;
  while (proto) {
    const d = Object.getOwnPropertyDescriptor(proto, 'X');
    if (d) return { configurable: d.configurable, hasSetter: !!d.set, hasGetter: !!d.get, writable: d.writable };
    proto = Object.getPrototypeOf(proto);
  }
  return null;
})()`)
```

If `hasSetter` is `false` and `hasGetter` is `true`, plain assignment will silently no-op — use
`Object.defineProperty` instead. If `configurable` is also `false`, the property can't be
replaced at all (rare for Web API singletons, but worth checking) — in that case, only
intercepting the object's own methods (e.g. monkey-patching `speechSynthesis.speak` itself,
rather than replacing `speechSynthesis`) will work.

## Actionable Takeaway

Whenever a headless Playwright verification needs to fake a browser Web API a feature depends
on (Web Speech, Geolocation, Clipboard, Notifications, MediaDevices), don't assume a bare
`window.X = fake` mock took effect just because it didn't error — verify the mock is actually
active (e.g. `page.evaluate("window.speechSynthesis.speak === undefined || window.speechSynthesis === fakeSynthReference")`,
or simpler: check the very first assertion that depends on the mock actually firing) before
trusting a "zero calls captured" result as a real finding about the app rather than a mocking
bug. Confirmed cost: this exact bug produced a fully-passing-looking-except-one-assertion test
failure (`expected exactly 1 speak() call, got 0`) that looked identical to "the feature doesn't
call speak() at all" until the descriptor check above explained it.

## Connections
- [[headless-verify-spa-client-only-feature-via-bare-vite-dev-no-backend-918]] — the broader
  verification approach (bare `vite dev`, no backend) this mock was used inside.
- [[coachingplatform-tts-voice-input-sibling-branches-unaware-918]] — the feature (browser-TTS
  read-aloud) this mock was verifying, including a parallel fake `MediaRecorder` class used the
  same session to prove pause/resume wiring without real microphone hardware.
