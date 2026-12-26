---
name: review-mounted-ref-never-rearmed-under-strictmode-remount
type: knowledge
discovered: 2026-09-12
context: a client Insights task 3061 review, PR #1469 (useVoiceInput.ts, public chat voice input)
---

# A `mountedRef` that is only cleared in the effect cleanup is dead under StrictMode

## TL;DR
A React hook that guards async continuations with an is-mounted ref, written as
`useEffect(() => () => { mountedRef.current = false; ... }, [])`, never sets the flag back to
`true`. React 18 StrictMode (development only) runs mount -> cleanup -> mount, so after the
double-invoke the flag is permanently `false`: every later `start()` throws its stream away and
every `transcribe()` result is dropped as if the component had unmounted. Nothing in the normal
verification stack catches it: vitest renders without `<StrictMode>`, the production bundle
(what Playwright and the live site run) does not double-invoke, and the build is clean.

## How to detect in review
1. grep the diff for `mountedRef`, `isMounted`, `mounted.current` (any "am I still mounted" flag).
2. Check the effect that clears it: is there an effect BODY that sets it to `true`? If the only
   write to `true` is the `useRef(true)` initializer, the flag is one-shot.
3. Confirm the app actually mounts under StrictMode (`grep -rn StrictMode src/main.tsx`) - it
   was on for both react-frontend entry points in a client-platform.
4. Prove it with a one-test repro: `render(<StrictMode><Component/></StrictMode>)` and drive the
   flow; a working hook records/produces output, a broken one silently does nothing.

## Fix
```ts
useEffect(() => {
  mountedRef.current = true;          // re-arm on every (re)mount
  return () => { mountedRef.current = false; /* release resources */ };
}, []);
```
Keep the StrictMode-wrapped test as the regression guard.

## Severity call
Dev-only (shipped bundle unaffected) => fix directly in the review session and merge, don't
bounce the task. Mention it in the merge comment so the implementer learns the pattern.

## Connections
- [[react-hooks-v7-set-state-in-effect]] - the ref-guard pattern for StrictMode double-invoke on
  the *effect body*; this note is the mirror image on the *cleanup* side.
- [[a client-platform-github-actions-replaced-by-self-hosted-pr-runner]] - react-frontend has no CI
  gate at all, so a dev-only hook bug in that codebase survives until someone runs `npm run dev`.
