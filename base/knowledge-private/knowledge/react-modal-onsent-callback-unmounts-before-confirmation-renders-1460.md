---
title: React modal onDone/onSent callback unmounts the modal before its own success confirmation ever paints
source: JengoWork task 1460 (JengoMail, "Send later + undo send"), 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [react, frontend, modal, ui-pattern, self-caught-bug, playwright-verification]
relevance_to_jengo: Every Jengo-built project follows the same TaskModal-style "phase: edit -> sending -> done" modal convention (JengoMail, taskmanager/JengoWork, coachingplatform, a client-platform admin UIs). This exact bug shape is directly reusable — and directly avoidable — across all of them.
---

# React modal onDone/onSent callback unmounts the modal before its own success confirmation ever paints

## Core Claims
1. A modal component that calls a parent-supplied completion callback (`onSent`, `onCreated`, `onDone`) synchronously in the same handler that also sets its own local "success" phase state will often never show that success state to the user — the parent's reaction to the callback (typically `setModalOpen(false)`) unmounts the modal in the same React render batch.
2. This is not a race condition in the async sense — it reproduces 100% of the time, every submit, because React batches the two `setState` calls (child's local phase change + parent's close-modal change) triggered from the same synthetic event.
3. It is invisible to `tsc`/`dotnet build`/a static read of the code — both state updates are "correct" in isolation; the bug only shows up as a behavioral gap under an actual interaction, which is exactly why a real Playwright pass (not just a clean build) caught it here.
4. The existing `TaskModal.tsx` pattern in this same codebase (JengoMail) does NOT have this bug, because it never accepts a separate `onCreated`/`onSent` prop at all — `onClose` is the only callback, and it's the "sent" phase's own "Sluiten" button that calls it. The bug was introduced specifically by adding a second, distinct completion callback (`ComposeModal`'s `onSent`) that duplicated what `onClose` already did.

## Key Concepts
- **Completion callback vs. dismiss callback**: a modal that reports "the operation succeeded" to its parent (so the parent can refresh a list, bump a counter, etc.) does NOT need that same callback to also mean "and now close me." Those are two different concerns that got conflated.
- **Batched unmount**: in React, a state update in a child and a state update in a parent, both triggered synchronously from the same event handler chain, commit in the same render pass. If the parent's update causes the child to stop being rendered (`{modalOpen && <Modal onSent={() => setModalOpen(false)} />}`), the child's own "success" render never has a chance to paint — even though the child's `setPhase('sent')` "ran" first in source order.

## Key Relations
- Adding a second completion-signaling prop to a modal that already has `onClose` is a smell — check whether `onClose` alone already covers the parent's needs before introducing a new one.
- If a parent genuinely needs a side effect on success (refresh a counter, invalidate a cache) that must NOT close the modal, that side effect belongs in its own prop (e.g. `onSuccess`) that is explicitly documented as "does not close the modal" — and the modal's "Sluiten"/"Close" button remains the only thing that calls `onClose`.

## Architecture / Mechanism
Buggy shape (what shipped first, in `ComposeModal.tsx` + `MailView.tsx`):
```tsx
// ComposeModal.tsx
setResult(proposal.executionResult)
setPhase('sent')   // <- local success state
onSent()            // <- fires in the SAME handler

// MailView.tsx
<ComposeModal onClose={() => setCompose(null)} onSent={() => setCompose(null)} />
```
`onSent()` runs synchronously right after `setPhase('sent')`; the parent's `setCompose(null)` un-mounts `ComposeModal` before the `phase === 'sent'` branch (the "✅ ..." confirmation + "Sluiten" button) ever gets a chance to render.

Fixed shape:
```tsx
// ComposeModal.tsx — no onSent prop at all
setResult(proposal.executionResult)
setPhase('sent')   // modal stays mounted; user sees the confirmation

// MailView.tsx
<ComposeModal onClose={() => setCompose(null)} />
```
The "Sluiten" button in the `phase === 'sent'` branch is the only thing that calls `onClose`. This is exactly `TaskModal.tsx`'s pre-existing, unbugged pattern in the same codebase — the fix was to match it, not invent something new.

## Implications for Jengo
- When implementing ANY new modal that reports success back to a parent, default to the `TaskModal.tsx` shape (one `onClose` prop, no separate completion callback) unless the parent has a concrete, distinct need (e.g. must refresh something even if the user never clicks "Sluiten"). If that need exists, name the new prop for what it does (`onSuccess`, not `onSent`/`onDone`), and never have the parent's reaction to it toggle the modal's own open/closed state.
- This is exactly the class of bug the VERIFICATION GATE in the orchestration prompt exists to catch — `tsc --noEmit`/`dotnet build` both stayed clean through this whole bug's lifetime; only the actual Playwright click-through surfaced it (confirmed: `await page.wait_for_selector("text=gepland")` succeeded, then `page.inner_text("form.modal")` immediately timed out because the modal had already unmounted).

## Connections to Existing Knowledge
- Sibling to the general "an agent's own claim of completion is not verification" principle already codified in `rules/verification-first.md` and the orchestration prompt's VERIFICATION GATE — this is a concrete instance where the gap was purely behavioral (UI timing), not logical/functional, and therefore specifically required the browser-driven check rather than a build/type check.

## Actionable Takeaways
- Before wiring a new modal's completion callback into a parent, ask: "does the parent's reaction to this callback need to happen even if the modal stays open?" If not, don't add the callback — reuse `onClose`.
- When a Playwright verification step for a modal times out on an action immediately AFTER a `wait_for_selector` on text that's supposed to be INSIDE that modal succeeded, suspect this exact bug first (the modal unmounted between the two calls) before suspecting a selector or timing issue in the test script itself.
