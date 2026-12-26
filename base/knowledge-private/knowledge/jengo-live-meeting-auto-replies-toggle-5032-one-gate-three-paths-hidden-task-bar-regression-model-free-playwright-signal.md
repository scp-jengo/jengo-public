---
title: Jengo Meet automatic-replies switch (5032) - one gate for three paths, a hidden host task bar, and a model-free browser signal
source: task 5032 (JengoWork board 6), PR <github-org>/jengo-live-meeting#106, 2026-10-10
type: pattern
date_integrated: 2026-10-10
tags: [jengo-live-meeting, wake-word, feature-flag, deploy-manifest, playwright, fake-openai, jengowork-status-gate]
relevance_to_jengo: sibling 5033 (smarter, cheaper replies) builds on this gate; the traps below recur for any new lib file, any host-only UI in this app, and any test that must prove "Jengo did NOT answer".
---

# What shipped

Jengo Meet answers by itself in three places: the spoken wake word (two timers, 4 s then 2.5 s), the typed wake word and `proactiveCheck` (every 5th spoken line, gpt-4o-mini, 💡 tips). PR #106 puts all three behind `room.jengoAuto` (default false, strictly `=== true`, so old saved rooms come back off). The ask box (`jengo_ask`) is deliberately not gated.

# The pattern that made it small and reviewable

- ONE function, `lib/jengo-auto.js on(room)`, asked by all three paths. The spoken path is one early `return` in front of the whole wake-word block (safe: nothing follows it in the `transcript` handler), so both timers AND the tip call are covered. `proactiveCheck` checks at the top (no model call while off) and again after its `await` (the host may have switched off while the model thought).
- The host message sets, it does not flip (`{type:'jengo_auto', on:boolean}`, non-booleans ignored, same `isHost` guard as `active_task`), broadcasts to everyone including the host, and the button only changes when the server's broadcast arrives. A double click or a resend cannot desync host and room.
- `set(room,false)` also clears `jengoListenTimer` and resets the wake-word state, which is what "switching off cancels a spoken question still being collected" means in code.
- A reply whose model call has already started still lands; the switch stops NEW automatic replies. Said so in the PR rather than hiding it.

# Traps worth remembering

1. **A new `lib/*.js` must be added to `deploy_update.py` FILES.** Merging to develop deploys, and a file missing from the manifest means the server dies at `require()` on boot. `test/deploy-manifest.test.js` catches it ("every file the app loads is in the deploy manifest") - I only saw it because I ran the FULL unit suite after the focused tests were green. Run the full suite before the PR goes ready.
2. **The host-only `#task-bar` has been invisible since 2026-09-16** (commit 846252e, "Rebuild the app shell markup"): the markup carries `class="task-bar hidden" style="display:none"` and the join code only does `classList.remove('hidden')`, so the inline style wins. The task text said "UI beside the host-only task bar"; I built a separate row next to it (guests must see the state, and the bar is host-only anyway) and filed the regression as task 5226. A Playwright `isVisible('#task-bar')` for the host is the 5-second check.
3. **Hard-coded "say Hey Jengo" hints become lies when the feature is off.** `status.recordingActive` named the wake word; now `recordingStatusText()` picks a "use the J button" hint while off. Grep the strings for the feature's trigger phrase when you gate a feature.
4. **JengoWork lane path again:** `todo -> review` answered HTTP 403 `transition ... not in the allowed transitions` (board 6), then `busy` worked, then 422 `{"gate":"comment"}` until I posted my OWN comment after the busy move. Already documented in jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789; jengo-agi PRs #245 and #247 (open, unmerged on 2026-10-10) put it in the dispatch prompt - merging one of them is the structural fix, so I did not open a third.

# Testing "Jengo did NOT answer" without trusting a model

- Server level (`test/jengo-auto-replies.test.js`): spawn the real `server.js`, point the OpenAI SDK at a fake with `OPENAI_BASE_URL`, set `JENGO_WEB_URL=''` so the standalone agent runs, and tell the callers apart by what they send: prompt containing `Je standaardantwoord is precies` = `proactiveCheck`, model `gpt-4o` = `jengoAgent`. Count calls; assert zero while off. Same harness shape as the Suggested Tasks test (see jengo-live-meeting-suggested-tasks-3678-...).
- Browser level: the server broadcasts `jengo:thinking` BEFORE it calls any model, so "did it decide to answer" is a network-independent signal. Spy on it with `page.addInitScript` (`class extends WebSocket` pushing `JSON.parse(e.data).type` into `window.__wsIn`). The app's own `let ws` / `let isHost` are script-level lets and reachable from `page.evaluate`, so a spec can send a final transcript line (the voice path starts there) or try a guest's forbidden `jengo_auto` without a microphone.
- Prove each gate bites: remove the voice gate, the typed gate, the tip gate and the cancel in turn and watch a test fail (all four did). Splitting the typed and spoken OFF tests makes the failure name the path.
- Voice honesty: "spoken" here is only the final transcript line after speech-to-text. No audio was played; say so.

# For 5033 (smarter, cheaper automatic replies)

Any tiering or routing it adds must stay behind `jengoAuto.on(room)`; its replay set should include the OFF state (expect zero model calls). Do not reintroduce a path that answers while off.

Related: jengo-live-meeting-merge-to-develop-is-a-deploy-4790-review, jengo-live-meeting-unknown-speaker-sentinel-leaks-into-people-attendees-and-old-tests-5035, jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.
