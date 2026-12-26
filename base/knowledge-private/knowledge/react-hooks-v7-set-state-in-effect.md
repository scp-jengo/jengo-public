---
name: eslint-plugin-react-hooks v7 set-state-in-effect — useEffectEvent vs ref-guard
type: knowledge
discovered: 2026-05-02
context: Trip Planner task 869d4d4db, PR #25
---

# v7 `react-hooks/set-state-in-effect`: ref-guard, not `useEffectEvent`

## TL;DR
When a task spec says "use React 19 `useEffectEvent`" to silence the v7 `react-hooks/set-state-in-effect` rule, **don't trust the spec blindly**. The rule's compiler-based analyzer traces `setState` through `useEffectEvent` and still flags it. The actual escape hatch is **ref-derived control flow**, gated by the internal flag `enableAllowSetStateFromRefsInEffects`.

## Why `useEffectEvent` doesn't work
`eslint-plugin-react-hooks` v7 ships a compiler-based `validateNoSetStateInEffects` pass. Inside that pass there is an explicit propagation branch that walks through `useEffectEvent` callbacks — meaning a `setState` invoked inside an event still counts as setState-in-effect for the analyzer. So:

```ts
const onMountRefresh = useEffectEvent(() => { void refresh(); });
useEffect(() => { onMountRefresh(); }, []);
```

…still trips the rule on the inner `setState` calls inside `refresh`. The lint error is on the call site that ultimately mutates state, not on the effect declaration.

## Why ref-guard works
The same analyzer has a "ref-derived" carve-out: if the path leading to the `setState` is gated on a `useRef` value, the rule allows it. The relevant guard order matters — the ref-derived check must be the **last branch before the setState block** (post-dominator frontier requirement).

```ts
const startedRef = useRef(false);
useEffect(() => {
  if (startedRef.current) return;
  startedRef.current = true;
  void refresh();
}, [refresh]);
```

This is the pattern PR #25 used across `CartContext.tsx`, `SharedSessionView.tsx`, and `useCollaborationSession.ts`. CI green (`Widget (Vitest + lint + build) SUCCESS`) confirms the ref-guard satisfies both `react-hooks/set-state-in-effect` and `react-hooks/exhaustive-deps`.

## When to deviate from a task spec
Task spec was written before the agent had hands-on experience with v7 internals. CI is the ground truth. If:
1. The spec prescribes a specific API,
2. CI fails when applied literally, AND
3. There's a working alternative with documented justification,

…take the alternative and document the deviation in the PR comment with the technical reason. Reviewers can verify against CI.

## Mount-once + StrictMode test
The ref-guard also protects against StrictMode's intentional double-invoke. Test pattern:

```ts
render(<StrictMode><CartProvider><Probe/></CartProvider></StrictMode>);
await waitFor(() => expect(checkoutApi.getCart).toHaveBeenCalledTimes(2));
// 2 calls = 1 ensureCart + 1 refresh body, NOT 4 (= double-mount × 2)
```

Without the ref-guard, StrictMode's mount-unmount-mount cycle would yield 4 calls. With it, exactly 2 — proving the effect ran once even though React invoked it twice.

## Cross-references
- Memory: `feedback_explicit_must_dep_unshipped.md` — why this PR is blocked despite being code-complete
- Memory: `feedback_pgvector_sqlite_provider_guard.md` — same pattern: lint/runtime rules with non-obvious escape hatches you only discover by reading the analyzer source
