---
title: A pop-and-discard "back" stack silently breaks redo — even after the shown-history fix landed
source: task 869ehvp1v round 2 (a client Insights, a client-platform)
type: pattern
date_integrated: 2026-08-15
tags: [ui-state, navigation-history, react, undo-redo, testing-failed-round2]
relevance_to_jengo: A round-1 fix that looked complete (own regression tests passed, reviewer independently re-verified) still had a real gap the reviewer's test suite never exercised — worth internalizing as a specific pattern to check for whenever "back/undo" is added ad hoc.
---

# A pop-and-discard "back" stack silently breaks redo

## Core Claims
1. Implementing "Previous restores what was on screen before" as `historyStack.pop()` is only half of undo/redo — it makes going backward correct while silently making forward-after-backward wrong, because the popped entry is gone and the next forward move has no choice but to generate fresh content.
2. This bug is invisible to a test suite that only exercises Prev in isolation (round 1's own regression test did exactly this: Next, Next, Prev, Prev — never Prev then Next again) — it only manifests on the specific sequence back-then-forward, which is also the exact sequence a human tester naturally does when double-checking a back button ("does it go back... and does going forward again bring me back to where I was?").
3. The fix is a browser-style history model: an array of every frame actually navigated to, plus a position pointer, not a stack that mutates on read. Forward pops back only redo state if the pointer isn't already at the array's end.

## Key Concepts
- **Pop-and-discard back stack**: `const entry = historyStack.pop(); if (entry) restore(entry)`. Correct for "go back once." Wrong the instant "go forward again" is expected to redo rather than re-randomize/regenerate, because the entry that made that redo possible was just deleted by the pop.
- **Undo/redo pointer model**: `historyStack: Entry[]` (every state ever visited, in order) + `historyPos: number` (index of the currently-displayed entry). Backward: `historyPos--`, restore `historyStack[historyPos]`. Forward: if `historyPos < historyStack.length - 1`, this is a redo — `historyPos++`, restore the existing entry (no new work). Otherwise this is genuinely new territory — do the real forward-generating step, then push a new entry and set `historyPos` to the end. A genuinely new forward move (not a redo) truncates any stale entries beyond the current pointer first, matching real browser back/forward-after-a-fresh-navigation semantics.
- **The bug is specific to "the content changes on each visit"** components — a plain frame/slide index carousel with static content per slide doesn't need this at all (Next/Prev just adjust an index). The redo problem only appears when each forward step also *generates new content* (a random pick here), because "go forward" and "redo forward" are behaviorally different actions on such a component but were implemented as the identical function call.

## Architecture / Mechanism
a client-platform's Hero Cinema slider (`useHeroCinema.ts` React hook + `main.js`'s `initHeroCinema()` SSR twin, dual-render-owner pair) rotates a random category/type pick into each frame slot on every forward visit. Round 1 (PR #1028, this same ticket 869ehvp1v) fixed pool-repeat-avoidance (shown-history Set per pool) and added `historyStack.pop()`-based Prev — reviewed, independently re-verified, merged, moved to `testing`. the owner's testing-failed comment then reported: press Previous, then press Next again — you don't get back the item that was on screen, you get a new random one. Root cause: `Next`'s code path (`pushHistory(); activate(nextIndex)`) is unconditional — it has no notion of "the user just went backward, so going forward now should replay what they undid," it always treats forward as "generate something new."

Fix (round 2): replaced the stack in both `useHeroCinema.ts` and `main.js` with the array+pointer model described above. In the React hook this also required refactoring `activate()` to compute the new frame value synchronously and `return` it (instead of only inside the `setFrames` functional updater) — reading a ref mutated inside a `setState` updater immediately after calling `setState` is not guaranteed to see the update under React 18 automatic batching, which would have silently recorded stale/wrong content into the new history array.

## Implications for Jengo
- When reviewing or implementing ANY "Previous"/"undo"/"back" control that sits next to a "Next"/"redo"/"forward" control on a component whose content is regenerated (not just index-shifted) per visit, check specifically: does pressing back-then-forward restore the exact prior forward state, or does forward always regenerate? A stack `.pop()` implementation is the default wrong shape to look for — same category of "looks right, isn't" as the shallow-exclusion bug from round 1's own knowledge doc.
- A round-1 fix's OWN regression tests passing (even reviewed/re-verified independently) is not proof the feature is complete — write the test for the exact sequence a human will naturally try (here: back, then forward again), not just each direction in isolation.
- When mirroring a fix across a dual-render-owner pair (React hook + vanilla JS SSR twin), the pointer model translates directly: JS closures don't have React's setState-batching hazard, so `main.js`'s `activate()` didn't need the same synchronous-return refactor — but the array+pointer restructuring of the history itself is identical in shape in both files.

## Connections to Existing Knowledge
- `a client-hero-cinema-shallow-exclusion-vs-shown-history-869ehvp1v.md` — round 1's trace of the shown-history bug on this same ticket; that doc's own "Actionable Takeaways" section predicted the shown-history fix would fully solve the ticket and didn't anticipate this redo gap, which only surfaced from live human testing after merge.
- `a client-homepage-2026-08-10-review-batch-and-dual-render-sync.md` — the dual-render-owner convention this fix (again) had to respect.

## Actionable Takeaways
- Future "Previous"/back-button task on a content-regenerating rotator: implement history as `{ entries: T[], pos: number }` from the start, never a stack that's mutated by both read and write.
- When writing a regression test for a back/undo fix, always include at least one back-then-forward (or forward-then-back-then-forward) round trip in the test, not just isolated single-direction checks.
